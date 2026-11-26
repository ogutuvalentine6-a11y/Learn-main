from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Tuple

from .enums import MFA, Action, NoteVisibility, Purpose, Resource, Role, Sensitivity
from .principals import Grant, Principal
from .scopes import TargetContext


@dataclass(frozen=True)
class PolicyConfig:
    fresh_session_seconds: int = 1800


DEFAULT_CONFIG = PolicyConfig()

STRONG_MFA = frozenset({MFA.TOTP, MFA.HARDWARE})
PRIVILEGED_PURPOSES = frozenset({
    Purpose.USER_SUPPORT, Purpose.COMPLIANCE_INVESTIGATION, Purpose.LEGAL_HOLD,
    Purpose.AUDIT, Purpose.INCIDENT_RESPONSE,
})
PLATFORM_LEVEL_ROLES = frozenset({
    Role.GLOBAL_SUPER_ADMIN, Role.PLATFORM_ADMIN, Role.REGIONAL_ADMIN, Role.COUNTRY_ADMIN,
    Role.SUPPORT_AGENT, Role.AUDITOR, Role.COMPLIANCE_OFFICER,
})
ADMIN_ROLES = PLATFORM_LEVEL_ROLES | frozenset({
    Role.INSTITUTION_ADMIN, Role.CAMPUS_ADMIN, Role.DEPARTMENT_ADMIN, Role.LIBRARIAN, Role.MODERATOR,
})
STAFF_ROLES = ADMIN_ROLES | frozenset({Role.LECTURER, Role.TEACHER})
GLOBAL_NOTE_ROLES = frozenset({Role.GLOBAL_SUPER_ADMIN, Role.PLATFORM_ADMIN})


@dataclass(frozen=True)
class ConditionResult:
    satisfied: bool
    required: Tuple[str, ...]
    missing: Tuple[str, ...]


def evaluate_conditions(
    principal: Principal,
    target: TargetContext,
    action: Action,
    grant: Optional[Grant],
    config: PolicyConfig = DEFAULT_CONFIG,
) -> ConditionResult:
    required: List[str] = []
    missing: List[str] = []

    def need(name: str, ok: bool) -> None:
        if name not in required:
            required.append(name)
        if not ok and name not in missing:
            missing.append(name)

    uid = principal.user_id
    role = principal.role
    is_owner = target.owner_id is not None and target.owner_id == uid
    is_guardian = uid in target.guardian_ids
    fresh = principal.session_age_seconds <= config.fresh_session_seconds
    strong = principal.mfa in STRONG_MFA
    purposeful = principal.purpose in PRIVILEGED_PURPOSES
    sens = target.sensitivity

    need("account_active", principal.account_active is True)
    need("account_verified", principal.account_verified is True)

    if role not in PLATFORM_LEVEL_ROLES:
        need("tenant_active", target.tenant_active is True)

    if action is Action.APPROVE and is_owner:
        need("separation_of_duties", False)

    if action is Action.IMPERSONATE:
        need("impersonation_grant", grant is not None)
        need("support_purpose", principal.purpose is Purpose.USER_SUPPORT)
        need("strong_mfa", strong)
        need("fresh_session", fresh)

    if grant is not None and grant.purpose is not None:
        need("grant_purpose_match", principal.purpose is grant.purpose)

    if role is Role.PARENT and not is_owner:
        need("guardian_relationship", is_guardian)
        need("guardian_consent", target.guardian_consent is True)

    if role is Role.STUDENT and sens in (Sensitivity.SENSITIVE, Sensitivity.HIGHLY_SENSITIVE):
        need("owner", is_owner)

    if sens in (Sensitivity.SENSITIVE, Sensitivity.HIGHLY_SENSITIVE):
        need("fresh_session", fresh)
        if role in ADMIN_ROLES and not is_owner:
            need("strong_mfa", strong)
        if role in PLATFORM_LEVEL_ROLES and not is_owner:
            need("explicit_purpose", purposeful)

    if sens is Sensitivity.HIGHLY_SENSITIVE and not is_owner:
        need("strong_mfa", strong)
        need("explicit_purpose", purposeful)
        need("approved_grant", grant is not None)

    if target.resource is Resource.NOTE:
        vis = target.note_visibility
        need("note_visibility_known", vis is not None)
        in_audience = is_owner or uid in target.shared_with
        if vis is NoteVisibility.PERSONAL:
            need("note_owner", is_owner)  # never overridable, not even by grants
        elif vis in (NoteVisibility.SHARED, NoteVisibility.CLASS, NoteVisibility.TEAM):
            need("note_audience", in_audience)
        elif vis in (NoteVisibility.DEPARTMENT, NoteVisibility.INSTITUTION,
                     NoteVisibility.CAMPUS, NoteVisibility.REGIONAL):
            need("note_audience", in_audience or role in STAFF_ROLES)
        elif vis is NoteVisibility.GLOBAL_ADMIN:
            need("global_admin_note_role", is_owner or role in GLOBAL_NOTE_ROLES)
        elif vis is NoteVisibility.RESTRICTED_COMPLIANCE:
            need("compliance_authorisation",
                 is_owner or role is Role.COMPLIANCE_OFFICER or grant is not None)
            need("strong_mfa", strong)
            need("explicit_purpose", purposeful)
            need("fresh_session", fresh)
        if action in (Action.UPDATE, Action.DELETE, Action.SHARE):
            need("note_owner", is_owner)

    return ConditionResult(not missing, tuple(required), tuple(missing))
