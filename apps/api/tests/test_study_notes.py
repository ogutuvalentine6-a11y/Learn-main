async def test_student_can_create_list_update_and_delete_note(student_client):
    created = await student_client.post(
        "/api/study-notes",
        json={
            "title": "  Python revision  ",
            "content": "Variables, loops and functions",
            "tags": ["python", " revision ", "python", ""],
        },
    )
    assert created.status_code == 201, created.text

    note = created.json()
    note_id = note.get("id") or note.get("_id")
    assert note_id
    assert note["title"] == "Python revision"
    assert note["tags"] == ["python", "revision"]

    listed = await student_client.get("/api/study-notes")
    assert listed.status_code == 200, listed.text
    assert any((item.get("id") or item.get("_id")) == note_id
               for item in listed.json())

    updated = await student_client.patch(
        f"/api/study-notes/{note_id}",
        json={"title": "Updated Python revision"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["title"] == "Updated Python revision"

    deleted = await student_client.delete(f"/api/study-notes/{note_id}")
    assert deleted.status_code == 204


async def test_study_note_is_private_to_owner(student_client, staff_client):
    created = await student_client.post(
        "/api/study-notes",
        json={"title": "Private note", "content": "My own notes"},
    )
    assert created.status_code == 201, created.text
    note = created.json()
    note_id = note.get("id") or note.get("_id")

    response = await staff_client.get(f"/api/study-notes/{note_id}")
    assert response.status_code == 404

    response = await staff_client.patch(
        f"/api/study-notes/{note_id}",
        json={"title": "Unauthorized edit"},
    )
    assert response.status_code == 404

    response = await staff_client.delete(f"/api/study-notes/{note_id}")
    assert response.status_code == 404


async def test_study_note_rejects_blank_title(student_client):
    response = await student_client.post(
        "/api/study-notes",
        json={"title": "   ", "content": "Invalid note"},
    )
    assert response.status_code == 422
