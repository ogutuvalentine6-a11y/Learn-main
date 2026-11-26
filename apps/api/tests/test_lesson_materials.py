"""Lesson material attachment, enrollment, and authorization tests."""

from datetime import datetime, timezone

from bson import ObjectId
from app.db.mongodb import get_database


CLOUDINARY_URL = (
    "https://res.cloudinary.com/demo/raw/upload/test-material.pdf"
)


async def _create_session(admin_client, sample_course):
    response = await admin_client.post(
        "/api/session-create",
        json={
            "courseId": sample_course["_id"],
            "orderIndex": 1,
            "title": "Test Lesson",
            "notes": "Lesson material test",
            "materialUrls": [],
        },
    )
    assert response.status_code == 201, response.text
    return response.json()["_id"]


async def _enroll_student(student_user, sample_course):
    db = get_database()
    now = datetime.now(timezone.utc)

    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(sample_course["_id"]),
        "paymentStatus": "paid",
        "currentSessionOrder": 1,
        "completedAt": None,
        "createdAt": now,
        "updatedAt": now,
    })


async def test_admin_can_attach_list_and_detach_material(
    admin_client,
    sample_course,
):
    session_id = await _create_session(admin_client, sample_course)

    attached = await admin_client.post(
        "/api/lesson-materials",
        json={
            "courseId": sample_course["_id"],
            "sessionId": session_id,
            "fileUrl": CLOUDINARY_URL,
        },
    )
    assert attached.status_code == 201, attached.text
    assert CLOUDINARY_URL in attached.json()["materials"]

    listed = await admin_client.get(
        "/api/lesson-materials",
        params={"sessionId": session_id},
    )
    assert listed.status_code == 200, listed.text
    assert CLOUDINARY_URL in listed.json()["materials"]

    detached = await admin_client.delete(
        "/api/lesson-materials",
        params={
            "courseId": sample_course["_id"],
            "sessionId": session_id,
            "fileUrl": CLOUDINARY_URL,
        },
    )
    assert detached.status_code == 200, detached.text
    assert CLOUDINARY_URL not in detached.json()["materials"]


async def test_paid_student_can_view_lesson_materials(
    admin_client,
    student_client,
    student_user,
    sample_course,
):
    session_id = await _create_session(admin_client, sample_course)

    attached = await admin_client.post(
        "/api/lesson-materials",
        json={
            "courseId": sample_course["_id"],
            "sessionId": session_id,
            "fileUrl": CLOUDINARY_URL,
        },
    )
    assert attached.status_code == 201, attached.text

    await _enroll_student(student_user, sample_course)

    response = await student_client.get(
        "/api/lesson-materials",
        params={"sessionId": session_id},
    )
    assert response.status_code == 200, response.text
    assert CLOUDINARY_URL in response.json()["materials"]


async def test_unpaid_student_cannot_view_materials(
    admin_client,
    student_client,
    sample_course,
):
    session_id = await _create_session(admin_client, sample_course)

    response = await student_client.get(
        "/api/lesson-materials",
        params={"sessionId": session_id},
    )
    assert response.status_code == 403


async def test_student_cannot_attach_material(
    student_client,
    sample_course,
):
    response = await student_client.post(
        "/api/lesson-materials",
        json={
            "courseId": sample_course["_id"],
            "sessionId": ObjectId().__str__(),
            "fileUrl": CLOUDINARY_URL,
        },
    )
    assert response.status_code == 403


async def test_non_cloudinary_url_is_rejected(
    admin_client,
    sample_course,
):
    session_id = await _create_session(admin_client, sample_course)

    response = await admin_client.post(
        "/api/lesson-materials",
        json={
            "courseId": sample_course["_id"],
            "sessionId": session_id,
            "fileUrl": "https://example.com/material.pdf",
        },
    )
    assert response.status_code == 422
