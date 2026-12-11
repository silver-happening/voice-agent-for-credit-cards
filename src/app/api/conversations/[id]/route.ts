import { json, logSafe } from "../../../../lib/http";
import { ensureSession } from "../../../../lib/session";
import { getBundle } from "../../../../lib/store";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export async function GET(_request: Request, context: { params: Promise<{ id: string }> }) {
  const { id } = await context.params;
  if (!UUID.test(id)) return json({ error: "Call not found." }, 404);
  try {
    const sessionId = await ensureSession();
    const bundle = await getBundle(sessionId, id);
    if (!bundle) return json({ error: "Call not found." }, 404);
    return json(bundle);
  } catch (error) {
    logSafe("read conversation", error);
    return json({ error: "Could not load the call." }, 500);
  }
}
