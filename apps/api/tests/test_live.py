"""Live classes — session lifecycle, attendance, and access control."""

from datetime import datetime, timedelta, timezone


def _session_payload(**overrides):
    payload = {
        "title": "Test Live Class",
        "description": "Live class integration test",
        "scheduledAt": (
            datetime.now(timezone.utc) + timedelta(hours=1)
        ).isoformat(),
        "durationMinutes": 60,
    }
    payload.update(overrides)
    return payload


async def _create_session(admin_client, **overrides):
    response = await admin_client.post(
        "/api/live/sessions",
        json=_session_payload(**overrides),
    )
    assert response.status_code == 201, response.text
    return response.json()


async def test_admin_creates_open_live_session(admin_client):
    session = await _create_session(admin_client)

    assert session["title"] == "Test Live Class"
    assert session["status"] == "scheduled"
    assert session["roomName"]
    assert session["joinUrl"].startswith("https://meet.jit.si/")


async def test_student_can_join_and_leave_open_session(
    admin_client, student_client,
):
    session = await _create_session(admin_client)

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 200, joined.text
    assert joined.json()["attendanceId"]
    assert joined.json()["sessionTitle"] == session["title"]

    left = await student_client.post(
        f"/api/live/sessions/{session['_id']}/leave"
    )
    assert left.status_code == 200
    assert left.json()["ok"] is True
    assert left.json()["durationSeconds"] >= 0


async def test_cancelled_session_cannot_be_joined(
    admin_client, student_client,
):
    session = await _create_session(admin_client)

    cancelled = await admin_client.post(
        f"/api/live/sessions/{session['_id']}/cancel"
    )
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 400


async def test_ended_session_cannot_be_joined(
    admin_client, student_client,
):
    session = await _create_session(
        admin_client,
        scheduledAt=(
            datetime.now(timezone.utc) - timedelta(hours=2)
        ).isoformat(),
        durationMinutes=30,
    )

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 400


async def test_student_cannot_view_attendance_report(
    admin_client, student_client,
):
    session = await _create_session(admin_client)

    response = await student_client.get(
        f"/api/live/sessions/{session['_id']}/attendance"
    )
    assert response.status_code == 403


async def test_host_can_view_attendance_report(
    admin_client, student_client,
):
    session = await _create_session(admin_client)

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 200

    report = await admin_client.get(
        f"/api/live/sessions/{session['_id']}/attendance"
    )
    assert report.status_code == 200, report.text
    assert len(report.json()) == 1
    assert report.json()[0]["userRole"] == "student"


async def test_unpaid_student_cannot_view_or_join_course_session(
    admin_client, student_client, sample_course,
):
    session = await _create_session(
        admin_client,
        courseId=sample_course["_id"],
    )

    viewed = await student_client.get(
        f"/api/live/sessions/{session['_id']}"
    )
    assert viewed.status_code == 403

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 403


async def test_student_enrolled_in_different_course_cannot_access_session(
    admin_client, student_client, student_user, sample_course, db,
):
    from bson import ObjectId

    other_course_id = ObjectId()

    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": other_course_id,
        "paymentStatus": "paid",
    })

    session = await _create_session(
        admin_client,
        courseId=sample_course["_id"],
    )

    viewed = await student_client.get(
        f"/api/live/sessions/{session['_id']}"
    )
    assert viewed.status_code == 403

    joined = await student_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 403


async def test_staff_assigned_to_different_course_cannot_access_session(
    admin_client, staff_client, staff_user, sample_course, db,
):
    from bson import ObjectId

    await db.staffassignments.insert_one({
        "staffId": ObjectId(staff_user["_id"]),
        "courseId": ObjectId(),
    })

    session = await _create_session(
        admin_client,
        courseId=sample_course["_id"],
    )

    viewed = await staff_client.get(
        f"/api/live/sessions/{session['_id']}"
    )
    assert viewed.status_code == 403

    joined = await staff_client.post(
        f"/api/live/sessions/{session['_id']}/join"
    )
    assert joined.status_code == 403
