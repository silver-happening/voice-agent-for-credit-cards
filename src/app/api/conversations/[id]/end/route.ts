import { assertWrite, json, logSafe } from "../../../../../lib/http";
import { ensureSession } from "../../../../../lib/session";
import { finishCall } from "../../../../../lib/turn";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const blocked = assertWrite(request);
  if (blocked) return blocked;
  const { id } = await context.params;
  if (!UUID.test(id)) return json({ error: "Call not found." }, 404);
  try {
    const sessionId = await ensureSession();
    const bundle = await finishCall(sessionId, id);
    if (!bundle) return json({ error: "Call not found." }, 404);
    return json(bundle);
  } catch (error) {
    logSafe("end call", error);
    return json({ error: "Could not end the call." }, 500);
  }
}
