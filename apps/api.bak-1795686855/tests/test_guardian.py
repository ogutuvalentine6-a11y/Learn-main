"""Guardian portal — admin creates + links, guardian sees read-only data."""


async def test_admin_creates_guardian(admin_client, student_user):
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent One",
        "email": "parent1@example.com",
        "phone": "+254700000001",
        "idNumber": "G-001",
        "studentId": student_user["_id"],
        "relationship": "parent",
    })
    assert r.status_code == 200
    body = r.json()
    assert body["email"] == "parent1@example.com"
    assert len(body["tempPassword"]) >= 10
    assert "guardianId" in body


async def test_guardian_login_works(admin_client, client, student_user):
    await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent One", "email": "p1@example.com",
        "phone": "+254700000001", "idNumber": "G-101",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    # Get the temp password by reading the response again (need to re-create or check DB)
    # Simpler: create a fresh guardian and capture the password
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Two", "email": "p2@example.com",
        "phone": "+254700000002", "idNumber": "G-102",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    temp_pw = r.json()["tempPassword"]

    login = await client.post("/api/auth-login", json={
        "email": "p2@example.com", "password": temp_pw,
    })
    assert login.status_code == 200
    assert login.json()["role"] == "guardian"


async def test_student_cannot_create_guardian(student_client, student_user):
    r = await student_client.post("/api/admin/guardians", json={
        "fullName": "X", "email": "x@example.com",
        "phone": "+254700000009", "idNumber": "G-X",
        "studentId": student_user["_id"],
    })
    assert r.status_code == 403


async def test_guardian_students_list(admin_client, student_user):
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Three", "email": "p3@example.com",
        "phone": "+254700000003", "idNumber": "G-103",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    temp_pw = r.json()["tempPassword"]

    from httpx import ASGITransport, AsyncClient
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as gc:
        await gc.post("/api/auth-login", json={
            "email": "p3@example.com", "password": temp_pw,
        })
        s = await gc.get("/api/guardian/students")
        assert s.status_code == 200
        body = s.json()
        assert len(body) == 1
        assert body[0]["fullName"] == "Test Student"


async def test_guardian_student_detail(admin_client, student_user):
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Four", "email": "p4@example.com",
        "phone": "+254700000004", "idNumber": "G-104",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    temp_pw = r.json()["tempPassword"]

    from httpx import ASGITransport, AsyncClient
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as gc:
        await gc.post("/api/auth-login", json={
            "email": "p4@example.com", "password": temp_pw,
        })
        d = await gc.get(f"/api/guardian/students/{student_user['_id']}")
        assert d.status_code == 200
        body = d.json()
        assert body["student"]["fullName"] == "Test Student"
        assert "enrollments" in body
        assert "payments" in body
        assert "scores" in body


async def test_guardian_cannot_view_unlinked_student(
    admin_client, staff_user, student_user,
):
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Five", "email": "p5@example.com",
        "phone": "+254700000005", "idNumber": "G-105",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    temp_pw = r.json()["tempPassword"]

    from httpx import ASGITransport, AsyncClient
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as gc:
        await gc.post("/api/auth-login", json={
            "email": "p5@example.com", "password": temp_pw,
        })
        # Try accessing staff user as if they were a student
        d = await gc.get(f"/api/guardian/students/{staff_user['_id']}")
        assert d.status_code == 403


async def test_guardian_cannot_admin(admin_client, student_user):
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Six", "email": "p6@example.com",
        "phone": "+254700000006", "idNumber": "G-106",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    temp_pw = r.json()["tempPassword"]

    from httpx import ASGITransport, AsyncClient
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as gc:
        await gc.post("/api/auth-login", json={
            "email": "p6@example.com", "password": temp_pw,
        })
        r1 = await gc.get("/api/admin-users")
        assert r1.status_code == 403
        r2 = await gc.get("/api/analytics/overview")
        assert r2.status_code == 403


async def test_admin_lists_guardian_links(admin_client, student_user):
    await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Seven", "email": "p7@example.com",
        "phone": "+254700000007", "idNumber": "G-107",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    r = await admin_client.get("/api/admin/guardian-links")
    assert r.status_code == 200
    assert len(r.json()) == 1


async def test_admin_unlinks(admin_client, student_user):
    await admin_client.post("/api/admin/guardians", json={
        "fullName": "Parent Eight", "email": "p8@example.com",
        "phone": "+254700000008", "idNumber": "G-108",
        "studentId": student_user["_id"], "relationship": "parent",
    })
    links = await admin_client.get("/api/admin/guardian-links")
    link_id = links.json()[0]["id"]

    d = await admin_client.delete(f"/api/admin/guardian-links/{link_id}")
    assert d.status_code == 200

    links2 = await admin_client.get("/api/admin/guardian-links")
    assert links2.json() == []


async def test_duplicate_guardian_email_rejected(admin_client, student_user):
    payload = {
        "fullName": "Dup", "email": "dup@example.com",
        "phone": "+254700000010", "idNumber": "G-110",
        "studentId": student_user["_id"], "relationship": "parent",
    }
    await admin_client.post("/api/admin/guardians", json=payload)
    r = await admin_client.post("/api/admin/guardians", json={
        **payload, "idNumber": "G-111",
    })
    assert r.status_code == 409


async def test_guardian_records_are_limited_to_linked_institution(
    admin_client, student_user, db,
):
    from datetime import datetime, timezone
    from bson import ObjectId

    tenant_a = await admin_client.post("/api/institutions", json={
        "name": "Guardian Tenant A",
        "kind": "institution",
    })
    tenant_b = await admin_client.post("/api/institutions", json={
        "name": "Guardian Tenant B",
        "kind": "institution",
    })
    assert tenant_a.status_code == tenant_b.status_code == 201

    memberships = []
    for institution in (tenant_a.json(), tenant_b.json()):
        membership = await admin_client.post("/api/institutions/memberships", json={
            "userId": student_user["_id"],
            "institutionId": institution["id"],
            "role": "student",
        })
        assert membership.status_code == 201
        memberships.append(membership.json())

    courses = []
    for institution, title in (
        (tenant_a.json(), "Tenant A Course"),
        (tenant_b.json(), "Tenant B Course"),
    ):
        response = await admin_client.post("/api/course-create", json={
            "title": title,
            "description": title,
            "price": 100,
            "institutionId": institution["id"],
        })
        assert response.status_code == 201
        courses.append(response.json())

    now = datetime.now(timezone.utc)
    course_ids = [
        ObjectId(course.get("_id") or course["id"])
        for course in courses
    ]
    student_oid = ObjectId(student_user["_id"])
    for index, course_id in enumerate(course_ids):
        await db.enrollments.insert_one({
            "studentId": student_oid,
            "courseId": course_id,
            "paymentStatus": "paid",
            "createdAt": now,
            "updatedAt": now,
        })
        await db.payments.insert_one({
            "studentId": student_oid,
            "courseId": course_id,
            "amount": 100,
            "reference": f"GUARDIAN-TENANT-{index}",
            "status": "success",
            "createdAt": now,
            "updatedAt": now,
        })
        session_result = await db.sessions.insert_one({
            "courseId": course_id,
            "title": f"Tenant {index} Session",
        })
        await db.progresses.insert_one({
            "studentId": student_oid,
            "courseId": course_id,
            "sessionId": session_result.inserted_id,
            "score": 90 - index,
            "status": "passed",
            "submittedAt": now,
        })

    created = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Scoped Guardian",
        "email": "scoped-guardian@example.com",
        "phone": "+254700000040",
        "idNumber": "G-SCOPED-40",
        "studentId": student_user["_id"],
        "institutionId": tenant_a.json()["id"],
        "relationship": "parent",
    })
    assert created.status_code == 200

    guardian_client = await _login_guardian(
        created.json()["email"],
        created.json()["tempPassword"],
    )
    try:
        detail = await guardian_client.get(
            f"/api/guardian/students/{student_user['_id']}"
        )
        assert detail.status_code == 200
        body = detail.json()
        assert [row["courseTitle"] for row in body["enrollments"]] == [
            "Tenant A Course",
        ]
        assert [row["reference"] for row in body["payments"]] == [
            "GUARDIAN-TENANT-0",
        ]
        assert [row["sessionTitle"] for row in body["scores"]] == [
            "Tenant 0 Session",
        ]

        guardian_membership = await db.institution_memberships.find_one({
            "userId": ObjectId(created.json()["guardianId"]),
            "institutionId": ObjectId(tenant_a.json()["id"]),
            "status": "active",
        })
        assert guardian_membership is not None
        revoked = await admin_client.delete(
            f"/api/institutions/memberships/{guardian_membership['_id']}"
        )
        assert revoked.status_code == 200
        denied = await guardian_client.get(
            f"/api/guardian/students/{student_user['_id']}"
        )
        assert denied.status_code == 403
    finally:
        await guardian_client.aclose()


async def _login_guardian(email: str, password: str):
    from httpx import ASGITransport, AsyncClient
    from app.main import app

    client = AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    )
    response = await client.post(
        "/api/auth-login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return client


class _FailingInsertUsers:
    def __init__(self, real):
        self._real = real

    def __getattr__(self, name):
        return getattr(self._real, name)

    async def insert_one(self, *args, **kwargs):
        raise RuntimeError("SECRET-INTERNAL-MARKER-123")


class _DBProxy:
    def __init__(self, real):
        self._real = real

    @property
    def users(self):
        return _FailingInsertUsers(self._real.users)

    def __getattr__(self, name):
        return getattr(self._real, name)


async def test_guardian_create_failure_does_not_leak_exception(
    admin_client, student_user, monkeypatch
):
    from app.db.mongodb import get_database as real_get_database

    monkeypatch.setattr(
        "app.routers.guardian.get_database",
        lambda: _DBProxy(real_get_database()),
    )
    r = await admin_client.post("/api/admin/guardians", json={
        "fullName": "Leak Check",
        "email": "leakcheck@example.com",
        "phone": "+254700000901",
        "idNumber": "G-901",
        "studentId": student_user["_id"],
        "relationship": "parent",
    })
    assert r.status_code == 409
    assert "SECRET-INTERNAL-MARKER-123" not in r.text
