"use client";

import { useEffect, useState } from "react";

import type { Summary } from "@/lib/analytics/types";
import { apiBase } from "@/lib/voice/offer";

import { AnalyticsSections } from "./analytics-sections";

type State =
  | { kind: "loading" }
  | { kind: "unavailable" }
  | { kind: "ready"; summary: Summary };

/** Four sections of totals across finished calls. The list itself is under Call logs. */
export function AnalyticsOverview() {
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;
    void fetch(`${apiBase()}/api/analytics/summary`)
      .then(async (response) => {
        if (!response.ok) return { kind: "unavailable" } as const;
        const body = (await response.json()) as Partial<Summary> & {
          available?: boolean;
        };
        if (!body.available || !body.latency) {
          return { kind: "unavailable" } as const;
        }
        return { kind: "ready" as const, summary: body as Summary };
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
  }, []);

  if (state.kind === "loading") return <p>Loading scores…</p>;
  if (state.kind === "unavailable") {
    return (
      <p role="status">
        Call scores are not available right now. A call can still start.
      </p>
    );
  }
  if (state.summary.outcomes.finished === 0) {
    return <p className="text-[#5b5b63]">No finished calls yet.</p>;
  }
  return <AnalyticsSections summary={state.summary} />;
}
