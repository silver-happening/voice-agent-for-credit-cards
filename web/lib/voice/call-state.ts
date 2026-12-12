export const CALL_PHASES = [
  "idle",
  "connecting",
  "listening",
  "thinking",
  "speaking",
  "ended",
  "error",
] as const;

export type CallPhase = (typeof CALL_PHASES)[number];

export type CallSignal =
  | { type: "start" }
  | { type: "ready" }
  | { type: "user-started-speaking" }
  | { type: "user-stopped-speaking" }
  | { type: "bot-llm-started" }
  | { type: "bot-started-speaking" }
  | { type: "bot-stopped-speaking" }
  | { type: "bot-interrupted" }
  | { type: "ended" }
  | { type: "error"; detail?: string }
  | { type: "reset" };

export const PHASE_LABEL: Record<CallPhase, string> = {
  idle: "Ready",
  connecting: "Connecting",
  listening: "Listening",
  thinking: "Thinking",
  speaking: "Speaking",
  ended: "Call ended",
  error: "Something went wrong",
};

export function isLivePhase(phase: CallPhase): boolean {
  return (
    phase === "connecting" ||
    phase === "listening" ||
    phase === "thinking" ||
    phase === "speaking"
  );
}

export function reduceCallPhase(
  phase: CallPhase,
  signal: CallSignal,
): CallPhase {
  if (signal.type === "reset") return "idle";
  if (signal.type === "error") return "error";
  if (signal.type === "ended") {
    if (phase === "idle" || phase === "error") return phase;
    return "ended";
  }
  if (signal.type === "start") {
    if (isLivePhase(phase)) return phase;
    return "connecting";
  }

  if (phase === "idle" || phase === "ended" || phase === "error") return phase;

  if (signal.type === "ready") {
    return phase === "connecting" ? "listening" : phase;
  }

  if (phase === "connecting") {
    if (signal.type === "user-started-speaking") return "listening";
    if (
      signal.type === "user-stopped-speaking" ||
      signal.type === "bot-llm-started"
    ) {
      return "thinking";
    }
    if (signal.type === "bot-started-speaking") return "speaking";
    if (
      signal.type === "bot-stopped-speaking" ||
      signal.type === "bot-interrupted"
    ) {
      return "listening";
    }
    return phase;
  }

  switch (signal.type) {
    case "user-started-speaking":
    case "bot-interrupted":
    case "bot-stopped-speaking":
      return "listening";
    case "user-stopped-speaking":
    case "bot-llm-started":
      return "thinking";
    case "bot-started-speaking":
      return "speaking";
    default:
      return phase;
  }
}
