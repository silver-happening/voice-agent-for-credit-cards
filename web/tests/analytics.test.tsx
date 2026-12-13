import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CallDetail } from "../components/analytics/call-detail";
import type { JourneyItem } from "../lib/analytics/types";
import { CallList } from "../components/analytics/call-list";
import {
  figuresLabel,
  qualityLabel,
  replyLabel,
  rulesLabel,
} from "../lib/analytics/labels";
import type { CallScore, FinishedCall } from "../lib/analytics/types";

const call: FinishedCall = {
  call_id: "01936b8e-8a10-7e21-9c4d-5e6f708192a3",
  started_at: "2026-12-13T04:56:00Z",
  ended_at: "2026-12-13T05:02:00Z",
  phone_e164: "+919876543210",
  display_name: null,
  outcome: "info_only",
  stage_reached: "explain",
  reply: {
    recorded: true,
    p50_ms: 700,
    p95_ms: 700,
    llm_ttft_p50_ms: 180,
    stt_p50_ms: 250,
    tts_ttfb_p50_ms: 90,
  },
  figures: {
    checked: true,
    total: 1,
    correct: 0,
    mismatches: [
      {
        claim: "The Millennia annual fee is ₹99999.",
        expected: "published 1000",
      },
    ],
  },
  rules_held: false,
};

const score: CallScore = {
  reply: call.reply,
  figures: call.figures,
  rules: {
    held: false,
    violations: [
      {
        rule_id: "fact.catalog",
        turn_index: 0,
        detail: "99999 does not match the stated fee.",
      },
    ],
  },
  quality: {
    recommendation_fit: null,
    clarity_brevity: null,
    tone_empathy: null,
    goal_progress: null,
    language_match: null,
  },
  note: "Checked the spoken lines against the card and the rules. Quality was not judged.",
};

describe("analytics labels", () => {
  it("leaves an unrecorded reply time blank", () => {
    expect(
      replyLabel({
        recorded: false,
        p50_ms: null,
        p95_ms: null,
        llm_ttft_p50_ms: null,
        stt_p50_ms: null,
        tts_ttfb_p50_ms: null,
      }),
    ).toBe("Reply time was not recorded");
    expect(
      figuresLabel({ checked: false, total: 0, correct: 0, mismatches: [] }),
    ).toBe("No figures were checked");
    expect(rulesLabel(true)).toBe("The rules held");
    expect(qualityLabel(score.quality)).toBe("Not graded");
  });
});

describe("analytics views", () => {
  it("lists a finished call with the three checks", () => {
    render(<CallList calls={[call]} />);

    expect(
      screen.getByRole("link", { name: /\+91 98765 43210/ }),
    ).toHaveAttribute("href", `/dashboard/calls?call=${call.call_id}`);
    expect(screen.getByText("Replies took 700 ms")).toBeInTheDocument();
    expect(screen.getByText("0 of 1 matched the card")).toBeInTheDocument();
    expect(screen.getByText("A rule was broken")).toBeInTheDocument();
  });

  it("opens one call and leaves quality blank", () => {
    render(
      <CallDetail
        call={call}
        turns={[
          {
            index: 0,
            role: "assistant",
            text: "The Millennia annual fee is ₹99999.",
            interrupted: false,
          },
        ]}
        journey={[]}
        score={score}
      />,
    );

    expect(screen.getByText("Quality: Not graded")).toBeInTheDocument();
    expect(
      screen.getByText(
        "A figure did not match the card 99999 does not match the stated fee.",
      ),
    ).toBeInTheDocument();
    expect(screen.getByText("Dhwani")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "All calls" })).toHaveAttribute(
      "href",
      "/dashboard/calls",
    );
  });

  it("shows the journey and filters it", () => {
    const journey: JourneyItem[] = [
      {
        kind: "said",
        at_ms: 1000,
        role: "assistant",
        text: "Hello",
        interrupted: false,
      },
      {
        kind: "stage",
        at_ms: 5000,
        stage: "discovery",
        previous: "greeting",
        card_id: null,
        by: "server",
      },
      {
        kind: "tool",
        at_ms: 9000,
        name: "recommend_cards",
        arguments: { spend: 1 },
        ok: true,
        error: null,
        result: null,
      },
      { kind: "lookup", at_ms: 9500, chunk_ids: ["card-a"], latency_ms: 12 },
    ];
    render(
      <CallDetail call={call} turns={[]} journey={journey} score={score} />,
    );

    expect(screen.getByText("Hello")).toBeInTheDocument();
    expect(screen.getAllByText(/Greeting → Finding out needs/).length).toBe(2);
    expect(screen.getAllByText(/Picked cards/).length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole("button", { name: "Speech" }));
    expect(screen.getByText("Hello")).toBeInTheDocument();
    expect(screen.queryByText("card-a")).not.toBeInTheDocument();
  });
});
