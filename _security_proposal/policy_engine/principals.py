from __future__ import annotations
from dataclasses import dataclass, field
from typing import Mapping, Optional

from .enums import MFA, Purpose, Role, Scope


@dataclass(frozen=True)
class ScopeNode:
    scope: Scope
    scope_id: str


@dataclass(frozen=True)
class Principal:
    """Trusted identity constructed by the service layer from JWT + DB lookups.
    The service MUST NOT copy scope values from the incoming request."""
    user_id: str
    role: Role
    scope_chain: tuple
    mfa: MFA = MFA.NONE
    purpose: Optional[Purpose] = None
    session_age_seconds: int = 0
    account_verified: bool = False
    account_active: bool = True
    attributes: Mapping[str, object] = field(default_factory=dict)
