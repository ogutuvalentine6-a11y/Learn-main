import type { NextApiRequest, NextApiResponse } from "next";
import { clearAuthCookie, getAuthUser, getTokenFromReq } from "@/lib/auth";
import { connectDB } from "@/lib/mongodb";

export default async function handler(req: NextApiRequest, res: NextApiResponse) {
  if (req.method !== "POST") return res.status(405).json({ error: "Method not allowed" });
  const auth = getAuthUser(req);
  if (auth?.sid) {
    const conn = await connectDB();
    await conn.connection.collection("auth_sessions").updateOne(
      { sessionId: auth.sid },
      { $set: { revokedAt: new Date() } }
    );
  }
  clearAuthCookie(res);
  return res.status(200).json({ ok: true });
}
