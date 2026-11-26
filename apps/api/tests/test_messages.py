"""Direct conversations and message access tests."""


async def test_conversation_send_and_read(
    student_client,
    admin_client,
    student_user,
    admin_user,
):
    created = await student_client.post(
        "/api/conversations",
        json={"participant_id": admin_user["_id"]},
    )
    assert created.status_code == 201, created.text
    conversation_id = created.json()["id"]

    sent = await student_client.post(
        f"/api/conversations/{conversation_id}/messages",
        json={"content": "Hello there"},
    )
    assert sent.status_code == 201, sent.text
    message_id = sent.json()["id"]
    assert sent.json()["content"] == "Hello there"

    history = await admin_client.get(
        f"/api/conversations/{conversation_id}/messages"
    )
    assert history.status_code == 200, history.text
    assert len(history.json()) == 1
    assert history.json()[0]["id"] == message_id

    marked = await admin_client.post(
        f"/api/conversations/{conversation_id}/read"
    )
    assert marked.status_code == 200, marked.text
    assert marked.json()["markedRead"] == 1


async def test_nonparticipant_cannot_access_conversation(
    student_client,
    staff_client,
    admin_user,
):
    created = await student_client.post(
        "/api/conversations",
        json={"participant_id": admin_user["_id"]},
    )
    assert created.status_code == 201, created.text
    conversation_id = created.json()["id"]

    response = await staff_client.get(
        f"/api/conversations/{conversation_id}"
    )
    assert response.status_code == 404


async def test_cannot_start_conversation_with_self(
    student_client,
    student_user,
):
    response = await student_client.post(
        "/api/conversations",
        json={"participant_id": student_user["_id"]},
    )
    assert response.status_code == 400


async def test_message_content_cannot_be_blank(
    student_client,
    admin_user,
):
    created = await student_client.post(
        "/api/conversations",
        json={"participant_id": admin_user["_id"]},
    )
    assert created.status_code == 201, created.text
    conversation_id = created.json()["id"]

    response = await student_client.post(
        f"/api/conversations/{conversation_id}/messages",
        json={"content": "   "},
    )
    assert response.status_code == 422
