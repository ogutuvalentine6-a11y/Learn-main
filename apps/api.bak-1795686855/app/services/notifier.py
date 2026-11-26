"""High-level notification helpers — fire-and-forget, never raise.

Wraps the low-level create_notification() so callers don't need to
import the notifications router or handle bulk-enrollment lookups.
"""
import logging
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException

from app.core.tenant import require_course_membership
from app.db.mongodb import get_database

logger = logging.getLogger("learn.notifier")


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


async def notify_user(
    user_id: str, kind: str, title: str, body: str = "", link: str = "",
) -> None:
    try:
        await get_database().notifications.insert_one({
            "userId": ObjectId(user_id),
            "kind": kind,
            "title": title,
            "body": body,
            "link": link,
            "read": False,
            "createdAt": _utcnow(),
        })
    except Exception as exc:
        logger.warning("notify_user failed: %s", exc)


async def notify_course_students(
    course_id: str, kind: str, title: str, body: str = "", link: str = "",
) -> int:
    """Notify every paid-enrolled student in a course.

    Returns count of notifications created. Never raises.
    """
    if not course_id:
        return 0
    try:
        db = get_database()
        cid = ObjectId(course_id)
        course = await db.courses.find_one({"_id": cid})
        if not course:
            return 0
        cursor = db.enrollments.find(
            {"courseId": cid, "paymentStatus": "paid"},
            {"studentId": 1},
        )
        docs = []
        now = _utcnow()
        async for e in cursor:
            if course.get("institutionId"):
                try:
                    membership = await require_course_membership(
                        str(e["studentId"]),
                        course_id,
                    )
                except HTTPException as exc:
                    if exc.status_code not in (403, 404):
                        raise
                    logger.info(
                        "Skipping course notification for inactive/out-of-scope "
                        "student %s in course %s: %s",
                        e.get("studentId"),
                        course_id,
                        exc.detail,
                    )
                    continue
                if membership.get("role") != "student":
                    continue
            docs.append({
                "userId": e["studentId"],
                "kind": kind,
                "title": title,
                "body": body,
                "link": link,
                "read": False,
                "createdAt": now,
            })
        if docs:
            await db.notifications.insert_many(docs)
        return len(docs)
    except Exception as exc:
        logger.warning("notify_course_students failed: %s", exc)
        return 0
