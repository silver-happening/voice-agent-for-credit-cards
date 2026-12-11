"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { outcomeLabel, percent, when } from "./labels";

type Analytics = {
  summary: {
    calls: number;
    active: number;
    avg_quality: number | null;
    avg_duration_sec: number | null;
    pitch_rate: number;
    interest_rate: number;
    application_rate: number;
    callback_rate: number;
    objection_handle_rate: number | null;
    compliance_rate: number;
    avg_stt_ms: number | null;
    avg_llm_ms: number | null;
    avg_tts_ms: number | null;
    profile_completeness: number | null;
  };
  scenarios: Record<string, number>;
  outcomes: { outcome: string; count: number }[];
  calls: {
    id: string;
    started_at: string;
    status: string;
    outcome: string | null;
    quality_score: number | null;
    recommended_card: string | null;
    duration_sec: number | null;
    name: string | null;
    llm_mode: string;
  }[];
};

const SCENARIOS: [string, string][] = [
  ["needs_discovered", "Needs discovered"],
  ["card_pitched", "Card pitched"],
  ["fees_explained", "Fees explained"],
  ["rewards_explained", "Rewards explained"],
  ["eligibility_explained", "Eligibility explained"],
  ["objection_handled", "Objections handled"],
  ["interest_captured", "Interest captured"],
  ["application_started", "Applications started"],
  ["callback_scheduled", "Callbacks set"],
];

export function Dashboard() {
  const [data, setData] = useState<Analytics | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let stop = false;
    async function load() {
      try {
        const response = await fetch("/api/analytics", { cache: "no-store" });
        const payload = (await response.json()) as Analytics & { error?: string };
        if (!response.ok) throw new Error(payload.error || "Could not load metrics.");
        if (!stop) setData(payload);
      } catch (reason) {
        if (!stop) setError(reason instanceof Error ? reason.message : "Could not load metrics.");
      }
    }
    void load();
    const timer = window.setInterval(() => void load(), 5000);
    return () => {
      stop = true;
      window.clearInterval(timer);
    };
  }, []);

  if (error) {
    return (
      <main className="page">
        <p className="error">{error}</p>
      </main>
    );
  }
  if (!data) {
    return (
      <main className="page">
        <p className="lede">Loading call metrics.</p>
      </main>
    );
  }
  if (data.summary.calls === 0) {
    return (
      <main className="page">
        <p className="kicker">Calls</p>
        <h1>No calls on this desk yet</h1>
        <p className="lede">Start a conversation and the score, outcome, and captured profile will show up here. Metrics stay in this browser session.</p>
        <Link className="primary" href="/" style={{ display: "inline-block", textDecoration: "none" }}>
          Talk with Nia
        </Link>
      </main>
    );
  }

  const total = data.summary.calls;
  return (
    <main className="page">
      <p className="kicker">Calls</p>
      <h1>How the desk is doing</h1>
      <p className="lede">Each call is scored from what was actually said: needs, the pitch, fees, rewards, eligibility, objections, and whether interest became an application or a callback. A language-model key adds a short review when the call ends. It does not replace this score.</p>
      <section className="metrics">
        <article className="tile"><b>{total}</b><span>Calls · {data.summary.active} live</span></article>
        <article className="tile"><b>{data.summary.avg_quality ?? "—"}</b><span>Average quality</span></article>
        <article className="tile"><b>{percent(data.summary.application_rate)}</b><span>Application rate</span></article>
        <article className="tile"><b>{percent(data.summary.callback_rate)}</b><span>Callback rate</span></article>
      </section>
      <section className="metrics">
        <article className="tile"><b>{percent(data.summary.pitch_rate)}</b><span>Pitched a card</span></article>
        <article className="tile"><b>{percent(data.summary.interest_rate)}</b><span>Interest captured</span></article>
        <article className="tile"><b>{data.summary.objection_handle_rate == null ? "—" : percent(data.summary.objection_handle_rate)}</b><span>Objections handled</span></article>
        <article className="tile"><b>{percent(data.summary.compliance_rate)}</b><span>No guaranteed approval</span></article>
      </section>
      <section className="sheet">
        <h2>Scenario coverage</h2>
        <div className="bars">
          {SCENARIOS.map(([key, label]) => {
            const count = data.scenarios[key] ?? 0;
            return (
              <div className="bar-row" key={key}>
                <span>{label}</span>
                <div className="track"><i style={{ width: `${total ? (count / total) * 100 : 0}%` }} /></div>
                <span>{count}</span>
              </div>
            );
          })}
        </div>
      </section>
      <section className="sheet">
        <h2>Latency and outcomes</h2>
        <p className="lede">
          Speech recognition {ms(data.summary.avg_stt_ms)} · guide or model {ms(data.summary.avg_llm_ms)} · voice {ms(data.summary.avg_tts_ms)} · average length {data.summary.avg_duration_sec ?? "—"}s · profile fields {data.summary.profile_completeness ?? "—"}%
        </p>
        <p className="lede">{data.outcomes.map((item) => `${outcomeLabel(item.outcome)} ${item.count}`).join(" · ")}</p>
      </section>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>When</th>
              <th>Outcome</th>
              <th>Quality</th>
              <th>Card</th>
              <th>Name</th>
              <th>Length</th>
              <th>Replies</th>
            </tr>
          </thead>
          <tbody>
            {data.calls.map((call) => (
              <tr key={call.id}>
                <td><Link href={`/dashboard/${call.id}`}>{when(call.started_at)}</Link></td>
                <td>{outcomeLabel(call.outcome)}{call.status === "active" ? " · live" : ""}</td>
                <td>{call.quality_score == null ? "—" : Math.round(call.quality_score)}</td>
                <td>{call.recommended_card ?? "—"}</td>
                <td>{call.name ?? "—"}</td>
                <td>{call.duration_sec == null ? "—" : call.duration_sec < 1 ? "<1s" : `${call.duration_sec}s`}</td>
                <td>{call.llm_mode === "model" ? "Language model" : call.llm_mode === "mixed" ? "Mixed" : "Card guide"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  );
}

function ms(value: number | null): string {
  if (value == null) return "—";
  return `${value} ms`;
}
