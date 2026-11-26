async def test_owner_can_create_update_and_delete_group(student_client):
    created = await student_client.post(
        "/api/groups",
        json={
            "title": "  Python Study Group  ",
            "description": "Weekly Python practice",
        },
    )
    assert created.status_code == 201, created.text

    group = created.json()
    group_id = group.get("id") or group.get("_id")
    invite_code = group.get("inviteCode")

    assert group_id
    assert invite_code
    assert group["title"] == "Python Study Group"
    assert "inviteHash" not in group

    updated = await student_client.patch(
        f"/api/groups/{group_id}",
        json={"title": "Python Practice Group"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["title"] == "Python Practice Group"

    deleted = await student_client.delete(f"/api/groups/{group_id}")
    assert deleted.status_code == 204


async def test_member_can_join_and_leave_group(student_client, staff_client):
    created = await student_client.post(
        "/api/groups",
        json={"title": "Study Circle"},
    )
    assert created.status_code == 201, created.text
    group = created.json()
    group_id = group.get("id") or group.get("_id")

    joined = await staff_client.post(
        "/api/groups/join",
        json={"invite_code": group["inviteCode"]},
    )
    assert joined.status_code == 200, joined.text
    response = await staff_client.get(f"/api/groups/{group_id}")
    assert response.status_code == 200

    left = await staff_client.post(f"/api/groups/{group_id}/leave")
    assert left.status_code == 200
    response = await staff_client.get(f"/api/groups/{group_id}")
    assert response.status_code == 404


async def test_group_member_cannot_manage_group(student_client, staff_client):
    created = await student_client.post(
        "/api/groups",
        json={"title": "Owner-managed group"},
    )
    assert created.status_code == 201, created.text
    group = created.json()
    group_id = group.get("id") or group.get("_id")

    joined = await staff_client.post(
        "/api/groups/join",
        json={"invite_code": group["inviteCode"]},
    )
    assert joined.status_code == 200, joined.text

    response = await staff_client.patch(
        f"/api/groups/{group_id}",
        json={"title": "Attempted unauthorized edit"},
    )
    assert response.status_code == 404

    response = await staff_client.delete(f"/api/groups/{group_id}")
    assert response.status_code == 404


async def test_invalid_group_invite_is_rejected(staff_client):
    response = await staff_client.post(
        "/api/groups/join",
        json={"invite_code": "invalid-invite-code-123"},
    )
    assert response.status_code == 404


async def test_group_owner_cannot_leave_own_group(student_client):
    created = await student_client.post(
        "/api/groups",
        json={"title": "Owner group"},
    )
    assert created.status_code == 201, created.text
    group_id = created.json().get("id") or created.json().get("_id")

    response = await student_client.post(f"/api/groups/{group_id}/leave")
    assert response.status_code == 400
