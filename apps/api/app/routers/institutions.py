from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query

from app.db.mongodb import get_database
from app.dependencies import require_role
from app.models.institution import (
    InstitutionCreate, InstitutionInDB, InstitutionUpdate,
    MembershipCreate, MembershipInDB,
)
from app.models.user import UserInDB
from app.services.logger import log_action

router = APIRouter(prefix="/api/institutions", tags=["institutions"])


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _oid(value: str, field: str = "id") -> ObjectId:
    try:
        return ObjectId(value)
    except Exception:
        raise HTTPException(status_code=400, detail=f"Invalid {field}")


async def resolved_memberships(user_id: str) -> list[dict]:
    db = get_database()
    return await db.institution_memberships.find({
        "userId": ObjectId(user_id), "status": "active",
    }).to_list(length=500)


async def resolve_ancestor_ids(db, institution_oid: ObjectId) -> list[str]:
    ancestors: list[str] = []
    current = await db.institutions.find_one({"_id": institution_oid})
    seen = set()
    while current:
        ancestors.append(str(current["_id"]))
        seen.add(str(current["_id"]))
        parent_id = current.get("parentId")
        if not parent_id:
            break
        if parent_id in seen:
            raise HTTPException(status_code=400, detail="Invalid institution hierarchy cycle")
        current = await db.institutions.find_one({"_id": _oid(parent_id)})
    return ancestors


async def refresh_descendant_ancestor_ids(db, institution_oid: ObjectId) -> None:
    queue = [institution_oid]
    visited = {str(institution_oid)}

    while queue:
        parent_oid = queue.pop(0)
        parent_id = str(parent_oid)

        children = await db.institutions.find(
            {"parentId": parent_id}
        ).to_list(length=None)

        for child in children:
            child_oid = child["_id"]
            child_id = str(child_oid)

            if child_id in visited:
                continue

            visited.add(child_id)

            ancestor_ids = await resolve_ancestor_ids(db, child_oid)
            await db.institutions.update_one(
                {"_id": child_oid},
                {"$set": {"ancestorIds": ancestor_ids}},
            )

            queue.append(child_oid)


async def require_institution_membership(auth: UserInDB, institution_id: str) -> dict:
    if auth.role == "admin":
        return {"role": "platform_admin", "institutionId": institution_id}
    memberships = await resolved_memberships(auth.id)
    institution_oid = str(_oid(institution_id))
    for membership in memberships:
        anchor = str(membership["institutionId"])
        if anchor == institution_oid:
            return membership
        db = get_database()
        target = await db.institutions.find_one({"_id": _oid(institution_id)})
        if target and anchor in target.get("ancestorIds", []):
            return membership
    raise HTTPException(status_code=403, detail="Outside institution scope")


@router.post("", response_model=InstitutionInDB, status_code=201)
async def create_institution(
    payload: InstitutionCreate,
    auth: UserInDB = Depends(require_role("admin")),
):
    db = get_database()
    parent_oid = _oid(payload.parentId) if payload.parentId else None
    if parent_oid:
        parent = await db.institutions.find_one({"_id": parent_oid})
        if not parent:
            raise HTTPException(status_code=404, detail="Parent institution not found")

    now = _now()
    doc = {
        "name": payload.name,
        "kind": payload.kind,
        "parentId": str(parent_oid) if parent_oid else None,
        "ancestorIds": [],
        "countryCode": payload.countryCode.upper() if payload.countryCode else None,
        "status": "active",
        "createdAt": now,
        "updatedAt": now,
    }
    result = await db.institutions.insert_one(doc)
    oid = result.inserted_id
    ancestor_ids = await resolve_ancestor_ids(db, oid)
    await db.institutions.update_one({"_id": oid}, {"$set": {"ancestorIds": ancestor_ids}})
    doc["_id"] = oid
    doc["ancestorIds"] = ancestor_ids
    await log_action(actorId=auth.id, action="institution_create", target=str(oid), meta={"kind": payload.kind})
    return InstitutionInDB(**doc)


@router.get("", response_model=list[InstitutionInDB])
async def list_institutions(
    limit: int = Query(default=100, ge=1, le=500),
    auth: UserInDB = Depends(require_role("admin", "staff", "student", "guardian")),
):
    db = get_database()
    if auth.role == "admin":
        cursor = db.institutions.find({"status": "active"}).sort("name", 1).limit(limit)
    else:
        memberships = await resolved_memberships(auth.id)
        ids = [m["institutionId"] for m in memberships]
        expanded = set(ids)
        for institution in await db.institutions.find({"_id": {"$in": ids}}).to_list(length=500):
            expanded.update(_oid(x) for x in institution.get("ancestorIds", []) if x)
        cursor = db.institutions.find({"_id": {"$in": list(expanded)}, "status": "active"}).sort("name", 1).limit(limit)
    return [InstitutionInDB(**doc) async for doc in cursor]


@router.patch("/{institution_id}", response_model=InstitutionInDB)
async def update_institution(
    institution_id: str,
    payload: InstitutionUpdate,
    auth: UserInDB = Depends(require_role("admin")),
):
    oid = _oid(institution_id, "institutionId")
    db = get_database()
    existing = await db.institutions.find_one({"_id": oid})
    if not existing:
        raise HTTPException(status_code=404, detail="Institution not found")

    updates = payload.model_dump(exclude_unset=True, exclude_none=True)
    if "parentId" in updates:
        parent = updates["parentId"]
        if parent:
            parent_oid = _oid(parent, "parentId")
            if parent_oid == oid:
                raise HTTPException(status_code=400, detail="Institution cannot be its own parent")
            if not await db.institutions.find_one({"_id": parent_oid}):
                raise HTTPException(status_code=404, detail="Parent institution not found")
            candidate = await db.institutions.find_one({"_id": parent_oid})
            seen = {institution_id}
            while candidate:
                candidate_id = str(candidate["_id"])
                if candidate_id in seen:
                    raise HTTPException(status_code=400, detail="Invalid institution hierarchy cycle")
                seen.add(candidate_id)
                candidate_parent = candidate.get("parentId")
                if not candidate_parent:
                    break
                candidate = await db.institutions.find_one({"_id": _oid(candidate_parent)})
            updates["parentId"] = str(parent_oid)
        else:
            updates["parentId"] = None

    updates["updatedAt"] = _now()
    updated = await db.institutions.find_one_and_update({"_id": oid}, {"$set": updates}, return_document=True)
    refreshed = await db.institutions.find_one({"_id": oid})
    if refreshed:
        ancestors = await resolve_ancestor_ids(db, oid)
        await db.institutions.update_one({"_id": oid}, {"$set": {"ancestorIds": ancestors}})
        refreshed["ancestorIds"] = ancestors
        await refresh_descendant_ancestor_ids(db, oid)
    await log_action(actorId=auth.id, action="institution_update", target=institution_id, meta=payload.model_dump(exclude_none=True))
    return InstitutionInDB(**refreshed)


@router.post("/memberships", response_model=MembershipInDB, status_code=201)
async def create_membership(
    payload: MembershipCreate,
    auth: UserInDB = Depends(require_role("admin")),
):
    db = get_database()
    user_oid = _oid(payload.userId, "userId")
    institution_oid = _oid(payload.institutionId, "institutionId")
    if not await db.users.find_one({"_id": user_oid, "status": "active"}):
        raise HTTPException(status_code=404, detail="Active user not found")
    if not await db.institutions.find_one({"_id": institution_oid, "status": "active"}):
        raise HTTPException(status_code=404, detail="Active institution not found")

    now = _now()
    doc = await db.institution_memberships.find_one_and_update(
        {"userId": user_oid, "institutionId": institution_oid},
        {"$set": {"role": payload.role, "status": "active", "updatedAt": now}, "$setOnInsert": {"createdAt": now}},
        upsert=True,
        return_document=True,
    )
    await log_action(actorId=auth.id, action="institution_membership_change", target=str(doc["_id"]), meta={"userId": payload.userId, "institutionId": payload.institutionId, "role": payload.role, "status": "active"})
    return MembershipInDB(**doc)


@router.delete("/memberships/{membership_id}")
async def revoke_membership(
    membership_id: str,
    auth: UserInDB = Depends(require_role("admin")),
):
    oid = _oid(membership_id, "membershipId")
    db = get_database()
    doc = await db.institution_memberships.find_one_and_update(
        {"_id": oid, "status": "active"},
        {"$set": {"status": "revoked", "updatedAt": _now()}},
        return_document=True,
    )
    if not doc:
        raise HTTPException(status_code=404, detail="Active membership not found")

    institution_oid = doc["institutionId"]
    institution_ids = {str(institution_oid)}
    institution_ids.update(str(n["_id"]) for n in await db.institutions.find({
        "ancestorIds": str(institution_oid),
    }).to_list(length=1000))

    institution_courses = await db.courses.find({
        "institutionId": {"$in": list(institution_ids)},
    }).to_list(length=1000)
    course_ids = [c["_id"] for c in institution_courses]
    if course_ids:
        await db.staffassignments.delete_many({
            "staffId": doc["userId"], "courseId": {"$in": course_ids},
        })

    await log_action(actorId=auth.id, action="institution_membership_change", target=membership_id, meta={"status": "revoked", "userId": str(doc["userId"]), "institutionId": str(doc["institutionId"]), "assignmentsRevoked": len(course_ids)})
    return {"ok": True}
