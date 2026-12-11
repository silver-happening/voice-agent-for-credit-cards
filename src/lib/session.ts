import { randomBytes } from "node:crypto";
import { cookies } from "next/headers";

const COOKIE = "hb_session";

export async function ensureSession(): Promise<string> {
  const jar = await cookies();
  const current = jar.get(COOKIE)?.value;
  if (current && /^[a-f0-9]{32}$/.test(current)) return current;
  const id = randomBytes(16).toString("hex");
  jar.set(COOKIE, id, {
    httpOnly: true,
    sameSite: "lax",
    secure: process.env.NODE_ENV === "production" && Boolean(process.env.CURSOR_APP_ID?.trim()),
    path: "/",
    maxAge: 60 * 60 * 24 * 180,
  });
  return id;
}
