"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import type { CardSummary, EvalView, Profile } from "../lib/types";
import { emptyProfile } from "../lib/types";
import { outcomeLabel } from "./labels";
import { pauseListening, prepareSpeech, primeMicrophone, resumeListening, speak, startListening, stopListening, stopSpeaking, transcribe } from "../voice/engine";

type ChatMessage = { id: string; role: string; content: string; responder?: string };

const SAMPLES = [
  "I spend mostly on groceries and I don't want an annual fee. My credit is good.",
  "I fly every month and I want lounge access. My credit is excellent.",
  "What is the foreign transaction fee on the travel card?",
  "The annual fee sounds too high.",
  "I'm interested. My name is Priya Shah, email priya@example.com. Call me tomorrow afternoon.",
];

const PROFILE_FIELDS: [keyof Profile, string][] = [
  ["name", "Name"],
  ["email", "Email"],
  ["phone", "Phone"],
  ["goal", "Goal"],
  ["top_categories", "Spend"],
  ["travel_frequency", "Travel"],
  ["credit_band", "Credit"],
  ["fee_preference", "Fees"],
  ["employment", "Work"],
  ["income_band", "Income"],
  ["housing", "Housing"],
  ["interest_level", "Interest"],
  ["callback_window", "Callback"],
  ["application_status", "Application"],
  ["objections", "Objections"],
];

type Phase = "idle" | "arming" | "listening" | "transcribing" | "thinking" | "speaking" | "ended";

export function TalkDesk() {
  const [phase, setPhase] = useState<Phase>("idle");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [profile, setProfile] = useState<Profile>(emptyProfile());
  const [card, setCard] = useState<CardSummary | null>(null);
  const [evaluation, setEvaluation] = useState<EvalView | null>(null);
  const [llm, setLlm] = useState(false);
  const [progress, setProgress] = useState("");
  const [error, setError] = useState("");
  const [draft, setDraft] = useState("");
  const [level, setLevel] = useState(0);
  const [speechReady, setSpeechReady] = useState(false);
  const callId = useRef<string | null>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const phaseRef = useRef<Phase>("idle");
  const levelPaint = useRef(false);

  useEffect(() => {
    phaseRef.current = phase;
  }, [phase]);

  useEffect(() => {
    scroller.current?.scrollTo({ top: scroller.current.scrollHeight });
  }, [messages, phase]);

  useEffect(() => {
    return () => {
      void stopListening();
    };
  }, []);

  async function ensureCall(): Promise<{ id: string; greeting: ChatMessage | null }> {
    if (callId.current) return { id: callId.current, greeting: null };
    const created = await request<Created>("/api/conversations", { method: "POST", body: "{}" });
    callId.current = created.id;
    setLlm(created.llm);
    setProfile(created.profile);
    setEvaluation(created.eval);
    const greeting = { id: created.message_id, role: "assistant", content: created.greeting, responder: "local" };
    setMessages((current) => (current.length ? current : [greeting]));
    return { id: created.id, greeting };
  }

  async function sendTurn(text: string, source: "mic" | "typed" | "sample", sttMs: number | null) {
    const { id, greeting } = await ensureCall();
    const userId = `local-${Date.now()}`;
    setMessages((current) => {
      const base = current.some((message) => message.role === "assistant") || !greeting ? current : [greeting];
      return [...base, { id: userId, role: "user", content: text }];
    });
    setPhase("thinking");
    const turn = await request<TurnResult>(`/api/conversations/${id}/turns`, {
      method: "POST",
      body: JSON.stringify({ text, source, stt_ms: sttMs }),
    });
    setMessages((current) => [
      ...current.map((message) => (message.id === userId ? { ...message, id: turn.user_message_id } : message)),
      { id: turn.assistant_message_id, role: "assistant", content: turn.say, responder: turn.responder },
    ]);
    setProfile(turn.profile);
    setCard(turn.recommended_card);
    if (turn.eval) setEvaluation(turn.eval);
    if (turn.ended) {
      setPhase("ended");
      await stopListening();
      return;
    }
    if (speechReady) {
      setPhase("speaking");
      await pauseListening().catch(() => undefined);
      try {
        const ttsMs = await speak(turn.say);
        await request(`/api/conversations/${id}/latency`, {
          method: "POST",
          body: JSON.stringify({ message_id: turn.assistant_message_id, tts_ms: ttsMs }),
        }).catch(() => undefined);
      } catch {
        setError("The voice model couldn't speak that reply. The text is on screen.");
      }
      if (phaseRef.current === "ended") return;
      await resumeListening().catch(() => undefined);
      setPhase("listening");
    } else {
      setPhase("idle");
    }
  }

  async function armVoice() {
    setError("");
    setPhase("arming");
    try {
      await primeMicrophone();
    } catch {
      setError("Microphone permission was blocked. You can still type, and the reply can be read on screen.");
      setPhase(callId.current ? "idle" : "idle");
      return;
    }
    try {
      await prepareSpeech(setProgress);
      setSpeechReady(true);
    } catch {
      setSpeechReady(false);
      setError("The open-source speech models did not load. Typing still runs the same card desk.");
      setPhase("idle");
      return;
    }
    const { id, greeting } = await ensureCall();
    setPhase("speaking");
    try {
      const spoken = greeting?.content;
      const greetingId = greeting?.id;
      if (spoken && greetingId) {
        const ttsMs = await speak(spoken);
        await request(`/api/conversations/${id}/latency`, {
          method: "POST",
          body: JSON.stringify({ message_id: greetingId, tts_ms: ttsMs }),
        }).catch(() => undefined);
      }
    } catch {
      setError("The voice loaded, but the greeting could not be spoken.");
    }
    await startListening({
      onLevel: (value) => {
        if (levelPaint.current) return;
        levelPaint.current = true;
        requestAnimationFrame(() => {
          levelPaint.current = false;
          setLevel(value);
        });
      },
      onSpeech: (audio) => {
        void heard(audio);
      },
    });
    setPhase("listening");
  }

  async function heard(audio: Float32Array) {
    if (phaseRef.current === "thinking" || phaseRef.current === "speaking" || phaseRef.current === "transcribing") return;
    setPhase("transcribing");
    await pauseListening().catch(() => undefined);
    const started = performance.now();
    try {
      const text = await transcribe(audio);
      const sttMs = Math.round(performance.now() - started);
      if (!text) {
        await resumeListening().catch(() => undefined);
        setPhase("listening");
        return;
      }
      await sendTurn(text, "mic", sttMs);
    } catch {
      setError("Speech recognition failed on that clip. Try again, or type the line.");
      await resumeListening().catch(() => undefined);
      setPhase("listening");
    }
  }

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    const text = draft.trim();
    if (!text) return;
    setDraft("");
    setError("");
    try {
      await sendTurn(text, "typed", null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not send that.");
      setPhase(speechReady ? "listening" : "idle");
    }
  }

  async function onSample(text: string) {
    setError("");
    try {
      if (!speechReady) {
        prepareSpeech(setProgress)
          .then(() => setSpeechReady(true))
          .catch(() => setProgress("Speech models are still downloading. The reply will show as text."));
      }
      await sendTurn(text, "sample", null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not send that.");
    }
  }

  async function endCall() {
    stopSpeaking();
    const id = callId.current;
    setPhase("ended");
    await stopListening();
    if (!id) return;
    try {
      const bundle = await request<Bundle>(`/api/conversations/${id}/end`, { method: "POST", body: "{}" });
      if (bundle.eval) setEvaluation(bundle.eval);
      setProfile(bundle.profile);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not end the call.");
    }
  }

  function onOrb() {
    if (phase === "speaking") {
      stopSpeaking();
      return;
    }
    if (phase === "idle") void armVoice().catch((reason) => setError(reason instanceof Error ? reason.message : "Could not start."));
  }

  const live = phase === "listening" || phase === "transcribing" || phase === "thinking" || phase === "speaking";
  const status = statusLine(phase, progress);

  return (
    <main className="page">
      <div className="desk">
        <section className="stage">
          <p className="kicker">Nia · card specialist</p>
          <h1>Talk through a card, out loud.</h1>
          <p className="lede">
            {llm
              ? "Replies use your language model, grounded in the Halcyon card guide."
              : "Replies use the on-device card guide until an LLM API key is set. Speech recognition and the voice stay in this browser."}
          </p>
          <div className="transcript" ref={scroller} aria-live="polite">
            {messages.length === 0 ? (
              <p className="lede">Press Talk and speak after the greeting, or start from a sample line. Headphones keep the microphone from hearing Nia.</p>
            ) : (
              messages.map((message) => (
                <article key={message.id} className={`bubble ${message.role === "user" ? "user" : ""}`}>
                  <p className="who">{message.role === "user" ? "You" : "Nia"}</p>
                  <p>{message.content}</p>
                  {message.role === "assistant" && message.responder ? (
                    <small>{message.responder === "model" ? "Language model" : "Card guide"}</small>
                  ) : null}
                </article>
              ))
            )}
          </div>
          <div className="controls">
            <button className="orb" type="button" data-state={phase === "listening" ? "listening" : phase === "speaking" ? "speaking" : "idle"} onClick={onOrb} disabled={phase === "arming" || phase === "ended"}>
              {orbLabel(phase)}
            </button>
            <div>
              <div className="levels" aria-hidden="true">
                {Array.from({ length: 12 }, (_, index) => (
                  <span key={index} style={{ height: `${6 + level * (10 + ((index * 17) % 24))}px` }} />
                ))}
              </div>
              <p className="status" role="status">{status}</p>
              <div className="row-actions">
                {live ? (
                  <button className="text-button" type="button" onClick={() => void endCall()}>
                    End call
                  </button>
                ) : null}
                {phase === "ended" ? (
                  <button
                    className="text-button"
                    type="button"
                    onClick={() => {
                      callId.current = null;
                      setMessages([]);
                      setCard(null);
                      setProfile(emptyProfile());
                      setEvaluation(null);
                      setPhase("idle");
                      setSpeechReady(false);
                    }}
                  >
                    New call
                  </button>
                ) : null}
              </div>
            </div>
          </div>
          <form className="composer" onSubmit={(event) => void onSubmit(event)}>
            <input
              aria-label="Type a line"
              value={draft}
              onChange={(event) => setDraft(event.target.value)}
              placeholder="Or type a line"
              disabled={phase === "ended" || phase === "thinking"}
            />
            <button type="submit" disabled={phase === "ended" || phase === "thinking"}>
              Send
            </button>
          </form>
          <div className="chips">
            {SAMPLES.map((sample) => (
              <button key={sample} type="button" disabled={phase === "thinking" || phase === "ended" || phase === "arming"} onClick={() => void onSample(sample)}>
                {sample}
              </button>
            ))}
          </div>
          {error ? <p className="error">{error}</p> : null}
          <p className="note">
            Halcyon is a fictional issuer. This is not a credit offer, and approval is never guaranteed. Don't share a Social Security number or a full account number. The first talk downloads Whisper and Kokoro into this browser.
          </p>
        </section>
        <aside className="panel">
          <div>
            <h2>{card?.name ?? "No card yet"}</h2>
            <p className="lede">{card?.tagline ?? "Nia names a card once she knows the spend, the fee preference, or the credit picture."}</p>
            {card ? (
              <ul className="spec">
                <li><span>Annual fee</span><strong>{card.annualFee}</strong></li>
                <li><span>Rewards</span><strong>{card.rewards}</strong></li>
                <li><span>APR</span><strong>{card.apr}</strong></li>
                <li><span>Foreign fee</span><strong>{card.ftf}</strong></li>
                <li><span>Eligibility</span><strong>{card.credit}</strong></li>
              </ul>
            ) : null}
          </div>
          <div>
            <h2>This call</h2>
            <p className="lede">
              {evaluation && evaluation.turns > 0
                ? `${outcomeLabel(evaluation.outcome)} · quality ${Math.round(evaluation.quality_score)}`
                : "The score appears after the first reply."}
            </p>
          </div>
          <div>
            <h2>Customer</h2>
            <dl>
              {PROFILE_FIELDS.map(([key, label]) => (
                <FragmentRow key={key} label={label} value={profile[key]} />
              ))}
            </dl>
          </div>
        </aside>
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

function orbLabel(phase: Phase): string {
  if (phase === "arming") return "…";
  if (phase === "listening") return "Live";
  if (phase === "transcribing") return "…";
  if (phase === "thinking") return "…";
  if (phase === "speaking") return "Skip";
  if (phase === "ended") return "Done";
  return "Talk";
}

function statusLine(phase: Phase, progress: string): string {
  if (phase === "arming") return progress || "Loading open-source speech models";
  if (phase === "listening") return "Listening. Pause when you finish a thought.";
  if (phase === "transcribing") return "Transcribing with Whisper.";
  if (phase === "thinking") return "Checking the card guide.";
  if (phase === "speaking") return "Speaking. Skip if you want to jump ahead.";
  if (phase === "ended") return "Call ended. The record is on the Calls desk.";
  return progress || "Talk uses the microphone. Sample lines work without it.";
}

type Created = {
  id: string;
  greeting: string;
  message_id: string;
  profile: Profile;
  eval: EvalView | null;
  llm: boolean;
};

type TurnResult = {
  user_message_id: string;
  assistant_message_id: string;
  say: string;
  responder: "local" | "model";
  recommended_card: CardSummary | null;
  profile: Profile;
  eval: EvalView | null;
  ended: boolean;
};

type Bundle = {
  messages: { id: string; role: string; content: string }[];
  profile: Profile;
  eval: EvalView | null;
};

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, {
    ...init,
    headers: { "content-type": "application/json", ...(init?.headers ?? {}) },
  });
  const payload = (await response.json().catch(() => ({}))) as { error?: string };
  if (!response.ok) throw new Error(payload.error || "Request failed.");
  return payload as T;
}
