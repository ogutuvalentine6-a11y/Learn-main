from datetime import datetime, timezone
from urllib.parse import urlparse

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, field_validator

from app.core.tenant import require_course_access
from app.db.mongodb import get_database
from app.dependencies import get_current_user, require_role, write_rate_guard
from app.models.user import UserInDB

router = APIRouter(
    prefix="/api/lesson-materials",
    tags=["lesson-materials"],
)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _object_id(value: str, field_name: str) -> ObjectId:
    try:
        return ObjectId(value)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {field_name}",
        )


def _validate_cloudinary_url(value: str) -> str:
    parsed = urlparse(value)

    if (
        parsed.scheme != "https"
        or parsed.hostname != "res.cloudinary.com"
        or not parsed.path
    ):
        raise ValueError(
            "fileUrl must be an HTTPS Cloudinary resource URL"
        )

    return value


class LessonMaterialRequest(BaseModel):
    courseId: str
    sessionId: str
    fileUrl: str

    @field_validator("fileUrl")
    @classmethod
    def validate_file_url(cls, value: str) -> str:
        return _validate_cloudinary_url(value)


async def _get_session(course_id: str, session_id: str):
    course_oid = _object_id(course_id, "courseId")
    session_oid = _object_id(session_id, "sessionId")

    session = await get_database().sessions.find_one({
        "_id": session_oid,
        "courseId": course_oid,
    })

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Lesson not found",
        )

    return course_oid, session


async def _check_student_enrollment(
    auth: UserInDB,
    course_oid: ObjectId,
) -> None:
    enrollment = await get_database().enrollments.find_one({
        "studentId": ObjectId(auth.id),
        "courseId": course_oid,
        "paymentStatus": "paid",
    })

    if not enrollment:
        raise HTTPException(
            status_code=403,
            detail="Paid course enrollment required",
        )


@router.get("")
async def list_lesson_materials(
    sessionId: str = Query(...),
    auth: UserInDB = Depends(get_current_user),
):
    session_oid = _object_id(sessionId, "sessionId")

    session = await get_database().sessions.find_one({
        "_id": session_oid,
    })

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Lesson not found",
        )

    course_id = str(session["courseId"])

    await require_course_access(
        auth,
        course_id,
        require_assignment=auth.role == "staff",
    )

    if auth.role == "student":
        await _check_student_enrollment(
            auth,
            session["courseId"],
        )

    return {
        "sessionId": str(session["_id"]),
        "materials": session.get("materialUrls", []),
    }


@router.post("", status_code=201)
async def attach_lesson_material(
    payload: LessonMaterialRequest,
    auth: UserInDB = Depends(require_role("staff", "admin")),
    _rate_limit: None = Depends(write_rate_guard),
):
    course_oid, session = await _get_session(
        payload.courseId,
        payload.sessionId,
    )

    await require_course_access(
        auth,
        str(course_oid),
        require_assignment=auth.role == "staff",
    )

    result = await get_database().sessions.update_one(
        {
            "_id": session["_id"],
            "courseId": course_oid,
        },
        {
            "$addToSet": {
                "materialUrls": payload.fileUrl,
            },
            "$set": {
                "updatedAt": _utcnow(),
            },
        },
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Lesson not found",
        )

    updated = await get_database().sessions.find_one({
        "_id": session["_id"],
    })

    return {
        "ok": True,
        "sessionId": str(session["_id"]),
        "materials": updated.get("materialUrls", []),
    }


@router.delete("")
async def detach_lesson_material(
    courseId: str = Query(...),
    sessionId: str = Query(...),
    fileUrl: str = Query(...),
    auth: UserInDB = Depends(require_role("staff", "admin")),
    _rate_limit: None = Depends(write_rate_guard),
):
    _validate_cloudinary_url(fileUrl)

    course_oid, session = await _get_session(
        courseId,
        sessionId,
    )

    await require_course_access(
        auth,
        str(course_oid),
        require_assignment=auth.role == "staff",
    )

    result = await get_database().sessions.update_one(
        {
            "_id": session["_id"],
            "courseId": course_oid,
        },
        {
            "$pull": {
                "materialUrls": fileUrl,
            },
            "$set": {
                "updatedAt": _utcnow(),
            },
        },
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Lesson not found",
        )

    updated = await get_database().sessions.find_one({
        "_id": session["_id"],
    })

    return {
        "ok": True,
        "sessionId": str(session["_id"]),
        "materials": updated.get("materialUrls", []),
    }
