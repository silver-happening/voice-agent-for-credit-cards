"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { apiBase } from "@/lib/voice/offer";
import type {
  CallScore,
  Customer,
  FinishedCall,
  JourneyItem,
  SpokenLine,
} from "@/lib/analytics/types";

import { CallDetail } from "./call-detail";
import { CallList } from "./call-list";

type BoardState =
  | { kind: "loading" }
  | { kind: "unavailable" }
  | { kind: "missing" }
  | { kind: "list"; calls: FinishedCall[] }
  | {
      kind: "detail";
      call: FinishedCall;
      turns: SpokenLine[];
      journey: JourneyItem[];
      score: CallScore | null;
      customer: Customer | null;
    };

export function AnalyticsBoard() {
  const params = useSearchParams();
  const callId = params.get("call");

  return (
    <div className="flex flex-col gap-6">
      <AnalyticsLoader callId={callId} />
      <p className="text-sm text-white">
        <Link className="underline underline-offset-4" href="/">
          Back to the call
        </Link>
      </p>
    </div>
  );
}

function AnalyticsLoader({ callId }: { callId: string | null }) {
  const [state, setState] = useState<BoardState>({ kind: "loading" });

  useEffect(() => {
    let cancelled = false;
    const url = callId
      ? `${apiBase()}/api/analytics/calls/${encodeURIComponent(callId)}`
      : `${apiBase()}/api/analytics/calls`;

    void fetch(url)
      .then(async (response) => {
        if (response.status === 404) return { kind: "missing" } as const;
        if (!response.ok) return { kind: "unavailable" } as const;
        const body = (await response.json()) as {
          available?: boolean;
          calls?: FinishedCall[];
          call?: FinishedCall | null;
          turns?: SpokenLine[];
          journey?: JourneyItem[];
          score?: CallScore | null;
          customer?: Customer | null;
        };
        if (!body.available) return { kind: "unavailable" } as const;
        if (callId) {
          if (!body.call) return { kind: "missing" } as const;
          return {
            kind: "detail" as const,
            call: body.call,
            turns: body.turns ?? [],
            journey: body.journey ?? [],
            score: body.score ?? null,
            customer: body.customer ?? null,
          };
        }
        return { kind: "list" as const, calls: body.calls ?? [] };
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
  }, [callId]);

  if (state.kind === "loading") {
    return <p>Loading scores…</p>;
  }
  if (state.kind === "unavailable") {
    return (
      <p role="status">
        Call scores are not available right now. A call can still start.
      </p>
    );
  }
  if (state.kind === "missing") {
    return <p role="status">This call is not on the list.</p>;
  }
  if (state.kind === "detail") {
    return (
      <CallDetail
        call={state.call}
        turns={state.turns}
        journey={state.journey}
        score={state.score}
        customer={state.customer}
      />
    );
  }
  return <CallList calls={state.calls} />;
}
