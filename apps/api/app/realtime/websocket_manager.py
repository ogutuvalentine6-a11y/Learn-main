from collections import defaultdict
from fastapi import WebSocket


class WebSocketManager:
    def __init__(self) -> None:
        self._connections: dict[int, list[WebSocket]] = defaultdict(list)
        self._rooms: dict[str, dict[int, WebSocket]] = defaultdict(dict)

    async def connect(self, user_id: int, ws: WebSocket) -> None:
        await ws.accept()
        self._connections[user_id].append(ws)

    def disconnect(self, user_id: int, ws: WebSocket) -> None:
        if ws in self._connections[user_id]:
            self._connections[user_id].remove(ws)

    async def join_room(self, room: str, user_id: int, ws: WebSocket) -> None:
        self._rooms[room][user_id] = ws

    def leave_room(self, room: str, user_id: int) -> None:
        self._rooms[room].pop(user_id, None)

    async def broadcast_room(self, room: str, payload: dict, exclude: int | None = None) -> None:
        for uid, ws in list(self._rooms.get(room, {}).items()):
            if uid == exclude:
                continue
            try:
                await ws.send_json(payload)
            except Exception:
                self._rooms[room].pop(uid, None)

    def room_members(self, room: str) -> list[int]:
        return list(self._rooms.get(room, {}).keys())


manager = WebSocketManager()
