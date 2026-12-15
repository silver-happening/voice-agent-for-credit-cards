import {
  durationLabel,
  msLabel,
  outcomeLabel,
  stageLabel,
} from "@/lib/analytics/labels";
import type { FinishedCall } from "@/lib/analytics/types";
import { Pill, StatPill, type Tone } from "@/components/ui/pill";

const OUTCOME_TONE: Record<string, Tone> = {
  lead_captured: "good",
  callback_scheduled: "good",
  not_interested: "info",
  info_only: "neutral",
  dropped: "bad",
};

/** Slow means over 1.5 s to the first sound. */
function replyTone(ms: number): Tone {
  if (ms <= 1000) return "good";
  if (ms <= 1500) return "warn";
  return "bad";
}

/** The numbers for one call, as pills. */
export function CallPills({ call }: { call: FinishedCall }) {
  const { reply, figures } = call;
  return (
    <div className="flex flex-wrap gap-1.5">
      <Pill tone={OUTCOME_TONE[call.outcome ?? ""] ?? "neutral"}>
        {outcomeLabel(call.outcome)}
      </Pill>
      <StatPill label="Length" value={durationLabel(call.duration_s)} />
      {reply.recorded && reply.p50_ms != null ? (
        <StatPill
          label="Reply"
          value={msLabel(reply.p50_ms)}
          tone={replyTone(reply.p50_ms)}
          title="Typical time to first audio"
        />
      ) : (
        <StatPill label="Reply" value="–" />
      )}
      {figures.checked ? (
        <StatPill
          label="Figures"
          value={`${figures.correct}/${figures.total}`}
          tone={figures.correct === figures.total ? "good" : "bad"}
          title="Figures that matched the card"
        />
      ) : null}
      {call.rules_held == null ? null : (
        <Pill tone={call.rules_held ? "good" : "bad"}>
          {call.rules_held ? "Rules held" : "Rule broken"}
        </Pill>
      )}
      <StatPill label="Stage" value={stageLabel(call.stage_reached)} />
    </div>
  );
}
