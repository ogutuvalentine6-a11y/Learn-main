from datetime import datetime, timezone
from bson import ObjectId


async def test_institution_hierarchy_and_membership(admin_client, student_client, student_user, db):
    network = await admin_client.post("/api/institutions", json={
        "name": "East Africa Network", "kind": "network", "countryCode": "ke",
    })
    assert network.status_code == 201

    institution = await admin_client.post("/api/institutions", json={
        "name": "Test University", "kind": "institution",
        "parentId": network.json()["id"], "countryCode": "KE",
    })
    assert institution.status_code == 201
    institution_id = institution.json()["id"]

    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"],
        "institutionId": institution_id,
        "role": "student",
    })
    assert membership.status_code == 201

    listed = await student_client.get("/api/institutions")
    assert listed.status_code == 200
    assert institution_id in [item["id"] for item in listed.json()]


async def test_membership_revoke_removes_institution_access(admin_client, student_client, student_user):
    institution = await admin_client.post("/api/institutions", json={
        "name": "Revokable University", "kind": "institution",
    })
    assert institution.status_code == 201

    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"],
        "institutionId": institution.json()["id"],
        "role": "student",
    })
    assert membership.status_code == 201

    revoked = await admin_client.delete(f"/api/institutions/memberships/{membership.json()['id']}")
    assert revoked.status_code == 200

    listed = await student_client.get("/api/institutions")
    assert institution.json()["id"] not in [item["id"] for item in listed.json()]


async def test_course_can_be_scoped_to_institution(admin_client, student_client, student_user):
    institution = await admin_client.post("/api/institutions", json={
        "name": "Scoped University", "kind": "institution",
    })
    assert institution.status_code == 201

    course = await admin_client.post("/api/course-create", json={
        "title": "Institutional Course",
        "description": "A course assigned to an institution",
        "price": 100,
        "institutionId": institution.json()["id"],
    })
    assert course.status_code == 201
    assert course.json()["institutionId"] == institution.json()["id"]


async def test_revoked_membership_removes_staff_course_assignment(admin_client, staff_client, staff_user, db):
    institution = await admin_client.post("/api/institutions", json={
        "name": "Membership Revocation University", "kind": "institution",
    })
    assert institution.status_code == 201

    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": staff_user["_id"],
        "institutionId": institution.json()["id"],
        "role": "staff",
    })
    assert membership.status_code == 201

    course = await admin_client.post("/api/course-create", json={
        "title": "Revocation Course",
        "description": "A course used to verify membership revocation",
        "price": 100,
        "institutionId": institution.json()["id"],
    })
    assert course.status_code == 201

    course_id = course.json().get("_id") or course.json().get("id")
    await db.staffassignments.insert_one({
        "staffId": ObjectId(staff_user["_id"]),
        "courseId": ObjectId(course_id),
        "assignedBy": ObjectId(staff_user["_id"]),
        "assignedAt": datetime.now(timezone.utc),
    })

    revoked = await admin_client.delete(f"/api/institutions/memberships/{membership.json()['id']}")
    assert revoked.status_code == 200
    remaining = await db.staffassignments.find_one({
        "staffId": ObjectId(staff_user["_id"]), "courseId": ObjectId(course_id),
    })
    assert remaining is None

    denied = await staff_client.post("/api/upload-material", json={
        "courseId": course_id,
        "sessionId": "000000000000000000000000",
    })
    assert denied.status_code == 404 or denied.status_code == 403


async def test_membership_revocation_does_not_revoke_sibling_institution_assignment(
    admin_client, staff_client, staff_user, db,
):
    first = await admin_client.post("/api/institutions", json={"name": "Institution A", "kind": "institution"})
    second = await admin_client.post("/api/institutions", json={"name": "Institution B", "kind": "institution"})
    assert first.status_code == 201 and second.status_code == 201

    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": staff_user["_id"],
        "institutionId": first.json()["id"],
        "role": "institution_admin",
    })
    assert membership.status_code == 201

    first_course = await admin_client.post("/api/course-create", json={
        "title": "Institution A Course", "description": "First institution course",
        "price": 100, "institutionId": first.json()["id"],
    })
    second_course = await admin_client.post("/api/course-create", json={
        "title": "Institution B Course", "description": "Second institution course",
        "price": 100, "institutionId": second.json()["id"],
    })
    assert first_course.status_code == 201 and second_course.status_code == 201

    first_id = first_course.json().get("_id") or first_course.json().get("id")
    second_id = second_course.json().get("_id") or second_course.json().get("id")
    await db.staffassignments.insert_many([
        {"staffId": ObjectId(staff_user["_id"]), "courseId": ObjectId(first_id), "assignedAt": datetime.now(timezone.utc)},
        {"staffId": ObjectId(staff_user["_id"]), "courseId": ObjectId(second_id), "assignedAt": datetime.now(timezone.utc)},
    ])

    revoked = await admin_client.delete(f"/api/institutions/memberships/{membership.json()['id']}")
    assert revoked.status_code == 200

    assert await db.staffassignments.find_one({"staffId": ObjectId(staff_user["_id"]), "courseId": ObjectId(first_id)}) is None
    assert await db.staffassignments.find_one({"staffId": ObjectId(staff_user["_id"]), "courseId": ObjectId(second_id)}) is not None


async def test_two_institutions_cannot_share_course_resource(admin_client, student_client, student_user, db):
    institution_a = await admin_client.post("/api/institutions", json={"name": "Tenant A", "kind": "institution"})
    institution_b = await admin_client.post("/api/institutions", json={"name": "Tenant B", "kind": "institution"})
    assert institution_a.status_code == 201 and institution_b.status_code == 201

    membership_a = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"], "institutionId": institution_a.json()["id"], "role": "student",
    })
    assert membership_a.status_code == 201

    course_a = await admin_client.post("/api/course-create", json={
        "title": "Tenant A Course", "description": "Institution A private course", "price": 100,
        "institutionId": institution_a.json()["id"],
    })
    course_b = await admin_client.post("/api/course-create", json={
        "title": "Tenant B Course", "description": "Institution B private course", "price": 100,
        "institutionId": institution_b.json()["id"],
    })
    assert course_a.status_code == 201 and course_b.status_code == 201

    course_a_id = course_a.json().get("_id") or course_a.json().get("id")
    course_b_id = course_b.json().get("_id") or course_b.json().get("id")
    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(course_a_id),
        "paymentStatus": "paid",
        "currentSessionOrder": 1,
    })

    quiz = await admin_client.post("/api/quizzes", json={
        "courseId": course_b_id,
        "title": "Tenant B Quiz",
        "description": "Sibling institution quiz",
        "questions": [{"id": "q1", "type": "mcq", "prompt": "Secret", "options": ["A", "B"], "correctAnswers": [0], "points": 1}],
        "published": True,
    })
    assert quiz.status_code == 201

    quiz_id = quiz.json().get("_id") or quiz.json().get("id")
    denied = await student_client.get(f"/api/quizzes/{quiz_id}")
    assert denied.status_code in (403, 404)

    resource = await admin_client.post("/api/resources", json={
        "title": "Tenant B Resource", "description": "Sibling institution resource",
        "url": "https://res.cloudinary.com/demo/resource.pdf", "visibility": "course",
        "courseId": course_b_id,
    })
    assert resource.status_code == 201

    resource_id = resource.json().get("_id") or resource.json().get("id")
    denied_download = await student_client.post(f"/api/resources/{resource_id}/download")
    assert denied_download.status_code in (403, 404)


async def test_course_rejects_unknown_institution(admin_client):
    course = await admin_client.post("/api/course-create", json={
        "title": "Unknown Tenant Course",
        "description": "A course assigned to a missing institution",
        "price": 100,
        "institutionId": "000000000000000000000000",
    })
    assert course.status_code == 404


async def test_uploads_require_active_course_institution_membership(
    admin_client, staff_client, staff_user, student_client, student_user, db,
):
    first = await admin_client.post(
        "/api/institutions",
        json={"name": "Upload Tenant A", "kind": "institution"},
    )
    second = await admin_client.post(
        "/api/institutions",
        json={"name": "Upload Tenant B", "kind": "institution"},
    )
    assert first.status_code == second.status_code == 201
    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": staff_user["_id"],
        "institutionId": first.json()["id"],
        "role": "staff",
    })
    assert membership.status_code == 201

    course = await admin_client.post("/api/course-create", json={
        "title": "Tenant B Upload Course",
        "description": "Owned by institution B",
        "price": 100,
        "institutionId": second.json()["id"],
    })
    assert course.status_code == 201
    course_id = course.json().get("_id") or course.json()["id"]
    session = await db.sessions.insert_one({"courseId": ObjectId(course_id)})
    await db.staffassignments.insert_one({
        "staffId": ObjectId(staff_user["_id"]),
        "courseId": ObjectId(course_id),
        "assignedAt": datetime.now(timezone.utc),
    })
    student_membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"],
        "institutionId": first.json()["id"],
        "role": "student",
    })
    assert student_membership.status_code == 201
    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(course_id),
        "paymentStatus": "paid",
    })

    response = await staff_client.post("/api/upload-material", json={
        "courseId": course_id,
        "sessionId": str(session.inserted_id),
    })
    assert response.status_code == 403
    signature = await student_client.get(
        "/api/upload-student-file",
        params={"sessionId": str(session.inserted_id)},
    )
    assert signature.status_code == 403
    record = await student_client.post("/api/upload-student-file", json={
        "sessionId": str(session.inserted_id),
        "fileUrl": "https://res.cloudinary.com/demo/file.pdf",
    })
    assert record.status_code == 403


async def test_resource_access_revoked_with_course_institution_membership(
    admin_client, student_client, student_user, db,
):
    institution = await admin_client.post("/api/institutions", json={
        "name": "Resource Revocation Tenant",
        "kind": "institution",
    })
    assert institution.status_code == 201
    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"],
        "institutionId": institution.json()["id"],
        "role": "student",
    })
    assert membership.status_code == 201
    course = await admin_client.post("/api/course-create", json={
        "title": "Resource Revocation Course",
        "description": "Membership revocation coverage",
        "price": 100,
        "institutionId": institution.json()["id"],
    })
    assert course.status_code == 201
    course_id = course.json().get("_id") or course.json()["id"]
    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(course_id),
        "paymentStatus": "paid",
    })
    resource = await admin_client.post("/api/resources", json={
        "title": "Tenant course resource",
        "description": "Restricted",
        "url": "https://res.cloudinary.com/demo/restricted.pdf",
        "visibility": "course",
        "courseId": course_id,
    })
    assert resource.status_code == 201
    resource_id = resource.json().get("_id") or resource.json()["id"]

    before = await student_client.post(f"/api/resources/{resource_id}/download")
    assert before.status_code == 200
    revoked = await admin_client.delete(
        f"/api/institutions/memberships/{membership.json()['id']}"
    )
    assert revoked.status_code == 200

    listing = await student_client.get(
        "/api/resources",
        params={"courseId": course_id},
    )
    assert listing.status_code == 200
    assert all(
        item.get("_id", item.get("id")) != resource_id
        for item in listing.json()
    )
    assert (await student_client.post(
        f"/api/resources/{resource_id}/download"
    )).status_code == 403


async def test_learning_reads_and_writes_stop_after_membership_revocation(
    admin_client, student_client, student_user, db,
):
    institution = await admin_client.post("/api/institutions", json={
        "name": "Learning Revocation Tenant",
        "kind": "institution",
    })
    membership = await admin_client.post("/api/institutions/memberships", json={
        "userId": student_user["_id"],
        "institutionId": institution.json()["id"],
        "role": "student",
    })
    course = await admin_client.post("/api/course-create", json={
        "title": "Learning Revocation Course",
        "description": "Membership revocation coverage",
        "price": 100,
        "institutionId": institution.json()["id"],
    })
    assert institution.status_code == membership.status_code == course.status_code == 201
    course_id = course.json().get("_id") or course.json()["id"]
    await db.enrollments.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(course_id),
        "paymentStatus": "paid",
    })
    session = await db.sessions.insert_one({
        "courseId": ObjectId(course_id),
        "orderIndex": 1,
        "title": "Scoped lesson",
        "quiz": {
            "question": "Q",
            "options": ["A", "B"],
            "correctIndex": 0,
            "passMark": 50,
            "timerSeconds": 60,
        },
    })
    await db.progresses.insert_one({
        "studentId": ObjectId(student_user["_id"]),
        "courseId": ObjectId(course_id),
        "sessionId": session.inserted_id,
        "status": "in_progress",
        "quizStartedAt": datetime.now(timezone.utc),
    })
    revoked = await admin_client.delete(
        f"/api/institutions/memberships/{membership.json()['id']}"
    )
    assert revoked.status_code == 200

    assert (await student_client.get(
        "/api/session-list",
        params={"courseId": course_id},
    )).status_code == 403
    assert (await student_client.post("/api/session-progress", json={
        "sessionId": str(session.inserted_id),
    })).status_code == 403
    assert (await student_client.post("/api/quiz-submit", json={
        "sessionId": str(session.inserted_id),
        "selectedIndex": 0,
    })).status_code == 403


async def test_cross_tenant_membership_cycle_is_denied(admin_client):
    one = await admin_client.post("/api/institutions", json={"name": "Cycle A", "kind": "institution"})
    two = await admin_client.post("/api/institutions", json={
        "name": "Cycle B", "kind": "campus", "parentId": one.json()["id"],
    })
    r = await admin_client.patch(f"/api/institutions/{one.json()['id']}", json={
        "parentId": two.json()["id"],
    })
    assert r.status_code == 400


async def test_moving_institution_refreshes_descendant_ancestor_ids(
    admin_client, db,
):
    parent_a = await admin_client.post("/api/institutions", json={
        "name": "Hierarchy Parent A", "kind": "network",
    })
    parent_b = await admin_client.post("/api/institutions", json={
        "name": "Hierarchy Parent B", "kind": "network",
    })
    assert parent_a.status_code == parent_b.status_code == 201

    child = await admin_client.post("/api/institutions", json={
        "name": "Hierarchy Child",
        "kind": "institution",
        "parentId": parent_a.json()["id"],
    })
    assert child.status_code == 201

    grandchild = await admin_client.post("/api/institutions", json={
        "name": "Hierarchy Grandchild",
        "kind": "department",
        "parentId": child.json()["id"],
    })
    assert grandchild.status_code == 201

    moved = await admin_client.patch(
        f"/api/institutions/{child.json()['id']}",
        json={"parentId": parent_b.json()["id"]},
    )
    assert moved.status_code == 200

    updated = await db.institutions.find_one({
        "_id": ObjectId(grandchild.json()["id"]),
    })

    assert updated["ancestorIds"] == [
        grandchild.json()["id"],
        child.json()["id"],
        parent_b.json()["id"],
    ]
