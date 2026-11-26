from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Tuple

from .enums import MFA, Action, Purpose, Resource, Role, Scope

# No wildcards, no whitespace, no path characters. IDs should be globally unique (UUIDs).
_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:\-]{0,127}")


def valid_id(value: object) -> bool:
    return isinstance(value, str) and _ID_RE.fullmatch(value) is not None


@dataclass(frozen=True)
class ScopeNode:
    scope: Scope
    scope_id: str

    def __post_init__(self) -> None:
        if not isinstance(self.scope, Scope):
            raise ValueError("scope must be a Scope")
        if not valid_id(self.scope_id):
            raise ValueError("invalid scope_id")


@dataclass(frozen=True)
class Grant:
    """Explicit, approved, expiring, scope-limited runtime grant (elevation / delegation / approval).
    Built by the application layer from the approvals table, never from request data."""
    grant_id: str
    resource: Resource
    action: Action
    anchor: ScopeNode
    approved_by: str
    expires_at: datetime
    purpose: Optional[Purpose] = None
    revoked: bool = False

    def __post_init__(self) -> None:
        if not (valid_id(self.grant_id) and valid_id(self.approved_by)):
            raise ValueError("invalid grant identifiers")
        if not isinstance(self.resource, Resource) or not isinstance(self.action, Action):
            raise ValueError("invalid grant resource/action")
        if not isinstance(self.anchor, ScopeNode) or self.anchor.scope is Scope.SELF:
            raise ValueError("grant anchor must be a non-SELF ScopeNode")
        if not isinstance(self.expires_at, datetime) or self.expires_at.tzinfo is None:
            raise ValueError("expires_at must be timezone-aware")
        if self.purpose is not None and not isinstance(self.purpose, Purpose):
            raise ValueError("invalid purpose")


@dataclass(frozen=True)
class Principal:
    """Trusted identity built by the service layer from the verified session + DB.
    One ACTIVE role per request. Defaults are fail-closed."""
    user_id: str
    role: Role
    anchors: Tuple[ScopeNode, ...]
    mfa: MFA = MFA.NONE
    purpose: Optional[Purpose] = None
    session_age_seconds: int = 10 ** 9
    account_active: bool = False
    account_verified: bool = False
    grants: Tuple[Grant, ...] = ()

    def __post_init__(self) -> None:
        if not valid_id(self.user_id):
            raise ValueError("invalid user_id")
        if not isinstance(self.role, Role):
            raise ValueError("role must be a Role")
        if not isinstance(self.anchors, tuple) or not all(isinstance(a, ScopeNode) for a in self.anchors):
            raise ValueError("anchors must be a tuple of ScopeNode")
        if not isinstance(self.mfa, MFA):
            raise ValueError("invalid mfa")
        if self.purpose is not None and not isinstance(self.purpose, Purpose):
            raise ValueError("invalid purpose")
        if (not isinstance(self.session_age_seconds, int) or isinstance(self.session_age_seconds, bool)
                or self.session_age_seconds < 0):
            raise ValueError("invalid session_age_seconds")
        if not isinstance(self.grants, tuple) or not all(isinstance(g, Grant) for g in self.grants):
            raise ValueError("grants must be a tuple of Grant")
