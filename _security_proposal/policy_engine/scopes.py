from __future__ import annotations
from dataclasses import dataclass
from typing import Optional

from .enums import Resource, Sensitivity
from .principals import ScopeNode


@dataclass(frozen=True)
class TargetContext:
    """Built by the service layer from trusted DB lookups, NOT from request data."""
    resource: Resource
    scope_chain: tuple
    sensitivity: Sensitivity = Sensitivity.INTERNAL
    owner_id: Optional[str] = None
    institution_id: Optional[str] = None


def scope_contains(principal_chain: tuple, target_chain: tuple) -> bool:
    """True iff principal_chain is a prefix of target_chain."""
    if len(principal_chain) > len(target_chain):
        return False
    return principal_chain == target_chain[: len(principal_chain)]
