from __future__ import annotations
from typing import Optional

from .decisions import Decision, DecisionCode
from .enums import Action, Resource, Role
from .grants import has_grant
from .principals import Principal
from .scopes import TargetContext, scope_contains
from .conditions import evaluate_conditions


def evaluate(principal, resource, action, target=None) -> Decision:
    p_id = principal.user_id

    try:
        Role(principal.role)
    except ValueError:
        return Decision(False, DecisionCode.DENY_UNKNOWN_ROLE, p_id,
                        str(resource), str(action), False, False, False,
                        explanation="unknown role")
    try:
        Resource(resource)
    except ValueError:
        return Decision(False, DecisionCode.DENY_UNKNOWN_RESOURCE, p_id,
                        str(resource), str(action), False, False, False,
                        explanation="unknown resource")
    try:
        Action(action)
    except ValueError:
        return Decision(False, DecisionCode.DENY_UNKNOWN_ACTION, p_id,
                        str(resource), str(action), False, False, False,
                        explanation="unknown action")

    grant_ok = has_grant(principal.role, resource, action)
    if not grant_ok:
        return Decision(False, DecisionCode.DENY_NO_GRANT, p_id,
                        resource.value, action.value, False, False, False,
                        explanation="no grant")

    if target is None:
        return Decision(False, DecisionCode.DENY_MISSING_SCOPE, p_id,
                        resource.value, action.value, True, False, False,
                        explanation="target required for protected resource")

    scope_ok = scope_contains(principal.scope_chain, target.scope_chain)
    if not scope_ok:
        return Decision(False, DecisionCode.DENY_OUT_OF_SCOPE, p_id,
                        resource.value, action.value, True, False, False,
                        explanation="out of scope")

    cond = evaluate_conditions(principal, target)
    if not cond.satisfied:
        return Decision(False, DecisionCode.DENY_CONDITION, p_id,
                        resource.value, action.value, True, True, False,
                        required_conditions=cond.required,
                        explanation="missing conditions: " + ",".join(cond.missing))

    return Decision(True, DecisionCode.ALLOW, p_id,
                    resource.value, action.value, True, True, True,
                    required_conditions=cond.required,
                    explanation="all gates passed")


def can(principal, resource, action, target=None) -> bool:
    return evaluate(principal, resource, action, target).allowed
