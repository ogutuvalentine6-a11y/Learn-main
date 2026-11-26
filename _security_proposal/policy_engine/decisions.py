from __future__ import annotations
from dataclasses import dataclass
from enum import Enum


class DecisionCode(str, Enum):
    ALLOW = "allow"
    DENY_UNKNOWN_ROLE = "deny_unknown_role"
    DENY_NO_GRANT = "deny_no_grant"
    DENY_OUT_OF_SCOPE = "deny_out_of_scope"
    DENY_MISSING_SCOPE = "deny_missing_scope"
    DENY_CONDITION = "deny_condition"
    DENY_UNKNOWN_RESOURCE = "deny_unknown_resource"
    DENY_UNKNOWN_ACTION = "deny_unknown_action"


@dataclass(frozen=True)
class Decision:
    allowed: bool
    code: DecisionCode
    principal_id: str
    resource: str
    action: str
    grant_ok: bool
    scope_ok: bool
    conditions_ok: bool
    required_conditions: tuple = ()
    explanation: str = ""
    policy_version: str = "v1"
