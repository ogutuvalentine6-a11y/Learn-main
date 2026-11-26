from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException, status

from app.db.mongodb import get_database
from app.models.user import UserInDB
from app.policy_engine import (
    Action, MFA, Principal, Resource, Role, Scope, ScopeNode,
    Sensitivity, TargetContext, evaluate,
)


async def get_active_memberships(user_id: str) -> list[dict]:
    return await get_database().institution_memberships.find({
        "userId": ObjectId(user_id),
        "status": "active",
    }).to_list(length=500)


async def require_user_institution_access(
    user_id: str,
    institution_id: str,
) -> dict:
    """Return an active direct/ancestor membership for a specific user."""
    try:
        target_oid = ObjectId(institution_id)
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user or institution id")

    db = get_database()
    user = await db.users.find_one({"_id": user_oid, "status": "active"})
    if not user:
        raise HTTPException(status_code=404, detail="Active user not found")
    target = await db.institutions.find_one({"_id": target_oid, "status": "active"})
    if not target:
        raise HTTPException(status_code=404, detail="Institution not found")

    for membership in await get_active_memberships(str(user_oid)):
        anchor = membership["institutionId"]
        if anchor == target_oid or str(anchor) in target.get("ancestorIds", []):
            return membership

    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Outside institution scope")


async def require_course_membership(user_id: str, course_id: str) -> dict:
    """Require a user's active membership in a course's institution, if scoped."""
    try:
        course_oid = ObjectId(course_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid courseId")

    course = await get_database().courses.find_one({"_id": course_oid})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    institution_id = course.get("institutionId")
    if not institution_id:
        return {}
    return await require_user_institution_access(user_id, str(institution_id))


async def accessible_course_ids_for_user(
    user_id: str,
    course_ids: list[ObjectId],
) -> list[ObjectId]:
    """Return candidate courses whose institution is active and user-accessible."""
    if not course_ids:
        return []
    try:
        user_oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid user id")

    db = get_database()
    user = await db.users.find_one(
        {"_id": user_oid, "status": "active"},
        {"_id": 1, "role": 1},
    )
    if not user:
        raise HTTPException(status_code=404, detail="Active user not found")

    memberships = await get_active_memberships(str(user_oid))
    allowed_membership_roles = {
        "student": {"student"},
        "staff": {
            "staff", "teacher", "lecturer",
            "institution_admin", "campus_admin", "department_admin",
        },
        "guardian": {"parent"},
    }.get(user.get("role"))
    institution_ids = {
        membership["institutionId"]
        for membership in memberships
        if allowed_membership_roles is None
        or membership.get("role") in allowed_membership_roles
    }
    active_institutions = await db.institutions.find({
        "_id": {"$in": list(institution_ids)},
        "status": "active",
    }).to_list(length=500)
    accessible_anchors = {
        str(institution["_id"])
        for institution in active_institutions
    }

    courses = await db.courses.find(
        {"_id": {"$in": course_ids}},
        {"institutionId": 1, "ancestorIds": 1},
    ).to_list(length=1000)
    accessible = []
    for course in courses:
        institution_id = course.get("institutionId")
        if not institution_id:
            accessible.append(course["_id"])
            continue
        if (
            str(institution_id) in accessible_anchors
            or accessible_anchors.intersection(course.get("ancestorIds", []))
        ):
            accessible.append(course["_id"])
    return accessible


async def require_institution_access(
    auth: UserInDB,
    institution_id: str,
    *,
    allow_admin: bool = True,
) -> dict:
    """Fail closed for tenant-sensitive operations.

    Legacy platform admins retain global access. Non-admin access requires
    an exact or verified ancestor membership, so parent institutions are
    not confused with descendants.
    """
    if allow_admin and auth.role == "admin":
        return {"institutionId": institution_id, "role": "platform_admin"}

    try:
        ObjectId(institution_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid institutionId")

    return await require_user_institution_access(auth.id, institution_id)


async def require_course_access(auth: UserInDB, course_id: str, *, require_assignment: bool = False) -> dict:
    """Authorize a course by paid institution assignment where applicable."""
    try:
        course_oid = ObjectId(course_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid courseId")

    db = get_database()
    course = await db.courses.find_one({"_id": course_oid})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    institution_id = course.get("institutionId")
    if institution_id:
        membership = await require_institution_access(auth, institution_id)
        allowed_membership_roles = {
            "student": {"student"},
            "staff": {
                "staff", "teacher", "lecturer",
                "institution_admin", "campus_admin", "department_admin",
            },
            "guardian": {"parent"},
        }
        expected_roles = allowed_membership_roles.get(auth.role)
        if (
            membership.get("role") != "platform_admin"
            and expected_roles is not None
            and membership.get("role") not in expected_roles
        ):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Institution membership role does not permit course access",
            )

    if require_assignment and auth.role != "admin":
        assigned = await db.staffassignments.find_one({
            "staffId": ObjectId(auth.id), "courseId": course_oid,
        })
        if not assigned:
            raise HTTPException(status_code=403, detail="Not assigned to this course")

    return course


async def require_policy_and_course_access(
    auth: UserInDB,
    course_id: str,
    resource: Resource,
    action: Action,
    *,
    require_assignment: bool = False,
) -> dict:
    """Route-family enforcement combining verified tenant scope and policy evaluation.

    Legacy authorization remains the compatibility check; policy evaluation is
    now an enforceable deny gate for this protected route family.
    """
    course = await require_course_access(
        auth,
        course_id,
        require_assignment=require_assignment,
    )

    institution_id = course.get("institutionId")
    if institution_id:
        chain = (
            ScopeNode(Scope.GLOBAL, "learn-platform"),
            ScopeNode(Scope.INSTITUTION, str(institution_id)),
            ScopeNode(Scope.COURSE, str(course_id)),
        )
    else:
        return course

    try:
        policy_role = Role({
            "student": "student",
            "staff": "lecturer",
            "admin": "platform_admin",
            "guardian": "parent",
        }[auth.role])
    except (KeyError, ValueError):
        raise HTTPException(status_code=403, detail="Access denied")

    principal_anchors = chain
    member_ids = frozenset()
    if auth.role == "student" and action is Action.READ:
        enrollment = await get_database().enrollments.find_one({
            "studentId": ObjectId(auth.id),
            "courseId": ObjectId(course_id),
            "paymentStatus": "paid",
        })
        if not enrollment:
            raise HTTPException(status_code=403, detail="Not enrolled")
        principal_anchors = (ScopeNode(Scope.SELF, auth.id),)
        member_ids = frozenset({auth.id})

    principal = Principal(
        user_id=auth.id,
        role=policy_role,
        anchors=principal_anchors,
        mfa=MFA.HARDWARE if getattr(auth, "mfaEnabled", False) else MFA.NONE,
        account_active=auth.status == "active",
        account_verified=bool(auth.emailVerified),
    )
    target = TargetContext(
        resource=resource,
        scope_chain=chain,
        chain_verified=True,
        sensitivity=Sensitivity.INTERNAL,
        owner_id=None,
        member_ids=member_ids,
    )

    decision = evaluate(
        principal,
        resource,
        action,
        target,
        now=datetime.now(timezone.utc),
    )
    if not decision.allowed:
        raise HTTPException(status_code=403, detail="Access denied")

    return course
