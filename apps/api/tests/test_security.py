"""Security headers, URL scheme rejection, write rate limiter."""


async def test_security_headers_present(client):
    r = await client.get("/health")
    assert r.status_code == 200
    h = r.headers
    assert h.get("x-content-type-options") == "nosniff"
    assert h.get("x-frame-options") == "DENY"
    assert "referrer-policy" in h
    assert "permissions-policy" in h
    assert "content-security-policy" in h


async def test_javascript_url_rejected(admin_client):
    r = await admin_client.post(
        "/api/resources",
        json={
            "title": "XSS Test",
            "url": "javascript:alert(1)",
            "visibility": "private",
        },
    )
    assert r.status_code == 422
    body = r.json()
    assert body["error"] == "validation_error"
    # Validator message mentions scheme
    fields = body.get("fields", [])
    assert any("scheme" in f.get("msg", "").lower() for f in fields)


async def test_https_url_accepted(admin_client):
    r = await admin_client.post(
        "/api/resources",
        json={
            "title": "Good Resource",
            "url": "https://res.cloudinary.com/demo/sample.pdf",
            "visibility": "private",
        },
    )
    assert r.status_code == 201


async def test_session_list_requires_paid_student_enrollment(
    client, student_client, admin_client, sample_course,
):
    created = await admin_client.post("/api/session-create", json={
        "courseId": sample_course["_id"],
        "orderIndex": 1,
        "title": "Protected lesson",
        "materialUrls": ["https://res.cloudinary.com/test/video/private.mp4"],
    })
    assert created.status_code == 201

    anonymous = await client.get(f"/api/session-list?courseId={sample_course['_id']}")
    assert anonymous.status_code == 401

    denied = await student_client.get(f"/api/session-list?courseId={sample_course['_id']}")
    assert denied.status_code == 403


async def test_student_submission_requires_paid_enrollment(student_client, admin_client, sample_course):
    created = await admin_client.post("/api/session-create", json={
        "courseId": sample_course["_id"],
        "orderIndex": 1,
        "title": "Protected submission lesson",
    })
    assert created.status_code == 201

    denied = await student_client.post("/api/upload-student-file", json={
        "sessionId": created.json()["_id"],
        "fileUrl": "https://res.cloudinary.com/test/image/upload/submission.pdf",
    })
    assert denied.status_code == 403


async def test_student_submission_url_must_be_cloudinary(student_client, admin_client, sample_course, db, student_user):
    created = await admin_client.post("/api/session-create", json={
        "courseId": sample_course["_id"],
        "orderIndex": 1,
        "title": "Validated submission lesson",
    })
    assert created.status_code == 201

    from bson import ObjectId
    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(sample_course["_id"]),
        "paymentStatus": "paid",
    })

    invalid = await student_client.post("/api/upload-student-file", json={
        "sessionId": created.json()["_id"],
        "fileUrl": "https://example.com/submission.pdf",
    })
    assert invalid.status_code == 422


async def test_unassigned_staff_cannot_sign_course_material_upload(staff_client, admin_client, sample_course):
    created = await admin_client.post("/api/session-create", json={
        "courseId": sample_course["_id"],
        "orderIndex": 1,
        "title": "Staff protected lesson",
    })
    assert created.status_code == 201

    denied = await staff_client.post("/api/upload-material", json={
        "courseId": sample_course["_id"],
        "sessionId": created.json()["_id"],
    })
    assert denied.status_code == 403


async def test_guardian_cannot_list_or_detail_assignments(admin_client, client, student_user, sample_course):
    created = await admin_client.post("/api/assignments", json={
        "courseId": sample_course["_id"], "title": "Tenant Assignment",
        "description": "Private course work", "maxScore": 100,
    })
    assert created.status_code == 201

    guardian = await admin_client.post("/api/admin/guardians", json={
        "idNumber": "GUA-TENANT-1", "fullName": "Tenant Guardian",
        "email": "tenant.guardian@example.com", "phone": "+254700000099",
        "relationship": "parent", "studentId": student_user["_id"],
    })
    assert guardian.status_code == 200

    async with __import__("httpx").AsyncClient(transport=__import__("httpx").ASGITransport(app=__import__("app.main", fromlist=["app"]).app), base_url="http://test") as gc:
        login = await gc.post("/api/auth-login", json={"email": "tenant.guardian@example.com", "password": guardian.json()["tempPassword"]})
        assert login.status_code == 200
        listed = await gc.get("/api/assignments")
        assert listed.status_code == 403

        assignment_id = created.json().get("_id") or created.json().get("id")
        detail = await gc.get(f"/api/assignments/{assignment_id}")
        assert detail.status_code == 403


async def test_guardian_cannot_list_live_sessions(admin_client, student_user):
    guardian = await admin_client.post("/api/admin/guardians", json={
        "idNumber": "GUA-LIVE-1", "fullName": "Live Guardian",
        "email": "live.guardian@example.com", "phone": "+254700000098",
        "relationship": "parent", "studentId": student_user["_id"],
    })
    assert guardian.status_code == 200

    async with __import__("httpx").AsyncClient(transport=__import__("httpx").ASGITransport(app=__import__("app.main", fromlist=["app"]).app), base_url="http://test") as gc:
        login = await gc.post("/api/auth-login", json={"email": "live.guardian@example.com", "password": guardian.json()["tempPassword"]})
        assert login.status_code == 200
        listed = await gc.get("/api/live/sessions")
    assert listed.status_code == 200
    assert listed.json() == []


async def test_thread_feed_without_course_filter_only_returns_general_threads(admin_client, student_client):
    general = await student_client.post("/api/discussions/threads", json={
        "title": "General thread", "body": "General content", "kind": "discussion",
    })
    assert general.status_code == 201

    listed = await student_client.get("/api/discussions/threads")
    assert listed.status_code == 200
    assert all(thread.get("courseId") is None for thread in listed.json())


async def test_unassigned_staff_cannot_create_course_resource(staff_client, admin_client, sample_course):
    denied = await staff_client.post("/api/resources", json={
        "title": "Unauthorized course resource",
        "description": "Not assigned",
        "url": "https://res.cloudinary.com/demo/sample.pdf",
        "visibility": "course",
        "courseId": sample_course["_id"],
    })
    assert denied.status_code == 403


async def test_write_rate_limit_fires(admin_client):
    """20/min write bucket should reject the 21st request from same IP."""
    payload = {
        "title": "Rate Limit Test",
        "videoUrl": "https://res.cloudinary.com/demo/video/upload/dog.mp4",
        "category": "General",
    }
    codes = []
    for _ in range(25):
        r = await admin_client.post("/api/reels", json=payload)
        codes.append(r.status_code)

    # First 20 should succeed, rest should 429
    assert all(c == 201 for c in codes[:20]), f"codes[:20]={codes[:20]}"
    assert any(c == 429 for c in codes[20:]), f"codes[20:]={codes[20:]}"
