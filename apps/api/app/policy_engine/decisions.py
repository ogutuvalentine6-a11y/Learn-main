from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple

POLICY_VERSION = "2.0.0"


class DecisionCode(str, Enum):
    ALLOW = "allow"
    DENY_INVALID_INPUT = "deny_invalid_input"
    DENY_INVALID_PRINCIPAL = "deny_invalid_principal"
    DENY_UNKNOWN_RESOURCE = "deny_unknown_resource"
    DENY_UNKNOWN_ACTION = "deny_unknown_action"
    DENY_NO_GRANT = "deny_no_grant"
    DENY_MISSING_TARGET = "deny_missing_target"
    DENY_TARGET_MISMATCH = "deny_target_mismatch"
    DENY_UNVERIFIED_TARGET = "deny_unverified_target"
    DENY_OUT_OF_SCOPE = "deny_out_of_scope"
    DENY_CONDITION = "deny_condition"
    DENY_INTERNAL_ERROR = "deny_internal_error"


@dataclass(frozen=True)
class Decision:
    """INTERNAL: record in the audit log; never return the fields below to clients.
    Return client_message only (404 when conceal_existence, else 403)."""
    allowed: bool
    code: DecisionCode
    principal_id: str
    resource: str
    action: str
    grant_ok: bool = False
    scope_ok: bool = False
    context_ok: bool = False
    grant_source: Optional[str] = None      # "role" | "runtime"
    grant_id: Optional[str] = None
    required_conditions: Tuple[str, ...] = ()
    missing_conditions: Tuple[str, ...] = ()
    conceal_existence: bool = False
    policy_version: str = POLICY_VERSION

    @property
    def client_message(self) -> str:
        if self.allowed:
            return "OK"
        return "Not found" if self.conceal_existence else "Access denied"
