import {
  msLabel,
  outcomeLabel,
  stageLabel,
  toolLabel,
} from "@/lib/analytics/labels";
import type { FinishedCall } from "@/lib/analytics/types";

function median(values: number[]): number | null {
  if (values.length === 0) return null;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

function tally(keys: string[]): [string, number][] {
  const counts = new Map<string, number>();
  for (const key of keys) counts.set(key, (counts.get(key) ?? 0) + 1);
  return [...counts.entries()].sort((a, b) => b[1] - a[1]);
}

export function CallStats({ calls }: { calls: FinishedCall[] }) {
  if (calls.length === 0) return null;

  const replies = calls
    .map((call) => call.reply.p50_ms)
    .filter((value): value is number => value != null);
  const judged = calls.filter((call) => call.rules_held !== null);
  const held = judged.filter((call) => call.rules_held).length;
  const claims = calls.reduce((sum, call) => sum + call.figures.total, 0);
  const right = calls.reduce((sum, call) => sum + call.figures.correct, 0);
  const outcomes = tally(calls.map((call) => outcomeLabel(call.outcome)));
  const stages = tally(calls.map((call) => stageLabel(call.stage_reached)));
  const toolTotals = new Map<string, number>();
  for (const call of calls) {
    for (const [name, count] of Object.entries(call.tools ?? {})) {
      toolTotals.set(name, (toolTotals.get(name) ?? 0) + count);
    }
  }
  const tools = [...toolTotals.entries()].sort((a, b) => b[1] - a[1]);

  return (
    <section className="flex flex-col gap-4" aria-label="Overview">
      <dl className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <Tile label="Calls" value={String(calls.length)} />
        <Tile label="Typical reply" value={msLabel(median(replies))} />
        <Tile
          label="Rules held"
          value={judged.length ? `${held} of ${judged.length}` : "Not graded"}
        />
        <Tile
          label="Figures right"
          value={claims ? `${right} of ${claims}` : "None checked"}
        />
      </dl>
      <Breakdown title="How calls ended" rows={outcomes} />
      <Breakdown title="Furthest stage reached" rows={stages} />
      <Breakdown
        title="Tools used"
        rows={tools.map(([name, count]) => [toolLabel(name), count])}
        empty="No tool calls recorded yet."
      />
    </section>
  );
}

function Tile({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-white px-4 py-3">
      <dt className="text-xs text-muted-foreground">{label}</dt>
      <dd className="font-display text-[34px] leading-tight tabular-nums">
        {value}
      </dd>
    </div>
  );
}

function Breakdown({
  title,
  rows,
  empty,
}: {
  title: string;
  rows: [string, number][];
  empty?: string;
}) {
  const top = Math.max(1, ...rows.map(([, count]) => count));
  return (
    <div className="flex flex-col gap-2 rounded-2xl bg-white px-5 py-4">
      <h3 className="text-sm font-medium">{title}</h3>
      {rows.length === 0 ? (
        <p className="text-sm text-muted-foreground">{empty ?? "No data."}</p>
      ) : (
        <ul className="flex flex-col gap-1">
          {rows.map(([label, count]) => (
            <li
              key={label}
              className="grid grid-cols-[10rem_1fr_2rem] items-center gap-2 text-sm"
            >
              <span className="truncate">{label}</span>
              <span
                className="h-2.5 rounded-full bg-gradient-to-r from-[#ee8a3c] to-[#97a3ea]"
                style={{ width: `${(count / top) * 100}%` }}
                aria-hidden
              />
              <span className="tabular-nums text-muted-foreground">
                {count}
              </span>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
