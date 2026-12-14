import Link from "next/link";

import {
  figuresLabel,
  outcomeLabel,
  phoneLabel,
  qualityLabel,
  replyLabel,
  ruleLabel,
  rulesLabel,
  speakerLabel,
  whenLabel,
} from "@/lib/analytics/labels";
import type {
  CallScore,
  FinishedCall,
  JourneyItem,
  SpokenLine,
} from "@/lib/analytics/types";

import { CallJourney, JourneySummary } from "./call-journey";

export function CallDetail({
  call,
  turns,
  journey,
  score,
}: {
  call: FinishedCall;
  turns: SpokenLine[];
  journey: JourneyItem[];
  score: CallScore | null;
}) {
  const figures = score?.figures ?? call.figures;
  const held = score?.rules.held ?? call.rules_held;

  return (
    <article className="flex flex-col gap-6">
      <p className="text-sm">
        <Link className="underline underline-offset-4" href="/dashboard/calls">
          All calls
        </Link>
      </p>
      <header className="flex flex-col gap-1">
        <h2 className="text-2xl font-semibold tracking-tight">
          {call.display_name ? `${call.display_name} · ` : ""}
          {phoneLabel(call.phone_e164)}
        </h2>
        <p className="text-sm text-muted-foreground">
          {whenLabel(call.started_at)} · {outcomeLabel(call.outcome)}
        </p>
      </header>
      <section className="flex flex-col gap-2">
        <h3 className="font-medium">How the call went</h3>
        <p>{replyLabel(score?.reply ?? call.reply)}</p>
        <p>{figuresLabel(figures)}</p>
        {figures.mismatches.map((mismatch) => (
          <p key={mismatch.claim} className="text-sm text-muted-foreground">
            {mismatch.claim} {mismatch.expected}
          </p>
        ))}
        <p>{rulesLabel(held)}</p>
        {score?.rules.violations.map((violation) => (
          <p
            key={`${violation.rule_id}-${violation.turn_index ?? "call"}`}
            className="text-sm text-muted-foreground"
          >
            {ruleLabel(violation.rule_id)}
            {violation.detail ? ` ${violation.detail}` : ""}
          </p>
        ))}
        <p>Quality: {qualityLabel(score?.quality ?? null)}</p>
      </section>
      {journey.length > 0 ? (
        <>
          <JourneySummary journey={journey} />
          <CallJourney journey={journey} />
        </>
      ) : (
        <section className="flex flex-col gap-3">
          <h3 className="font-medium">What was said</h3>
          {turns.length === 0 ? (
            <p className="text-sm text-muted-foreground">Nothing was stored.</p>
          ) : (
            <ol className="flex flex-col gap-3">
              {turns.map((turn) => (
                <li key={turn.index}>
                  <p className="text-sm font-medium">
                    {speakerLabel(turn.role)}
                  </p>
                  <p>
                    {turn.text}
                    {turn.interrupted ? " (cut off)" : ""}
                  </p>
                </li>
              ))}
            </ol>
          )}
        </section>
      )}
    </article>
  );
}
