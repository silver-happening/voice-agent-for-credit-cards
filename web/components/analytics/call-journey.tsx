"use client";

import { useMemo, useState } from "react";

import {
  msLabel,
  offsetLabel,
  stageLabel,
  toolLabel,
} from "@/lib/analytics/labels";
import type { JourneyItem } from "@/lib/analytics/types";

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
    <section className="flex flex-col gap-2" aria-label="Call at a glance">
      <h3 className="font-medium">At a glance</h3>
      {facts.path.length > 0 ? (
        <p className="text-sm">
          <span className="text-muted-foreground">Stages: </span>
          {facts.path.map(stageLabel).join(" → ")}
        </p>
      ) : null}
      <p className="text-sm">
        <span className="text-muted-foreground">Tools: </span>
        {facts.tools.length === 0
          ? "none used"
          : facts.tools
              .map(([name, count]) => `${toolLabel(name)} ×${count}`)
              .join(", ")}
      </p>
      <p className="text-sm text-muted-foreground">
        {facts.lookups} lookups · {facts.interrupted} times cut off ·{" "}
        {facts.rules} rule flags · {facts.handoffs} handoffs
        {facts.slowest != null
          ? ` · slowest reply ${msLabel(facts.slowest)}`
          : ""}
      </p>
    </section>
  );
}

export function CallJourney({ journey }: { journey: JourneyItem[] }) {
  const [filter, setFilter] = useState<Filter>("all");
  const shown = journey.filter((item) => inFilter(item, filter));

  return (
    <section className="flex flex-col gap-3" aria-label="Call journey">
      <h3 className="font-medium">Call journey</h3>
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
    case "said":
      return (
        <div>
          <p className="text-xs font-medium text-muted-foreground">
            {item.role === "user" ? "Caller" : "Dhwani"}
            {item.interrupted ? " · cut off" : ""}
          </p>
          <p>{item.text}</p>
        </div>
      );
    case "timing":
      return (
        <p className="text-xs text-muted-foreground">
          Reply {msLabel(item.reply_ms)} · model {msLabel(item.llm_ms)} · voice{" "}
          {msLabel(item.voice_ms)}
          {item.input_tokens ? ` · ${item.input_tokens} tokens in` : ""}
        </p>
      );
    case "stage":
      return (
        <p className="text-sm">
          <span className="font-medium">Stage:</span>{" "}
          {stageLabel(item.previous)} → {stageLabel(item.stage)}
          {item.by === "server" ? " (set by the system)" : ""}
          {item.card_id ? ` · card ${item.card_id}` : ""}
        </p>
      );
    case "tool":
      return (
        <div className="text-sm">
          <p>
            <span className="font-medium">Tool:</span> {toolLabel(item.name)}{" "}
            <code className="text-xs text-muted-foreground">{item.name}</code>
            {item.ok === false ? (
              <span className="text-destructive">
                {" "}
                · failed{item.error ? ` (${item.error})` : ""}
              </span>
            ) : null}
          </p>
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
        <p className="text-sm">
          <span className="font-medium">Looked up:</span>{" "}
          {item.chunk_ids.join(", ") || "nothing found"}
          <span className="text-xs text-muted-foreground">
            {" "}
            · {msLabel(item.latency_ms)}
          </span>
        </p>
      );
    case "rule":
      return (
        <p className="text-sm">
          <span className="font-medium">Rule flagged:</span> {item.rule_id}
          {item.action ? ` · ${item.action}` : ""}
          {item.detail ? ` · ${item.detail}` : ""}
        </p>
      );
    case "handoff":
      return (
        <p className="text-sm">
          <span className="font-medium">Handoff:</span>{" "}
          {String(item.handoff_kind ?? "request passed to a person")}
        </p>
      );
    default:
      return (
        <p className="text-xs text-muted-foreground">
          {item.label}
          {item.detail ? ` · ${item.detail}` : ""}
        </p>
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
