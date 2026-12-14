"use client";

import { useEffect, useState } from "react";

import type { FinishedCall } from "@/lib/analytics/types";
import { apiBase } from "@/lib/voice/offer";

import { CallStats } from "./call-stats";

type State =
  | { kind: "loading" }
  | { kind: "unavailable" }
  | { kind: "ready"; calls: FinishedCall[] };

/** Totals and breakdowns across the finished calls. The list itself is under Call logs. */
export function AnalyticsOverview() {
  const [state, setState] = useState<State>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;
    void fetch(`${apiBase()}/api/analytics/calls`)
      .then(async (response) => {
        if (!response.ok) return { kind: "unavailable" } as const;
        const body = (await response.json()) as {
          available?: boolean;
          calls?: FinishedCall[];
        };
        if (!body.available) return { kind: "unavailable" } as const;
        return { kind: "ready" as const, calls: body.calls ?? [] };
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
  if (state.calls.length === 0) {
    return <p className="text-[#5b5b63]">No finished calls yet.</p>;
  }
  return <CallStats calls={state.calls} />;
}
