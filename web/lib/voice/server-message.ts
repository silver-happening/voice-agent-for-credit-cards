import type { UiServerMessage } from "@/lib/contracts/ui-server-message";

const SERVER_TYPES = new Set([
  "card_focus",
  "stage",
  "lead_captured",
  "callback_scheduled",
  "call_ending",
]);

export function readServerMessage(raw: unknown): UiServerMessage | null {
  const value = unwrap(raw);
  if (!value || typeof value !== "object" || !("type" in value)) return null;
  const type = (value as { type: unknown }).type;
  if (typeof type !== "string" || !SERVER_TYPES.has(type)) return null;
  return value as UiServerMessage;
}

export function recordingDeclined(data: {
  function_name?: string;
  arguments?: Record<string, unknown>;
}): boolean {
  return (
    data.function_name === "set_consent" && data.arguments?.recording === false
  );
}

function unwrap(raw: unknown): unknown {
  if (!raw || typeof raw !== "object") return raw;
  if ("type" in raw) return raw;
  if ("data" in raw) return unwrap((raw as { data: unknown }).data);
  return raw;
}
