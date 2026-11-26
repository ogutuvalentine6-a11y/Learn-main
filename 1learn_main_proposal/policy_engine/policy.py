from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Tuple

from .conditions import DEFAULT_CONFIG, PolicyConfig, evaluate_conditions
from .decisions import Decision, DecisionCode
from .enums import Action, Resource, Scope
from .grants import NON_DELEGABLE, ROLE_SCOPE_LEVELS, has_base_grant
from .principals import Grant, Principal, ScopeNode
from .scopes import TargetContext, anchor_matches, chain_is_well_formed


def _coerce(enum_cls, value):
    if isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(value)
    except (ValueError, TypeError):
        return None


def _label(x: object) -> str:
    return str(getattr(x, "value", x))[:64]


def _deny(code: DecisionCode, pid: str, res: object, act: object, **kw) -> Decision:
    return Decision(False, code, pid, _label(res), _label(act), **kw)


def _role_anchors(principal: Principal) -> Tuple[ScopeNode, ...]:
    allowed = ROLE_SCOPE_LEVELS.get(principal.role, frozenset())
    return tuple(a for a in principal.anchors if a.scope in allowed)


def _grant_usable(g: Grant, principal: Principal, res: Resource, act: Action, now: datetime) -> bool:
    if g.revoked or g.resource is not res or g.action is not act:
        return False
    if g.approved_by == principal.user_id:      # no self-approval
        return False
    if (res, act) in NON_DELEGABLE:
        return False
    try:
        return g.expires_at > now
    except TypeError:
        return False


def evaluate(
    principal: Principal,
    resource: object,
    action: object,
    target: Optional[TargetContext] = None,
    *,
    now: datetime,
    config: PolicyConfig = DEFAULT_CONFIG,
) -> Decision:
    """Pure, side-effect-free, fail-closed. ALLOW = GRANT and VERIFIED_SCOPE and CONTEXT."""
    try:
        return _evaluate(principal, resource, action, target, now, config)
    except Exception:  # any unexpected error denies
        pid = principal.user_id if isinstance(principal, Principal) else "unknown"
        return _deny(DecisionCode.DENY_INTERNAL_ERROR, pid, resource, action)


def _evaluate(principal, resource, action, target, now, config) -> Decision:
    if not isinstance(principal, Principal):
        return _deny(DecisionCode.DENY_INVALID_PRINCIPAL, "unknown", resource, action)
    pid = principal.user_id

    res = _coerce(Resource, resource)
    if res is None:
        return _deny(DecisionCode.DENY_UNKNOWN_RESOURCE, pid, resource, action)
    act = _coerce(Action, action)
    if act is None:
        return _deny(DecisionCode.DENY_UNKNOWN_ACTION, pid, res, action)
    if not isinstance(now, datetime) or now.tzinfo is None:
        return _deny(DecisionCode.DENY_INVALID_INPUT, pid, res, act)

    # GATE 1: GRANT (base role grant and/or approved runtime grant)
    base = has_base_grant(principal.role, res, act)
    usable = tuple(g for g in principal.grants if _grant_usable(g, principal, res, act, now))
    if not base and not usable:
        return _deny(DecisionCode.DENY_NO_GRANT, pid, res, act)

    if not isinstance(target, TargetContext):
        return _deny(DecisionCode.DENY_MISSING_TARGET, pid, res, act, grant_ok=True)
    if target.resource is not res:
        return _deny(DecisionCode.DENY_TARGET_MISMATCH, pid, res, act, grant_ok=True)
    if target.chain_verified is not True or not chain_is_well_formed(target.scope_chain):
        return _deny(DecisionCode.DENY_UNVERIFIED_TARGET, pid, res, act,
                     grant_ok=True, conceal_existence=True)

    # GATE 2: VERIFIED SCOPE
    role_scope = base and any(anchor_matches(a, target, pid) for a in _role_anchors(principal))
    matching_grant = next((g for g in usable if anchor_matches(g.anchor, target, pid)), None)
    if not role_scope and matching_grant is None:
        return _deny(DecisionCode.DENY_OUT_OF_SCOPE, pid, res, act,
                     grant_ok=True, conceal_existence=True)

    # GATE 3: CONTEXT (+ approvals for highly sensitive data)
    cond = evaluate_conditions(principal, target, act, matching_grant, config)
    if not cond.satisfied:
        return _deny(DecisionCode.DENY_CONDITION, pid, res, act, grant_ok=True, scope_ok=True,
                     required_conditions=cond.required, missing_conditions=cond.missing)

    return Decision(
        True, DecisionCode.ALLOW, pid, _label(res), _label(act),
        grant_ok=True, scope_ok=True, context_ok=True,
        grant_source="role" if role_scope else "runtime",
        grant_id=matching_grant.grant_id if matching_grant else None,
        required_conditions=cond.required,
    )


def can(principal, resource, action, target=None, *, now: datetime,
        config: PolicyConfig = DEFAULT_CONFIG) -> bool:
    return evaluate(principal, resource, action, target, now=now, config=config).allowed


@dataclass(frozen=True)
class QueryScope:
    """For LIST/SEARCH: the service MUST turn this into a WHERE clause (tenant closure table /
    materialised path for `anchors`, owner/membership for `self_user_id`). Per-row conditions
    (note visibility, sensitivity) must also be applied in the query."""
    allowed: bool
    anchors: Tuple[ScopeNode, ...] = ()
    self_user_id: Optional[str] = None


def query_scope(principal, resource, action, *, now: datetime) -> QueryScope:
    try:
        if not isinstance(principal, Principal):
            return QueryScope(False)
        if principal.account_active is not True or principal.account_verified is not True:
            return QueryScope(False)
        res, act = _coerce(Resource, resource), _coerce(Action, action)
        if res is None or act is None or not isinstance(now, datetime) or now.tzinfo is None:
            return QueryScope(False)
        anchors = []
        self_id = None
        if has_base_grant(principal.role, res, act):
            for a in _role_anchors(principal):
                if a.scope is Scope.SELF:
                    if a.scope_id == principal.user_id:
                        self_id = principal.user_id
                else:
                    anchors.append(a)
        for g in principal.grants:
            if _grant_usable(g, principal, res, act, now):
                anchors.append(g.anchor)
        if not anchors and self_id is None:
            return QueryScope(False)
        return QueryScope(True, tuple(dict.fromkeys(anchors)), self_id)
    except Exception:
        return QueryScope(False)
