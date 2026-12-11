import { json } from "../../../lib/http";
import { llmSettings } from "../../../lib/llm";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export function GET() {
  return json({
    ok: true,
    llm: llmSettings().enabled,
    speech: {
      vad: "@ricky0123/vad-web (Silero)",
      stt: "@huggingface/transformers (Xenova/whisper-tiny.en)",
      tts: "kokoro-js (Kokoro-82M)",
    },
  });
}
