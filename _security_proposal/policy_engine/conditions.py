from __future__ import annotations
from dataclasses import dataclass

from .enums import MFA, Purpose, Role, Sensitivity
from .principals import Principal
from .scopes import TargetContext


@dataclass(frozen=True)
class ConditionResult:
    satisfied: bool
    required: tuple
    missing: tuple


def evaluate_conditions(principal: Principal, target: TargetContext) -> ConditionResult:
    required = []
    missing = []

    if target.sensitivity == Sensitivity.PRIVATE_NOTE:
        required.append("note_author")
        if str(target.owner_id) != principal.user_id:
            missing.append("note_author")

    if target.sensitivity == Sensitivity.HIGHLY_SENSITIVE:
        required.append("explicit_purpose")
        if principal.purpose in (None, Purpose.ROUTINE):
            missing.append("explicit_purpose")
        else:
            required.append("strong_mfa")
            if principal.mfa not in (MFA.TOTP, MFA.HARDWARE):
                missing.append("strong_mfa")

    if target.sensitivity == Sensitivity.SENSITIVE:
        if principal.role in (Role.GLOBAL_SUPER_ADMIN, Role.PLATFORM_ADMIN):
            required.append("privileged_purpose")
            if principal.purpose not in (
                Purpose.COMPLIANCE_INVESTIGATION, Purpose.LEGAL_HOLD, Purpose.AUDIT,
            ):
                missing.append("privileged_purpose")
        elif principal.role in (Role.STUDENT, Role.PARENT):
            required.append("owner_or_guardian")
            if str(target.owner_id) != principal.user_id:
                missing.append("owner_or_guardian")

    required.append("account_active")
    if not principal.account_active:
        missing.append("account_active")

    if target.sensitivity in (Sensitivity.SENSITIVE, Sensitivity.HIGHLY_SENSITIVE):
        required.append("session_fresh")
        if principal.session_age_seconds > 3600:
            missing.append("session_fresh")

    return ConditionResult(
        satisfied=not missing,
        required=tuple(required),
        missing=tuple(missing),
    )
