import { render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { AnalyticsSections } from "@/components/analytics/analytics-sections";
import type { Summary } from "@/lib/analytics/types";

const summary: Summary = {
  latency: {
    replies: 12,
    p50_ms: 640,
    p90_ms: 1320,
    stages: [
      { key: "stt_final_ms", label: "Speech to text", p90_ms: 410 },
      { key: "retrieval_ms", label: "Card notes lookup", p90_ms: null },
    ],
  },
  outcomes: {
    finished: 10,
    completed: {
      total: 6,
      by_outcome: [
        { key: "lead_captured", label: "Application lead saved", count: 2 },
        { key: "not_interested", label: "Not interested", count: 4 },
      ],
    },
    dropped: { total: 4, within_5s: 1, within_30s: 1, over_30s: 2 },
  },
  cost: {
    currency: "INR",
    calls: 10,
    per_call: 3.456,
    models: [
      {
        key: "llm",
        kind: "Language model",
        model: "sarvam-105b-conversations",
        per_call: 0.9,
        total: 9,
      },
    ],
  },
};

describe("analytics sections", () => {
  it("shows the four sections with p90 and p50", () => {
    render(<AnalyticsSections summary={summary} />);
    for (const name of ["Latency", "Call quality", "Call outcome", "Cost"]) {
      expect(screen.getByRole("heading", { name })).toBeInTheDocument();
    }
    expect(screen.getByText("1.3 s")).toBeInTheDocument();
    expect(screen.getByText("640 ms")).toBeInTheDocument();
    expect(screen.getByText(/Not scored yet/)).toBeInTheDocument();
  });

  it("lists stage p90s, drop-off buckets and cost by model", () => {
    render(<AnalyticsSections summary={summary} />);
    expect(screen.getByText("410 ms")).toBeInTheDocument();
    expect(screen.getByText("Within 5 seconds")).toBeInTheDocument();
    expect(screen.getByText("After 30 seconds")).toBeInTheDocument();
    expect(screen.getByText("₹3.46")).toBeInTheDocument();
    expect(screen.getByText("sarvam-105b-conversations")).toBeInTheDocument();
  });

  it("shows graded quality with averages and acceptable calls", () => {
    render(
      <AnalyticsSections
        summary={{
          ...summary,
          quality: {
            judged: 4,
            overall: 3.8,
            acceptable: { yes: 3, no: 1 },
            grades: [
              {
                key: "recommendation_fit",
                label: "Card fit",
                average: 4.25,
                count: 4,
              },
              {
                key: "objection_handling",
                label: "Handling concerns",
                average: null,
                count: 0,
              },
              {
                key: "tone_empathy",
                label: "Tone",
                average: 5,
                count: 2,
              },
            ],
          },
        }}
      />,
    );
    expect(screen.getByText("3.8 of 5")).toBeInTheDocument();
    expect(screen.getByText("75%")).toBeInTheDocument();
    expect(screen.getByText("3 of 4 graded calls")).toBeInTheDocument();
    expect(screen.queryByText("Calls graded")).not.toBeInTheDocument();
    expect(screen.getByText("4.3")).toBeInTheDocument();
    const quality = within(
      screen.getByRole("region", { name: "Call quality" }),
    );
    expect(quality.getByText("–")).toBeInTheDocument();
    expect(quality.getByText("5")).toBeInTheDocument();
    expect(screen.queryByText(/calls\)/)).not.toBeInTheDocument();
    expect(screen.queryByText(/Not scored yet/)).not.toBeInTheDocument();
  });
});
