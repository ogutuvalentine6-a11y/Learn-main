import asyncio

from app.core.policy_adapter import build_shadow_context, map_role


def test_existing_role_mapping_is_explicit():
    assert map_role("student") == "student"
    assert map_role("staff") == "lecturer"
    assert map_role("admin") == "platform_admin"
    assert map_role("guardian") == "parent"
    assert map_role("unknown") == ""


async def test_enforced_course_resource_guard_denies_unsupported_role(student_user):
    from app.core.tenant import require_policy_and_course_access
    from app.models.user import UserInDB
    from app.policy_engine import Action, Resource
    from fastapi import HTTPException

    principal = await __import__("app.db.mongodb", fromlist=["get_database"]).get_database().users.find_one({"_id": __import__("bson").ObjectId(student_user["_id"])})
    principal["_id"] = str(principal["_id"])
    auth = UserInDB(**principal)

    try:
        await require_policy_and_course_access(auth, "000000000000000000000000", Resource.COURSE, Action.DELETE)
        assert False, "unsupported course delete should deny"
    except HTTPException as exc:
        assert exc.status_code in (403, 404)


async def test_shadow_context_is_db_derived(student_user):
    context = await build_shadow_context(student_user["_id"], "course", "read")
    assert context["allowed"] is True
    assert context["policy_role"] == "student"
    assert context["shadow"] is True
