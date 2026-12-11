import { json, logSafe } from "../../../lib/http";
import { ensureSession } from "../../../lib/session";
import { analytics } from "../../../lib/store";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const sessionId = await ensureSession();
    return json(await analytics(sessionId));
  } catch (error) {
    logSafe("analytics", error);
    return json({ error: "Could not load call metrics." }, 500);
  }
}
