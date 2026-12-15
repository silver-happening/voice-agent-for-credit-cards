import Link from "next/link";

import {
  initialOf,
  msLabel,
  phoneLabel,
  qualityLabel,
  ruleLabel,
  speakerLabel,
  whenLabel,
} from "@/lib/analytics/labels";
import type {
  CallScore,
  Customer,
  FinishedCall,
  JourneyItem,
  SpokenLine,
} from "@/lib/analytics/types";
import { Pill, StatPill } from "@/components/ui/pill";

import { CallJourney, JourneySummary } from "./call-journey";
import { CallPills } from "./call-pills";
import { CustomerPanel } from "./customer-panel";

export function CallDetail({
  call,
  turns,
  journey,
  score,
  customer,
}: {
  call: FinishedCall;
  turns: SpokenLine[];
  journey: JourneyItem[];
  score: CallScore | null;
  customer: Customer | null;
}) {
  const figures = score?.figures ?? call.figures;
  const reply = score?.reply ?? call.reply;
  const violations = score?.rules.violations ?? [];
  const graded = qualityLabel(score?.quality ?? null) !== "Not graded";

  return (
    <article className="flex flex-col gap-5">
      <p className="text-sm">
        <Link className="underline underline-offset-4" href="/dashboard/calls">
          All calls
        </Link>
      </p>
      <header className="flex items-center gap-3">
        <span
          aria-hidden
          className="grid size-11 shrink-0 place-items-center rounded-full bg-[#2a2c33] text-base font-medium text-white"
        >
          {initialOf(call.display_name, call.phone_e164)}
        </span>
        <div className="min-w-0">
          <h2 className="truncate text-2xl font-semibold tracking-tight">
            {call.display_name ?? phoneLabel(call.phone_e164)}
          </h2>
          <p className="text-sm text-muted-foreground">
            {whenLabel(call.started_at)}
          </p>
        </div>
      </header>
      <CallPills call={call} />

      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_20rem]">
        <div className="flex min-w-0 flex-col gap-5">
          <section
            aria-label="How the call went"
            className="flex flex-col gap-3 rounded-2xl bg-white px-5 py-4"
          >
            <h3 className="text-sm font-medium">How the call went</h3>
            <div className="flex flex-wrap gap-1.5">
              <StatPill label="Typical reply" value={msLabel(reply.p50_ms)} />
              <StatPill label="Slowest" value={msLabel(reply.p95_ms)} />
              <StatPill label="Model" value={msLabel(reply.llm_ttft_p50_ms)} />
              <StatPill
                label="Speech to text"
                value={msLabel(reply.stt_p50_ms)}
              />
              <StatPill label="Voice" value={msLabel(reply.tts_ttfb_p50_ms)} />
              <Pill tone={graded ? "info" : "neutral"}>
                {graded
                  ? `${score?.overall != null ? `Overall ${score.overall.toFixed(1)} of 5. ` : ""}${qualityLabel(score?.quality ?? null)}`
                  : "Quality not scored"}
              </Pill>
            </div>
            {figures.mismatches.length > 0 || violations.length > 0 ? (
              <ul className="flex flex-col gap-1.5">
                {figures.mismatches.map((m) => (
                  <li
                    key={m.claim}
                    className="flex flex-wrap items-center gap-2 text-sm"
                  >
                    <Pill tone="bad">Wrong figure</Pill>
                    <span>{m.claim}</span>
                  </li>
                ))}
                {violations.map((v) => (
                  <li
                    key={`${v.rule_id}-${v.turn_index ?? "call"}`}
                    className="flex flex-wrap items-center gap-2 text-sm"
                  >
                    <Pill tone="bad">Rule</Pill>
                    <span>{ruleLabel(v.rule_id)}</span>
                  </li>
                ))}
              </ul>
            ) : null}
          </section>

          {journey.length > 0 ? (
            <>
              <JourneySummary journey={journey} />
              <CallJourney journey={journey} />
            </>
          ) : (
            <section className="flex flex-col gap-3">
              <h3 className="text-sm font-medium">What was said</h3>
              {turns.length === 0 ? (
                <p className="text-sm text-muted-foreground">
                  Nothing was stored.
                </p>
              ) : (
                <ol className="flex flex-col gap-2">
                  {turns.map((turn) => (
                    <li
                      key={turn.index}
                      className={`max-w-[85%] rounded-2xl px-4 py-2 text-sm ${
                        turn.role === "user"
                          ? "self-start bg-white"
                          : "self-end bg-[#2a2c33] text-white"
                      }`}
                    >
                      <span className="block text-xs opacity-60">
                        {speakerLabel(turn.role)}
                        {turn.interrupted ? " · cut off" : ""}
                      </span>
                      {turn.text}
                    </li>
                  ))}
                </ol>
              )}
            </section>
          )}
        </div>
        <div className="lg:sticky lg:top-4 lg:self-start">
          <CustomerPanel customer={customer} />
        </div>
      </div>
    </article>
  );
}
