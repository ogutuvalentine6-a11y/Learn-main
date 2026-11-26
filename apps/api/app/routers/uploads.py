from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, field_validator

from app.core.config import get_settings
from app.core.tenant import require_course_access
from app.db.mongodb import get_database
from app.dependencies import require_role
from app.models.progress import ProgressInDB
from app.models.user import UserInDB
from app.services.cloudinary_service import generate_upload_signature
from app.services.rate_limiter import enforce

router = APIRouter(prefix="/api", tags=["uploads"])
settings = get_settings()


class MaterialUploadRequest(BaseModel):
    courseId: str
    sessionId: str


class StudentFileUploadRequest(BaseModel):
    sessionId: str
    fileUrl: str

    @field_validator("fileUrl")
    @classmethod
    def validate_submission_url(cls, value: str) -> str:
        from urllib.parse import urlparse
        parsed = urlparse(value)
        if parsed.scheme != "https" or parsed.netloc.lower() != "res.cloudinary.com":
            raise ValueError("fileUrl must be an HTTPS res.cloudinary.com URL")
        return value


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


@router.post("/upload-material")
async def upload_material(
    payload: MaterialUploadRequest,
    request: Request,
    auth: UserInDB = Depends(require_role("staff", "admin")),
):
    if not await enforce("upload", request):
        raise HTTPException(status_code=429, detail="Too many uploads")

    db = get_database()
    try:
        course_oid = ObjectId(payload.courseId)
        session_oid = ObjectId(payload.sessionId)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid courseId or sessionId")

    course = await db.courses.find_one({"_id": course_oid})
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    await require_course_access(
        auth,
        str(course_oid),
        require_assignment=auth.role == "staff",
    )

    session = await db.sessions.find_one({
        "_id": session_oid,
        "courseId": course_oid,
    })
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    folder = f"learning-platform/materials/{payload.courseId}/{payload.sessionId}"
    sig = generate_upload_signature({"folder": folder})
    return {
        "signature": sig["signature"],
        "timestamp": sig["timestamp"],
        "folder": folder,
        "apiKey": settings.CLOUDINARY_API_KEY,
    }


@router.get("/upload-student-file")
async def upload_student_file_signature(
    sessionId: str,
    request: Request,
    auth: UserInDB = Depends(require_role("student")),
):
    if not await enforce("upload", request):
        raise HTTPException(status_code=429, detail="Too many uploads")

    try:
        session_oid = ObjectId(sessionId)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid sessionId")

    db = get_database()
    session = await db.sessions.find_one({"_id": session_oid})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    await require_course_access(auth, str(session["courseId"]))
    enrollment = await db.enrollments.find_one({
        "studentId": ObjectId(auth.id),
        "courseId": session["courseId"],
        "paymentStatus": "paid",
    })
    if not enrollment:
        raise HTTPException(status_code=403, detail="Course not paid")

    folder = f"learning-platform/submissions/{auth.id}/{sessionId}"
    sig = generate_upload_signature({"folder": folder})
    return {
        "signature": sig["signature"],
        "timestamp": sig["timestamp"],
        "folder": folder,
        "apiKey": settings.CLOUDINARY_API_KEY,
    }


@router.post("/upload-student-file", response_model=ProgressInDB)
async def upload_student_file_record(
    payload: StudentFileUploadRequest,
    request: Request,
    auth: UserInDB = Depends(require_role("student")),
):
    if not await enforce("upload", request):
        raise HTTPException(status_code=429, detail="Too many uploads")

    db = get_database()
    try:
        session_oid = ObjectId(payload.sessionId)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid sessionId")

    session = await db.sessions.find_one({"_id": session_oid})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    await require_course_access(auth, str(session["courseId"]))
    enrollment = await db.enrollments.find_one({
        "studentId": ObjectId(auth.id),
        "courseId": session["courseId"],
        "paymentStatus": "paid",
    })
    if not enrollment:
        raise HTTPException(status_code=403, detail="Course not paid")

    now = _utcnow()
    progress = await db.progresses.find_one_and_update(
        {"studentId": ObjectId(auth.id), "sessionId": session["_id"]},
        {
            "$set": {
                "courseId": session["courseId"],
                "sessionId": session["_id"],
                "uploadUrl": payload.fileUrl,
                "status": "awaiting_review",
                "submittedAt": now,
                "updatedAt": now,
            },
            "$setOnInsert": {
                "studentId": ObjectId(auth.id),
                "createdAt": now,
            },
        },
        upsert=True,
        return_document=True,
    )
    return ProgressInDB(**progress)
