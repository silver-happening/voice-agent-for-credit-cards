import { asResponse, assertWrite, json, logSafe, readBody } from "../../../../../lib/http";
import { ensureSession } from "../../../../../lib/session";
import { runTurn } from "../../../../../lib/turn";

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
  const text = typeof body.text === "string" ? body.text.trim() : "";
  if (!text) return json({ error: "Say or type something first." }, 400);
  if (text.length > 1500) return json({ error: "That message is too long." }, 400);
  const source = body.source === "mic" || body.source === "sample" ? body.source : "typed";
  const sttMs = typeof body.stt_ms === "number" && body.stt_ms >= 0 && body.stt_ms <= 120_000 ? Math.round(body.stt_ms) : null;
  try {
    const sessionId = await ensureSession();
    const result = await runTurn({ sessionId, conversationId: id, text, sttMs, source });
    if ("error" in result) return json({ error: result.error }, result.status);
    return json(result);
  } catch (error) {
    logSafe("turn", error);
    return json({ error: "Could not answer that." }, 500);
  }
}
