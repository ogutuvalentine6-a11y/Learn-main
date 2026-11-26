from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect
from app.realtime.websocket_manager import manager

router = APIRouter(tags=["meetings"])


@router.get("/api/meetings/{meeting_id}/members")
async def members(meeting_id: str) -> dict:
    room = f"meeting:{meeting_id}"
    return {"room": room, "user_ids": manager.room_members(room)}


@router.websocket("/ws/meeting/{meeting_id}")
async def meeting_ws(
    websocket: WebSocket,
    meeting_id: str,
    user_id: int = Query(...),
    token: str = Query(""),
):
    room = f"meeting:{meeting_id}"
    await manager.connect(user_id, websocket)
    await manager.join_room(room, user_id, websocket)
    await manager.broadcast_room(
        room,
        {"event": "presence", "members": manager.room_members(room)},
        exclude=user_id,
    )
    try:
        while True:
            msg = await websocket.receive_json()
            event = msg.get("event")
            target = msg.get("target")
            if event == "chat":
                await manager.broadcast_room(
                    room,
                    {"event": "chat", "sender": user_id, "body": msg.get("body", "")},
                    exclude=user_id,
                )
            elif event in ("offer", "answer", "ice"):
                payload = {
                    "event": "signal",
                    "type": event,
                    "sender": user_id,
                    "data": msg.get("data"),
                }
                if target:
                    await manager.broadcast_room(room, payload)
                else:
                    await manager.broadcast_room(room, payload, exclude=user_id)
            elif event == "presence":
                await websocket.send_json(
                    {"event": "presence", "members": manager.room_members(room)}
                )
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(user_id, websocket)
        manager.leave_room(room, user_id)
        await manager.broadcast_room(
            room,
            {"event": "presence", "members": manager.room_members(room)},
        )
