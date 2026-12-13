export const PROTOTYPE_BANNER =
  "Concept prototype built for HDFC Bank — not a live HDFC service. Product details are from public sources as of 2026-12-11.";

export const RECORDING_NOTICE =
  "Dhwani is an AI assistant. This call is recorded for quality and training. You can ask to stop recording at any time.";

export const PAGE_TITLE = "Dhwani — credit card assistant (demo)";

export type CallFailure =
  | { kind: "mic_denied" }
  | { kind: "no_microphone" }
  | { kind: "rate_limited" }
  | { kind: "capacity" }
  | { kind: "unreachable" }
  | { kind: "voice_unconfigured" }
  | { kind: "media_path"; local: boolean; turn: boolean }
  | { kind: "service"; detail: string };

export class CallStartError extends Error {
  readonly failure: CallFailure;

  constructor(failure: CallFailure) {
    super(failureMessage(failure));
    this.name = "CallStartError";
    this.failure = failure;
  }
}

export function failureMessage(failure: CallFailure): string {
  switch (failure.kind) {
    case "mic_denied":
      return "The microphone is blocked, so Dhwani can't hear you. Allow microphone access in the browser, then start the call again.";
    case "no_microphone":
      return "Dhwani couldn't find a microphone. Connect one and try again.";
    case "rate_limited":
      return "You've started several calls recently. Please wait a bit and try again.";
    case "capacity":
      return "Dhwani is speaking with as many people as she can right now. Please try again shortly.";
    case "unreachable":
      return "Dhwani couldn't reach the call service. Check your connection and try again.";
    case "voice_unconfigured":
      return "This voice process stopped before it could hear you, because its speech key is unset. Your hello never becomes a caption. In the terminal that runs make dev, export SARVAM_API_KEY, then open http://localhost:3000 on that machine.";
    case "media_path":
      if (failure.local) {
        return "The call's data channel never opened, so your hello cannot show as a caption. This page is on the same machine as the voice process, and that path still did not connect.";
      }
      if (failure.turn) {
        return "This browser never opened a data channel to the voice process, so your hello cannot show as a caption. The path stayed on Connecting until it gave up.";
      }
      return "This browser never opened a data channel to the voice process, so your hello cannot show as a caption. No TURN relay is configured, and captions need that channel. A spoken call is export SARVAM_API_KEY in the same terminal as make dev, then http://localhost:3000 on that machine.";
    case "service":
      return failure.detail;
  }
}

export function readServiceError(event: unknown): {
  message: string;
  fatal: boolean;
} {
  const data = errorData(event);
  const message = stringField(data, "error") || stringField(data, "message");
  return { message, fatal: data?.fatal !== false };
}

export function isMicDenied(error: unknown): boolean {
  const name = errorName(error);
  return (
    name === "NotAllowedError" ||
    name === "PermissionDeniedError" ||
    name === "SecurityError"
  );
}

export function isNoMicrophone(error: unknown): boolean {
  return errorName(error) === "NotFoundError";
}

export function readStatus(error: unknown): number | undefined {
  if (!error || typeof error !== "object") return undefined;
  if ("status" in error && typeof error.status === "number")
    return error.status;
  if ("cause" in error) return readStatus(error.cause);
  return undefined;
}

export function failureFromUnknown(
  error: unknown,
  limit: CallFailure | null,
): CallFailure {
  if (error instanceof CallStartError) return error.failure;
  if (limit) return limit;
  if (isMicDenied(error)) return { kind: "mic_denied" };
  if (isNoMicrophone(error)) return { kind: "no_microphone" };
  if (readStatus(error) === 429) return { kind: "capacity" };
  return { kind: "unreachable" };
}

export function leadToast(): string {
  return "Interest from this call has been saved.";
}

export function callbackToast(scheduledFor: string): string {
  const date = new Date(scheduledFor);
  if (Number.isNaN(date.getTime())) return "A callback is scheduled.";
  const when = new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata",
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "numeric",
    minute: "2-digit",
    hourCycle: "h12",
  }).format(date);
  return `A callback is scheduled for ${when} IST.`;
}

function errorData(event: unknown): Record<string, unknown> | null {
  if (!event || typeof event !== "object") return null;
  const record = event as Record<string, unknown>;
  const nested = record.data;
  if (nested && typeof nested === "object")
    return nested as Record<string, unknown>;
  return record;
}

function stringField(
  data: Record<string, unknown> | null,
  key: string,
): string {
  const value = data?.[key];
  return typeof value === "string" ? value : "";
}

function errorName(error: unknown): string {
  if (!error || typeof error !== "object" || !("name" in error)) return "";
  return String(error.name);
}
