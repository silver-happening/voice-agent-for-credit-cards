import { msLabel, rupeeLabel, shareLabel } from "@/lib/analytics/labels";
import type { Summary } from "@/lib/analytics/types";

/** The four sections of the analytics page. Each reads from one summary. */
export function AnalyticsSections({ summary }: { summary: Summary }) {
  return (
    <div className="flex flex-col gap-8">
      <LatencySection latency={summary.latency} />
      <QualitySection quality={summary.quality} />
      <OutcomeSection outcomes={summary.outcomes} />
      <CostSection cost={summary.cost} />
    </div>
  );
}

function Section({
  title,
  note,
  children,
}: {
  title: string;
  note?: string;
  children: React.ReactNode;
}) {
  return (
    <section
      className="flex flex-col gap-3"
      aria-label={title}
      data-testid={`section-${title.toLowerCase().replace(/\s+/g, "-")}`}
    >
      <div>
        <h2 className="font-display text-2xl">{title}</h2>
        {note ? <p className="text-sm text-muted-foreground">{note}</p> : null}
      </div>
      {children}
    </section>
  );
}

function Tile({
  label,
  value,
  hint,
}: {
  label: string;
  value: string;
  hint?: string;
}) {
  return (
    <div className="rounded-2xl bg-white px-4 py-3">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="font-display text-[34px] leading-tight tabular-nums">
        {value}
      </dd>
      {hint ? <p className="text-xs text-muted-foreground">{hint}</p> : null}
    </div>
  );
}

function LatencySection({ latency }: { latency: Summary["latency"] }) {
  return (
    <Section
      title="Latency"
      note="Time from the caller finishing a sentence to the first sound of Dhwani's reply."
    >
      <dl className="grid grid-cols-2 gap-3">
        <Tile
          label="Time to first audio, p90"
          value={msLabel(latency.p90_ms)}
          hint="9 in 10 replies were faster"
        />
        <Tile
          label="Time to first audio, p50"
          value={msLabel(latency.p50_ms)}
          hint={`${latency.replies} replies timed`}
        />
      </dl>
      <details className="rounded-2xl bg-white px-5 py-4">
        <summary className="cursor-pointer text-sm font-medium">
          Where the time goes (p90 per stage)
        </summary>
        <ul className="mt-3 flex flex-col gap-1 text-sm">
          {latency.stages.map((stage) => (
            <li
              key={stage.key}
              className="flex items-center justify-between gap-4"
            >
              <span>{stage.label}</span>
              <span className="tabular-nums text-muted-foreground">
                {msLabel(stage.p90_ms)}
              </span>
            </li>
          ))}
        </ul>
        <p className="mt-3 text-xs text-muted-foreground">
          Stages overlap, so they do not add up to the total.
        </p>
      </details>
    </Section>
  );
}

function QualitySection({ quality }: { quality: Summary["quality"] }) {
  if (!quality || quality.judged === 0) {
    return (
      <Section title="Call quality">
        <div className="rounded-2xl border border-dashed border-[#c9c9d1] bg-white/60 px-5 py-4 text-sm text-muted-foreground">
          Not scored yet. The judge grades each call after it ends, so a
          finished call with a real conversation will show up here.
        </div>
      </Section>
    );
  }
  const { judged, acceptable, grades } = quality;
  return (
    <Section
      title="Call quality"
      note="Average judge grade out of 5. A grade that did not apply to a call is left out of its average."
    >
      <dl className="grid grid-cols-2 gap-3">
        <Tile
          label="Average score"
          value={
            quality.overall == null
              ? "Not scored"
              : `${quality.overall.toFixed(1)} of 5`
          }
          hint={`Across ${judged} graded ${judged === 1 ? "call" : "calls"}`}
        />
        <Tile
          label="Acceptable calls"
          value={`${Math.round((acceptable.yes / judged) * 100)}%`}
          hint={`${acceptable.yes} of ${judged} graded ${judged === 1 ? "call" : "calls"}`}
        />
      </dl>
      <ul className="flex flex-col divide-y divide-[#ececf1] rounded-2xl bg-white px-5 text-sm">
        {grades.map((row) => (
          <li
            key={row.key}
            className="grid grid-cols-[minmax(0,9rem)_minmax(0,1fr)_2.5rem] items-center gap-4 py-3"
          >
            <span
              className={row.average == null ? "text-muted-foreground" : ""}
            >
              {row.label}
            </span>
            <span
              aria-hidden
              className="h-2 overflow-hidden rounded-full bg-[#ececf1]"
            >
              <span
                className="block h-full rounded-full bg-[#2a2c33]"
                style={{ width: `${((row.average ?? 0) / 5) * 100}%` }}
              />
            </span>
            <span className="text-right font-medium tabular-nums">
              {row.average == null ? (
                <span className="text-muted-foreground">–</span>
              ) : (
                <>
                  {gradeText(row.average)}
                  <span className="sr-only"> out of 5</span>
                </>
              )}
            </span>
          </li>
        ))}
      </ul>
    </Section>
  );
}

/** 5 stays 5, 4.5 stays 4.5. */
function gradeText(value: number): string {
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

function OutcomeSection({ outcomes }: { outcomes: Summary["outcomes"] }) {
  const { completed, dropped, finished } = outcomes;
  return (
    <Section
      title="Call outcome"
      note={`${finished} finished calls. A call is completed when it ends in a result, and a drop-off when the caller leaves or the line goes quiet without one.`}
    >
      <dl className="grid grid-cols-2 gap-3">
        <Tile
          label="Completed calls"
          value={String(completed.total)}
          hint={shareLabel(completed.total, finished) + " of calls"}
        />
        <Tile
          label="Drop-offs"
          value={String(dropped.total)}
          hint={shareLabel(dropped.total, finished) + " of calls"}
        />
      </dl>
      <div className="grid gap-3 sm:grid-cols-2">
        <Rows
          title="How completed calls ended"
          rows={completed.by_outcome.map((o) => [o.label, o.count])}
        />
        <Rows
          title="When callers dropped off"
          rows={[
            ["Within 5 seconds", dropped.within_5s],
            ["Within 30 seconds", dropped.within_30s],
            ["After 30 seconds", dropped.over_30s],
          ]}
        />
      </div>
    </Section>
  );
}

function Rows({ title, rows }: { title: string; rows: [string, number][] }) {
  return (
    <div className="flex flex-col gap-2 rounded-2xl bg-white px-5 py-4">
      <h3 className="text-sm font-medium">{title}</h3>
      <ul className="flex flex-col gap-1 text-sm">
        {rows.map(([label, count]) => (
          <li key={label} className="flex justify-between gap-4">
            <span>{label}</span>
            <span className="tabular-nums text-muted-foreground">{count}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function CostSection({ cost }: { cost: Summary["cost"] }) {
  return (
    <Section
      title="Cost"
      note="Worked out from tokens, characters and call minutes at the rates in data/catalog/pricing.yaml. In rupees, GST not included."
    >
      <dl className="grid grid-cols-2 gap-3">
        <Tile
          label="Cost per call"
          value={rupeeLabel(cost.per_call)}
          hint={`${cost.calls} calls`}
        />
      </dl>
      <div className="flex flex-col gap-2 rounded-2xl bg-white px-5 py-4">
        <h3 className="text-sm font-medium">Cost per call, by model</h3>
        <ul className="flex flex-col gap-1 text-sm">
          {cost.models.map((model) => (
            <li
              key={model.key}
              className="flex items-center justify-between gap-4"
            >
              <span>
                {model.kind}{" "}
                <span className="text-muted-foreground">{model.model}</span>
              </span>
              <span className="tabular-nums">{rupeeLabel(model.per_call)}</span>
            </li>
          ))}
        </ul>
      </div>
    </Section>
  );
}
