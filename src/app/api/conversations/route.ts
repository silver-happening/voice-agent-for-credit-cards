import { llmSettings } from "../../../lib/llm";
import { assertWrite, json, logSafe } from "../../../lib/http";
import { ensureSession } from "../../../lib/session";
import { createConversation, getOpenBundle } from "../../../lib/store";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const sessionId = await ensureSession();
    return json({ conversation: await getOpenBundle(sessionId), llm: llmSettings().enabled });
  } catch (error) {
    logSafe("list conversations", error);
    return json({ error: "Could not load the call." }, 500);
  }
}

export async function POST(request: Request) {
  const blocked = assertWrite(request);
  if (blocked) return blocked;
  try {
    const sessionId = await ensureSession();
    const created = await createConversation(sessionId);
    return json({ ...created, llm: llmSettings().enabled }, 201);
  } catch (error) {
    logSafe("create conversation", error);
    return json({ error: "Could not start the call." }, 500);
  }
}
