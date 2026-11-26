import { API_BASE_URL } from "./api";
export const WS_BASE_URL = API_BASE_URL.replace(/^http/, "ws");
export type WsHandler = (msg: any) => void;
export interface MeetingSocket {
  send: (msg: any) => void;
  close: () => void;
  isOpen: () => boolean;
}
export function openMeetingSocket(
  meetingId: string,
  userId: number,
  token: string,
  onMessage: WsHandler
): MeetingSocket {
  const url = `${WS_BASE_URL}/ws/meeting/${encodeURIComponent(
    meetingId
  )}?user_id=${userId}&token=${encodeURIComponent(token)}`;
  const ws = new WebSocket(url);
  ws.onmessage = (ev) => {
    try { onMessage(JSON.parse(ev.data)); }
    catch { onMessage({ event: "raw", data: ev.data }); }
  };
  return {
    send: (msg) => { if (ws.readyState === WebSocket.OPEN) ws.send(JSON.stringify(msg)); },
    close: () => ws.close(),
    isOpen: () => ws.readyState === WebSocket.OPEN,
  };
}
