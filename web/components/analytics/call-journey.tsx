"use client";

import { useMemo, useState } from "react";

import {
  msLabel,
  offsetLabel,
  stageLabel,
  toolLabel,
} from "@/lib/analytics/labels";
import type { JourneyItem } from "@/lib/analytics/types";
import { Pill, StatPill } from "@/components/ui/pill";

type Filter = "all" | "speech" | "steps" | "rules";

const FILTERS: [Filter, string][] = [
  ["all", "Everything"],
  ["speech", "Speech"],
  ["steps", "Stages, tools and lookups"],
  ["rules", "Rules and handoffs"],
];

function inFilter(item: JourneyItem, filter: Filter): boolean {
  if (filter === "all") return true;
  if (filter === "speech") return item.kind === "said";
  if (filter === "steps") {
    return ["stage", "tool", "lookup"].includes(item.kind);
  }
  return item.kind === "rule" || item.kind === "handoff";
}

export function JourneySummary({ journey }: { journey: JourneyItem[] }) {
  const facts = useMemo(() => summarise(journey), [journey]);
  return (
    <section
      className="flex flex-col gap-3 rounded-2xl bg-white px-5 py-4"
      aria-label="Call at a glance"
    >
      <h3 className="text-sm font-medium">At a glance</h3>
      {facts.path.length > 0 ? (
        <div className="flex flex-wrap items-center gap-1.5">
          {facts.path.map((stage, index) => (
            <span
              key={`${stage}-${index}`}
              className="flex items-center gap-1.5"
            >
              {index > 0 ? (
                <span aria-hidden className="text-muted-foreground">
                  →
                </span>
              ) : null}
              <Pill tone="info">{stageLabel(stage)}</Pill>
            </span>
          ))}
        </div>
      ) : null}
      <div className="flex flex-wrap gap-1.5">
        {facts.tools.length === 0 ? (
          <StatPill label="Tools" value="none" tone="tool" />
        ) : (
          facts.tools.map(([name, count]) => (
            <StatPill
              key={name}
              label={toolLabel(name)}
              value={`×${count}`}
              tone="tool"
            />
          ))
        )}
      </div>
      <div className="flex flex-wrap gap-1.5">
        <StatPill label="Lookups" value={String(facts.lookups)} tone="lookup" />
        <StatPill
          label="Cut off"
          value={String(facts.interrupted)}
          tone={facts.interrupted > 0 ? "warn" : "neutral"}
        />
        <StatPill
          label="Rule flags"
          value={String(facts.rules)}
          tone={facts.rules > 0 ? "bad" : "good"}
        />
        <StatPill label="Handoffs" value={String(facts.handoffs)} />
        {facts.slowest != null ? (
          <StatPill label="Slowest reply" value={msLabel(facts.slowest)} />
        ) : null}
      </div>
    </section>
  );
}

export function CallJourney({ journey }: { journey: JourneyItem[] }) {
  const [filter, setFilter] = useState<Filter>("all");
  const shown = journey.filter((item) => inFilter(item, filter));

  return (
    <section
      className="flex flex-col gap-3 rounded-2xl bg-white px-5 py-4"
      aria-label="Call journey"
    >
      <h3 className="text-sm font-medium">Call journey</h3>
      <div className="flex flex-wrap gap-2" role="group" aria-label="Show">
        {FILTERS.map(([value, label]) => (
          <button
            key={value}
            type="button"
            aria-pressed={filter === value}
            onClick={() => setFilter(value)}
            className={`min-h-9 rounded-full border px-3 text-sm ${
              filter === value
                ? "bg-foreground text-background"
                : "hover:bg-muted"
            }`}
          >
            {label}
          </button>
        ))}
      </div>
      {shown.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          Nothing was recorded for this view.
        </p>
      ) : (
        <ol className="flex flex-col">
          {shown.map((item, position) => (
            <li
              key={`${item.at_ms}-${position}`}
              className="grid grid-cols-[3rem_1fr] gap-3 border-l py-2 pl-3"
            >
              <span className="text-xs tabular-nums text-muted-foreground">
                {offsetLabel(item.at_ms)}
              </span>
              <Entry item={item} />
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}

function Entry({ item }: { item: JourneyItem }) {
  switch (item.kind) {
    case "said": {
      const caller = item.role === "user";
      return (
        <div
          className={`max-w-[90%] rounded-2xl px-4 py-2 text-sm ${
            caller ? "bg-white" : "bg-[#2a2c33] text-white"
          }`}
        >
          <span className="block text-xs opacity-60">
            {caller ? "Caller" : "Dhwani"}
            {item.interrupted ? " · cut off" : ""}
          </span>
          {item.text}
        </div>
      );
    }
    case "timing":
      return (
        <div className="flex flex-wrap gap-1.5">
          <StatPill label="Reply" value={msLabel(item.reply_ms)} />
          <StatPill label="Model" value={msLabel(item.llm_ms)} />
          <StatPill label="Voice" value={msLabel(item.voice_ms)} />
          {item.input_tokens ? (
            <StatPill label="Tokens in" value={String(item.input_tokens)} />
          ) : null}
        </div>
      );
    case "stage":
      return (
        <div className="flex flex-wrap items-center gap-1.5">
          <Pill tone="info">Stage</Pill>
          <span className="text-sm">
            {stageLabel(item.previous)} → {stageLabel(item.stage)}
          </span>
          {item.card_id ? <Pill>{item.card_id}</Pill> : null}
        </div>
      );
    case "tool":
      return (
        <div className="flex flex-col gap-1">
          <div className="flex flex-wrap items-center gap-1.5">
            <Pill tone={item.ok === false ? "bad" : "tool"}>Tool</Pill>
            <span className="text-sm">{toolLabel(item.name)}</span>
            {item.ok === false ? (
              <Pill tone="bad">
                failed{item.error ? `: ${item.error}` : ""}
              </Pill>
            ) : null}
          </div>
          {Object.keys(item.arguments).length > 0 ? (
            <details className="text-xs text-muted-foreground">
              <summary className="cursor-pointer">Details</summary>
              <pre className="whitespace-pre-wrap break-words">
                {JSON.stringify(item.arguments, null, 2)}
              </pre>
            </details>
          ) : null}
        </div>
      );
    case "lookup":
      return (
        <div className="flex flex-wrap items-center gap-1.5">
          <Pill tone="lookup">Lookup</Pill>
          <StatPill label="" value={msLabel(item.latency_ms)} />
          {item.chunk_ids.length === 0 ? (
            <span className="text-sm text-muted-foreground">nothing found</span>
          ) : (
            <span className="text-xs text-muted-foreground">
              {item.chunk_ids.length} notes
            </span>
          )}
        </div>
      );
    case "rule":
      return (
        <div className="flex flex-wrap items-center gap-1.5">
          <Pill tone="bad">Rule</Pill>
          <span className="text-sm">{item.rule_id}</span>
          {item.action ? <Pill>{item.action}</Pill> : null}
        </div>
      );
    case "handoff":
      return (
        <div className="flex flex-wrap items-center gap-1.5">
          <Pill tone="warn">Handoff</Pill>
          <span className="text-sm">
            {String(item.handoff_kind ?? "passed to a person")}
          </span>
        </div>
      );
    default:
      return (
        <div className="flex flex-wrap items-center gap-1.5">
          <Pill>{item.label}</Pill>
          {item.detail ? (
            <span className="text-xs text-muted-foreground">{item.detail}</span>
          ) : null}
        </div>
      );
  }
}

function summarise(journey: JourneyItem[]) {
  const tools = new Map<string, number>();
  const path: string[] = [];
  let lookups = 0;
  let interrupted = 0;
  let rules = 0;
  let handoffs = 0;
  let slowest: number | null = null;
  for (const item of journey) {
    if (item.kind === "tool") {
      tools.set(item.name, (tools.get(item.name) ?? 0) + 1);
    } else if (item.kind === "stage" && item.stage) {
      if (path.length === 0 && item.previous) path.push(item.previous);
      path.push(item.stage);
    } else if (item.kind === "lookup") lookups += 1;
    else if (item.kind === "said" && item.interrupted) interrupted += 1;
    else if (item.kind === "rule") rules += 1;
    else if (item.kind === "handoff") handoffs += 1;
    else if (item.kind === "timing" && item.reply_ms != null) {
      slowest = Math.max(slowest ?? 0, item.reply_ms);
    }
  }
  return {
    tools: [...tools.entries()],
    path,
    lookups,
    interrupted,
    rules,
    handoffs,
    slowest,
  };
}
