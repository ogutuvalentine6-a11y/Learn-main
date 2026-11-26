async def test_note_and_task_owner_isolation(student_client, staff_client, db):
    note = await student_client.post("/api/work/notes", json={
        "title": "Private revision plan", "content": "Review Chapter 3", "visibility": "personal",
    })
    assert note.status_code == 201
    note_id = note.json()["id"]

    own = await student_client.get("/api/work/notes")
    assert any(n["id"] == note_id for n in own.json())

    denied = await staff_client.get(f"/api/work/notes/{note_id}")
    assert denied.status_code == 404

    task = await student_client.post("/api/work/tasks", json={
        "title": "Submit assignment", "priority": "high",
    })
    assert task.status_code == 201
    task_id = task.json()["id"]

    updated = await student_client.patch(f"/api/work/tasks/{task_id}", json={
        "status": "completed",
    })
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"


async def test_task_cannot_be_read_by_other_user(student_client, staff_client):
    task = await student_client.post("/api/work/tasks", json={"title": "Private task"})
    task_id = task.json()["id"]

    denied = await staff_client.patch(f"/api/work/tasks/{task_id}", json={
        "status": "cancelled",
    })
    assert denied.status_code == 404
