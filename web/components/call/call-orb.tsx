import type { CallPhase } from "@/lib/voice/call-state";

const SAYS: Partial<Record<CallPhase, [string, string]>> = {
  connecting: ["Connecting…", "Setting up the line"],
  listening: ["Listening…", "Go ahead, Dhwani is listening"],
  thinking: ["Thinking…", "Finding the right answer"],
  speaking: ["Answering…", "Dhwani is speaking"],
};

export function orbWords(phase: CallPhase): [string, string] {
  return SAYS[phase] ?? ["", ""];
}

/** Breathes and ripples while listening, spins while thinking, pulses bars while speaking. */
export function CallOrb({ phase, level }: { phase: CallPhase; level: number }) {
  const grow =
    phase === "listening" ? 1 + Math.min(1, Math.max(0, level)) * 0.12 : 1;
  return (
    <div
      className="orb transition-transform duration-100"
      data-phase={phase}
      aria-hidden="true"
      style={{ transform: `scale(${grow})` }}
    >
      <div className="orb-ring" />
      <div className="orb-ring" />
      <div className="orb-core" />
      <div className="orb-arc" />
      <div className="orb-bars">
        <i />
        <i />
        <i />
        <i />
        <i />
      </div>
    </div>
  );
}
