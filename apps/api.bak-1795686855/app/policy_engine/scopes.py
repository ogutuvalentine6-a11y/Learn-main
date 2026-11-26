from __future__ import annotations

from dataclasses import dataclass
from typing import FrozenSet, Optional, Tuple

from .enums import NoteVisibility, Resource, Scope, Sensitivity
from .principals import ScopeNode

HIERARCHY_LEVEL = {
    Scope.GLOBAL: 0, Scope.REGION: 1, Scope.COUNTRY: 2, Scope.COUNTY: 3,
    Scope.INSTITUTION: 4, Scope.CAMPUS: 5, Scope.DEPARTMENT: 6, Scope.COURSE: 7,
}


@dataclass(frozen=True)
class TargetContext:
    """Built ONLY by the service layer from authoritative DB lookups (never from request data).
    scope_chain is root-first, e.g. (GLOBAL platform, COUNTRY KE, INSTITUTION i1, CAMPUS c1).
    chain_verified must be True only when the chain was resolved from the DB for this record."""
    resource: Resource
    scope_chain: Tuple[ScopeNode, ...]
    chain_verified: bool = False
    sensitivity: Sensitivity = Sensitivity.INTERNAL
    owner_id: Optional[str] = None
    member_ids: FrozenSet[str] = frozenset()      # enrolled / assigned users (verified)
    guardian_ids: FrozenSet[str] = frozenset()    # verified guardians of owner
    guardian_consent: bool = False
    tenant_active: bool = True
    note_visibility: Optional[NoteVisibility] = None
    shared_with: FrozenSet[str] = frozenset()


def chain_is_well_formed(chain: object) -> bool:
    """Non-empty, root-first, strictly descending hierarchy, no SELF, no duplicates."""
    if not isinstance(chain, tuple) or not chain:
        return False
    last = -1
    for node in chain:
        if not isinstance(node, ScopeNode):
            return False
        level = HIERARCHY_LEVEL.get(node.scope)
        if level is None or level <= last:
            return False
        last = level
    return True


def anchor_matches(anchor: ScopeNode, target: TargetContext, user_id: str) -> bool:
    """True iff the anchor node is part of the target's verified chain (or SELF relationship holds)."""
    if anchor.scope is Scope.SELF:
        return anchor.scope_id == user_id and (
            target.owner_id == user_id
            or user_id in target.member_ids
            or user_id in target.guardian_ids
        )
    return anchor in target.scope_chain
