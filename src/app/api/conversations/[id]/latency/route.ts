import { asResponse, assertWrite, json, logSafe, readBody } from "../../../../../lib/http";
import { ensureSession } from "../../../../../lib/session";
import { setTtsLatency } from "../../../../../lib/store";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function POST(request: Request, context: { params: Promise<{ id: string }> }) {
  const blocked = assertWrite(request);
  if (blocked) return blocked;
  const { id } = await context.params;
  if (!UUID.test(id)) return json({ error: "Call not found." }, 404);
  const body = await readBody(request);
  if (asResponse(body)) return body;
  const messageId = typeof body.message_id === "string" ? body.message_id : "";
  const ttsMs = typeof body.tts_ms === "number" ? Math.round(body.tts_ms) : -1;
  if (!UUID.test(messageId) || ttsMs < 0 || ttsMs > 120_000) return json({ error: "Latency was not recorded." }, 400);
  try {
    const sessionId = await ensureSession();
    const evaluation = await setTtsLatency(sessionId, id, messageId, ttsMs);
    if (!evaluation) return json({ error: "Call not found." }, 404);
    return json({ eval: evaluation });
  } catch (error) {
    logSafe("latency", error);
    return json({ error: "Could not record latency." }, 500);
  }
}
