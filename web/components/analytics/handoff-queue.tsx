"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import type { Handoff } from "@/lib/analytics/types";
import { apiBase } from "@/lib/voice/offer";

const QUEUE_LABEL: Record<string, string> = {
  sales: "Sales",
  credit_review: "Credit review",
  servicing: "Servicing",
  grievance: "Grievance",
  privacy: "Privacy",
};

type State =
  | { kind: "loading" }
  | { kind: "unavailable" }
  | { kind: "ready"; queues: string[]; handoffs: Handoff[] };

export function HandoffQueue() {
  const [state, setState] = useState<State>({ kind: "loading" });
  const [queue, setQueue] = useState("");

  useEffect(() => {
    let cancelled = false;
    const query = queue ? `?queue=${encodeURIComponent(queue)}` : "";
    void fetch(`${apiBase()}/api/handoffs${query}`)
      .then(async (response) => {
        if (!response.ok) return { kind: "unavailable" } as const;
        const body = (await response.json()) as {
          available?: boolean;
          queues?: string[];
          handoffs?: Handoff[];
        };
        if (!body.available) return { kind: "unavailable" } as const;
        return {
          kind: "ready" as const,
          queues: body.queues ?? [],
          handoffs: body.handoffs ?? [],
        };
      })
      .then((next) => {
        if (!cancelled) setState(next);
      })
      .catch(() => {
        if (!cancelled) setState({ kind: "unavailable" });
      });
    return () => {
      cancelled = true;
    };
  }, [queue]);

  if (state.kind === "loading") return <p>Loading handoffs…</p>;
  if (state.kind === "unavailable") {
    return <p role="status">Handoffs are not available right now.</p>;
  }

  return (
    <div className="flex flex-col gap-4">
      <div className="flex flex-wrap gap-2" role="group" aria-label="Queue">
        {["", ...state.queues].map((name) => (
          <button
            key={name || "all"}
            type="button"
            aria-pressed={queue === name}
            onClick={() => setQueue(name)}
            className="min-h-9 rounded-full border px-4 text-sm aria-pressed:bg-foreground aria-pressed:text-background"
          >
            {name ? (QUEUE_LABEL[name] ?? name) : "All"}
          </button>
        ))}
      </div>
      {state.handoffs.length === 0 ? (
        <p role="status">Nothing in this queue yet.</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {state.handoffs.map((item) => (
            <li key={item.id} className="rounded-xl border bg-card p-4">
              <div className="flex flex-wrap items-baseline justify-between gap-2">
                <p className="font-medium">
                  {item.label}
                  {item.card_id ? ` · ${item.card_id}` : ""}
                </p>
                <p className="text-sm text-muted-foreground">
                  {QUEUE_LABEL[item.queue] ?? item.queue} ·{" "}
                  {new Date(item.created_at).toLocaleString()}
                </p>
              </div>
              <p className="mt-1 text-sm leading-relaxed">{item.summary}</p>
              {item.caller_question ? (
                <p className="mt-1 text-sm text-muted-foreground">
                  Caller: “{item.caller_question}”
                </p>
              ) : null}
              <p className="mt-2 text-sm text-muted-foreground">
                {item.customer_name ?? "Unknown caller"}
                {item.phone_e164 ? ` · ${item.phone_e164}` : ""}
                {item.email ? ` · ${item.email}` : ""}
                {item.preferred_time_text
                  ? ` · wants: ${item.preferred_time_text}`
                  : ""}
              </p>
              {item.documents.length > 0 ? (
                <ul className="mt-2 list-disc pl-5 text-sm">
                  {item.documents.map((doc) => (
                    <li key={doc}>{doc}</li>
                  ))}
                </ul>
              ) : null}
              <p className="mt-2 text-sm">
                <Link
                  className="underline underline-offset-4"
                  href={`/dashboard/calls?call=${item.call_id}`}
                >
                  See the call
                </Link>
              </p>
            </li>
          ))}
        </ul>
      )}
      <p className="text-sm">
        <Link className="underline underline-offset-4" href="/dashboard">
          All calls
        </Link>
      </p>
    </div>
  );
}
