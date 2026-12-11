"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { CardSummary, EvalView, Profile } from "../lib/types";
import { outcomeLabel, when } from "./labels";

type Bundle = {
  conversation: { id: string; started_at: string; status: string; summary: string | null; llm_mode: string };
  messages: { id: string; role: string; content: string; stt_ms: number | null; llm_ms: number | null; tts_ms: number | null; meta: { citations?: string[] } | null }[];
  profile: Profile;
  card: CardSummary | null;
  eval: EvalView | null;
};

const FIELDS: [keyof Profile, string][] = [
  ["name", "Name"],
  ["email", "Email"],
  ["phone", "Phone"],
  ["goal", "Goal"],
  ["top_categories", "Spend"],
  ["credit_band", "Credit"],
  ["fee_preference", "Fees"],
  ["income_band", "Income"],
  ["employment", "Work"],
  ["housing", "Housing"],
  ["interest_level", "Interest"],
  ["callback_window", "Callback"],
  ["application_status", "Application"],
  ["objections", "Objections"],
];

export function CallDetail({ id }: { id: string }) {
  const [bundle, setBundle] = useState<Bundle | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let stop = false;
    async function load() {
      const response = await fetch(`/api/conversations/${id}`, { cache: "no-store" });
      const payload = (await response.json()) as Bundle & { error?: string };
      if (stop) return;
      if (!response.ok) setError(payload.error || "Call not found.");
      else setBundle(payload);
    }
    void load().catch(() => setError("Could not load the call."));
    return () => {
      stop = true;
    };
  }, [id]);

  if (error) {
    return (
      <main className="page">
        <p className="error">{error}</p>
        <Link className="back" href="/dashboard">Back to calls</Link>
      </main>
    );
  }
  if (!bundle) {
    return (
      <main className="page">
        <p className="lede">Loading the call.</p>
      </main>
    );
  }
  const evaluation = bundle.eval;
  return (
    <main className="page">
      <p className="kicker"><Link className="back" href="/dashboard">Calls</Link></p>
      <h1>{outcomeLabel(evaluation?.outcome)}</h1>
      <p className="lede">
        {when(bundle.conversation.started_at)} · quality {evaluation ? Math.round(evaluation.quality_score) : "—"} · {bundle.card?.name ?? "No card"} · {bundle.conversation.llm_mode === "model" ? "Language model" : bundle.conversation.llm_mode === "mixed" ? "Mixed replies" : "Card guide"}
      </p>
      <div className="split">
        <section className="sheet">
          <h2>Transcript</h2>
          <div className="transcript" style={{ maxHeight: "none" }}>
            {bundle.messages.map((message) => (
              <article key={message.id} className={`bubble ${message.role === "user" ? "user" : ""}`}>
                <p className="who">{message.role === "user" ? "You" : "Nia"}</p>
                <p>{message.content}</p>
                <small>
                  {[message.stt_ms != null ? `speech ${message.stt_ms} ms` : "", message.llm_ms != null ? `reply ${message.llm_ms} ms` : "", message.tts_ms != null ? `voice ${message.tts_ms} ms` : ""]
                    .filter(Boolean)
                    .join(" · ") || " "}
                </small>
              </article>
            ))}
          </div>
        </section>
        <div>
          <section className="sheet">
            <h2>Score</h2>
            {evaluation ? (
              <ul className="rubric">
                {evaluation.rubric.map((item) => (
                  <li key={item.id}>
                    <span>{item.label}</span>
                    <strong className={item.pass ? "pass" : "fail"}>{item.pass ? "Pass" : "Miss"} · {item.points}/{item.weight}</strong>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="lede">This call has not been scored.</p>
            )}
            {evaluation?.judge_notes ? <p className="note">{evaluation.judge_notes}</p> : null}
            <p className="note">
              Recognition {evaluation?.latency_stt_ms ?? "—"} ms · reply {evaluation?.latency_llm_ms ?? "—"} ms · voice {evaluation?.latency_tts_ms ?? "—"} ms
            </p>
          </section>
          <section className="sheet">
            <h2>Customer</h2>
            <dl>
              {FIELDS.map(([key, label]) => (
                <FragmentRow key={key} label={label} value={bundle.profile[key]} />
              ))}
            </dl>
          </section>
        </div>
      </div>
    </main>
  );
}

function FragmentRow({ label, value }: { label: string; value: string | null }) {
  return (
    <>
      <dt>{label}</dt>
      <dd>{value && value !== "none" ? value : "—"}</dd>
    </>
  );
}
