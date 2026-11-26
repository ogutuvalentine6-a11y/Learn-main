"""Shadow policy adapter for the existing role model.

This module builds verified, least-privilege policy context and records
disagreements. It does not widen or replace existing authorization yet.
"""
from datetime import datetime, timezone
from typing import Literal

from bson import ObjectId

from app.db.mongodb import get_database
from app.services.logger import log_action
from app.policy_engine import (
    Action, Principal, Resource, Role, Scope, ScopeNode,
    TargetContext, Sensitivity, evaluate,
)

Role = Literal["student", "staff", "admin", "guardian"]

def map_role(role: str) -> str:
    return {
        "student": "student",
        "staff": "lecturer",
        "admin": "platform_admin",
        "guardian": "parent",
    }.get(role, "")

async def build_shadow_context(user_id: str, resource: str, action: str) -> dict:
    """Build context only from the authenticated DB record and course assignments."""
    try:
        oid = ObjectId(user_id)
    except Exception:
        return {"allowed": False, "reason": "invalid_principal"}

    doc = await get_database().users.find_one({"_id": oid})
    if not doc:
        return {"allowed": False, "reason": "unknown_principal"}

    assignments = await get_database().staffassignments.find(
        {"staffId": oid}
    ).to_list(length=200)
    course_ids = [str(a["courseId"]) for a in assignments if a.get("courseId")]

    return {
        "allowed": doc.get("status") == "active",
        "reason": "verified_db_principal",
        "policy_role": map_role(doc.get("role", "")),
        "course_scope": course_ids,
        "account_verified": bool(doc.get("emailVerified", False)),
        "shadow": True,
        "resource": resource,
        "action": action,
    }

async def evaluate_shadow_decision(
    user_id: str,
    legacy_role: str,
    resource: str,
    action: str,
    *,
    institution_id: str | None = None,
) -> dict:
    """Evaluate the existing policy engine in shadow mode only."""
    try:
        policy_role = Role(map_role(legacy_role))
        policy_resource = Resource(resource)
        policy_action = Action(action)
    except (ValueError, TypeError):
        return {"allowed": False, "code": "deny_invalid_input", "shadow": True}

    anchors = ()
    if institution_id:
        anchors = (ScopeNode(Scope.INSTITUTION, institution_id),)

    principal = Principal(
        user_id=user_id,
        role=policy_role,
        anchors=anchors,
        account_active=True,
        account_verified=True,
    )
    target = TargetContext(
        resource=policy_resource,
        scope_chain=anchors,
        chain_verified=bool(institution_id),
        sensitivity=Sensitivity.INTERNAL,
    ) if institution_id else None

    decision = evaluate(
        principal,
        policy_resource,
        policy_action,
        target,
        now=datetime.now(timezone.utc),
    )
    return {
        "allowed": decision.allowed,
        "code": decision.code.value,
        "shadow": True,
        "policy_version": decision.policy_version,
    }


async def record_shadow_decision(*, actor_id: str, decision: dict, target: str) -> None:
    await log_action(
        actorId=actor_id,
        action="policy_shadow_decision",
        target=target,
        meta={
            **decision,
            "evaluatedAt": datetime.now(timezone.utc).isoformat(),
        },
    )
