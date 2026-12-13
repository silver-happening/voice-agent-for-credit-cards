"use client";

import type { PipecatClient } from "@pipecat-ai/client-js";
import { Phone } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import type { CardFocusMessage } from "@/lib/contracts/ui-server-message";
import { unlockBotAudio } from "@/lib/voice/bot-audio";
import {
  isLivePhase,
  PHASE_LABEL,
  reduceCallPhase,
  type CallPhase,
} from "@/lib/voice/call-state";
import { reduceCaptions, type CaptionLine } from "@/lib/voice/captions";
import {
  preloadVoiceClient,
  startVoiceCall,
  postClientMetric,
} from "@/lib/voice/client";
import type { VoiceHandlers } from "@/lib/voice/handlers";
import {
  CallStartError,
  callbackToast,
  failureFromUnknown,
  failureMessage,
  leadToast,
  type CallFailure,
} from "@/lib/voice/messages";
import { clientV2vMs } from "@/lib/voice/metrics";
import { outboundBlock } from "@/lib/voice/outbound-gate";
import {
  DEMO_PERSONAS,
  findPersona,
  loadPersonas,
  personaType,
  type DemoPersona,
} from "@/lib/voice/personas";
import { apiBase } from "@/lib/voice/offer";
import { indianMobileE164 } from "@/lib/voice/phone";
import { readOrCreateVisitorId } from "@/lib/voice/visitor";

import { CallOrb, orbWords } from "./call-orb";
import { CallToasts } from "./call-toasts";
import { Captions } from "./captions";
import { CardPanel } from "./card-panel";
import LiveAudio from "./live-audio";
import { PersonaFan } from "./persona-fan";
import { RecordingIndicator } from "./recording-indicator";
import { StartDialog } from "./start-dialog";

const CHECKING_WINDOW =
  "Checking whether this outbound call is inside 10:00–19:00 India time.";

export function CallExperience({
  personasEnabled,
  now: fixedNow,
}: {
  personasEnabled: boolean;
  now?: Date;
}) {
  const [phase, setPhase] = useState<CallPhase>("idle");
  const [captions, setCaptions] = useState<CaptionLine[]>([]);
  const [level, setLevel] = useState(0);
  const [muted, setMuted] = useState(false);
  const [failure, setFailure] = useState<CallFailure | null>(null);
  const [personaId, setPersonaId] = useState("");
  const [personas, setPersonas] = useState<DemoPersona[]>(DEMO_PERSONAS);
  const [card, setCard] = useState<CardFocusMessage | null>(null);
  const [toasts, setToasts] = useState<string[]>([]);
  const [stage, setStage] = useState<string | null>(null);
  const [recordingOff, setRecordingOff] = useState(false);
  const [clock, setClock] = useState<Date | null>(fixedNow ?? null);
  const [client, setClient] = useState<PipecatClient | null>(null);
  const [phone, setPhone] = useState("");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [transcriptHidden, setTranscriptHidden] = useState(false);

  const captionId = useRef(0);
  const stopRef = useRef<(() => Promise<void>) | null>(null);
  const endedWhileStarting = useRef(false);
  const callIdRef = useRef<string | null>(null);
  const stoppedAt = useRef<number | null>(null);
  const turnIndex = useRef(0);
  const starting = useRef(false);
  const clientRef = useRef<PipecatClient | null>(null);
  const mutedRef = useRef(false);
  clientRef.current = client;
  mutedRef.current = muted;

  const fixedTime = fixedNow?.getTime();
  useEffect(() => {
    if (fixedTime != null) return;
    setClock(new Date());
    const id = window.setInterval(() => setClock(new Date()), 30_000);
    return () => window.clearInterval(id);
  }, [fixedTime]);

  useEffect(() => {
    if (!personasEnabled) return;
    let cancelled = false;
    void loadPersonas(apiBase()).then((list) => {
      if (!cancelled) setPersonas(list);
    });
    return () => {
      cancelled = true;
    };
  }, [personasEnabled]);

  useEffect(() => {
    preloadVoiceClient();
  }, []);

  const persona =
    personasEnabled && personaId ? findPersona(personaId, personas) : null;
  const block = screenPopBlock(
    personasEnabled ? persona : null,
    fixedNow ?? clock,
  );

  const handlers = useRef<VoiceHandlers>({
    onSignal: () => undefined,
    onCaption: () => undefined,
    onServer: () => undefined,
    onLevel: () => undefined,
    onRecordingDeclined: () => undefined,
  });

  handlers.current = {
    onSignal: (signal) => {
      if (signal.type === "user-stopped-speaking") {
        stoppedAt.current = Date.now();
      }
      if (signal.type === "bot-started-speaking") {
        const stopped = stoppedAt.current;
        stoppedAt.current = null;
        const callId = callIdRef.current;
        if (stopped != null && callId) {
          const elapsed = clientV2vMs(stopped, Date.now());
          if (elapsed != null) {
            const turn = turnIndex.current;
            turnIndex.current += 1;
            void postClientMetric(callId, turn, elapsed);
          }
        }
      }
      if (signal.type === "ended" || signal.type === "error") {
        // End pressed while still connecting: there is no stop handle yet, so
        // start() stops the session itself as soon as it exists.
        if (starting.current) endedWhileStarting.current = true;
        const stop = stopRef.current;
        stopRef.current = null;
        void stop?.();
        setClient(null);
        setLevel(0);
        setMuted(false);
      }
      if (signal.type === "error") {
        setFailure(
          signal.detail
            ? { kind: "service", detail: signal.detail }
            : { kind: "unreachable" },
        );
      }
      setPhase((current) => reduceCallPhase(current, signal));
    },
    onCaption: (event) => {
      setCaptions((lines) =>
        reduceCaptions(lines, event, () => {
          captionId.current += 1;
          return `caption-${captionId.current}`;
        }),
      );
    },
    onServer: (message) => {
      if (message.type === "card_focus") setCard(message);
      if (message.type === "stage") setStage(message.stage);
      if (message.type === "lead_captured") {
        setToasts((current) => [...current, leadToast()]);
      }
      if (message.type === "callback_scheduled") {
        setToasts((current) => [
          ...current,
          callbackToast(message.scheduled_for),
        ]);
      }
      if (message.type === "call_ending") {
        handlers.current.onSignal({ type: "ended" });
      }
    },
    onLevel: (value) => {
      if (!mutedRef.current) setLevel(value);
    },
    onRecordingDeclined: () => setRecordingOff(true),
  };

  const lockedPhone = persona?.phone_e164 ?? null;
  // The field sits after a fixed +91, so a stored number shows its 10 digits.
  const shownPhone = lockedPhone ? lockedPhone.replace(/^\+91/, "") : phone;
  const phoneE164 = indianMobileE164(shownPhone);

  async function start() {
    if (starting.current || block.blocked || isLivePhase(phase)) return;
    if (!phoneE164) return;
    starting.current = true;
    setFailure(null);
    setRecordingOff(false);
    setCard(null);
    setToasts([]);
    setStage(null);
    setLevel(0);
    setMuted(false);
    setCaptions([]);
    setTranscriptHidden(false);
    captionId.current = 0;
    stoppedAt.current = null;
    turnIndex.current = 0;
    callIdRef.current = null;
    endedWhileStarting.current = false;
    setPhase((current) => reduceCallPhase(current, { type: "start" }));
    try {
      const session = await startVoiceCall({
        handlers,
        visitorId: readOrCreateVisitorId(window.localStorage),
        phoneE164,
        personaId: persona?.persona_id,
      });
      if (endedWhileStarting.current) {
        await session.stop().catch(() => undefined);
        return;
      }
      stopRef.current = session.stop;
      callIdRef.current = session.callId;
      setClient(session.client);
      setPhase((current) => reduceCallPhase(current, { type: "ready" }));
    } catch (error) {
      const reason =
        error instanceof CallStartError
          ? error.failure
          : failureFromUnknown(error, null);
      setFailure(reason);
      setPhase((current) => reduceCallPhase(current, { type: "error" }));
      setClient(null);
    } finally {
      starting.current = false;
    }
  }

  function toggleMute() {
    const next = !mutedRef.current;
    setMuted(next);
    setLevel(0);
    clientRef.current?.enableMic(!next);
  }

  const live = isLivePhase(phase);
  const [statusWord, statusHint] = orbWords(phase);
  const transcriptOpen =
    !transcriptHidden && (live || (phase !== "idle" && captions.length > 0));
  const endCall = () => handlers.current.onSignal({ type: "ended" });

  return (
    <div className="relative flex min-h-dvh flex-1">
      <main className="dhwani-glow relative flex min-w-0 flex-1 flex-col">
        <header className="flex min-h-16 items-center justify-end gap-3 px-7 py-4">
          <p role="status" className="sr-only">
            Call status: {PHASE_LABEL[phase]}
          </p>
          {live || recordingOff ? (
            <div className="rounded-full bg-white px-3.5 py-2">
              <RecordingIndicator
                active={live && !recordingOff}
                declined={recordingOff && live}
              />
            </div>
          ) : null}
        </header>
        <section className="flex flex-1 flex-col items-center justify-center gap-7 px-6 pb-28 text-center">
          {live ? (
            <div className="rise-in flex flex-col items-center gap-7">
              <CallOrb phase={phase} level={muted ? 0 : level} />
              <div>
                <p className="font-display text-[40px] leading-tight">
                  {statusWord}
                </p>
                <p className="mt-2 text-[15px] text-[#3d3d45]">
                  {muted ? "You are muted" : statusHint}
                </p>
                {stage ? (
                  <p className="mt-1 text-xs text-[#5b5b63]">
                    Stage: {stage.replaceAll("_", " ")}
                  </p>
                ) : null}
              </div>
              <div className="flex gap-3">
                <button
                  type="button"
                  aria-pressed={muted}
                  disabled={phase === "connecting"}
                  onClick={toggleMute}
                  className="min-h-12 rounded-full bg-white/90 px-7 text-base font-medium transition-transform hover:-translate-y-px disabled:opacity-50"
                >
                  {muted ? "Unmute" : "Mute"}
                </button>
                <button
                  type="button"
                  onClick={endCall}
                  className="min-h-12 rounded-full bg-[#2a2c33] px-7 text-base font-medium text-white transition-transform hover:-translate-y-px"
                >
                  End call
                </button>
              </div>
              <CallToasts messages={toasts} />
            </div>
          ) : (
            <div className="rise-in flex max-w-[620px] flex-col items-center gap-5">
              <h1 className="font-display text-5xl leading-[1.05] tracking-tight sm:text-[68px]">
                Talk to Dhwani
              </h1>
              <p className="max-w-[460px] text-lg leading-relaxed text-[#2d2d35]">
                Ask about HDFC Bank credit cards in Hindi, Hinglish or English.
                Dhwani listens, answers and can pass you to a person.
              </p>
              <button
                type="button"
                onClick={() => setDialogOpen(true)}
                className="start-call mt-4 flex items-center gap-3 rounded-full bg-[#2a2c33] px-[46px] py-[22px] text-[19px] font-medium text-white"
              >
                <Phone aria-hidden="true" className="size-[22px]" />
                Start call
              </button>
              {phase === "ended" ? (
                <p className="text-sm text-[#3d3d45]">Call ended.</p>
              ) : null}
              {failure ? (
                <p role="alert" className="max-w-md text-sm text-[#b3261e]">
                  {failureMessage(failure)}
                </p>
              ) : null}
            </div>
          )}
          {transcriptOpen ? (
            <div className="w-full max-w-md text-left lg:hidden">
              <CardPanel card={card} />
              <Captions lines={captions} />
            </div>
          ) : null}
        </section>
      </main>
      <aside
        aria-label="Transcript"
        aria-hidden={!transcriptOpen}
        className="sticky top-0 hidden h-dvh flex-none overflow-hidden border-l border-[#ece9e4] bg-white transition-[width] duration-500 lg:block"
        style={{ width: transcriptOpen ? 380 : 0 }}
      >
        <div className="flex h-full w-[380px] flex-col">
          <div className="flex items-center justify-between px-[22px] pt-5 pb-3">
            <h2 className="font-display text-3xl">Transcript</h2>
            {live ? (
              <span className="text-xs text-[#5b5b63]">Live</span>
            ) : (
              <button
                type="button"
                onClick={() => setTranscriptHidden(true)}
                className="text-xs text-[#3d3d45] underline underline-offset-4"
              >
                Hide
              </button>
            )}
          </div>
          <div className="flex flex-1 flex-col gap-4 overflow-y-auto px-[22px] pt-2 pb-6">
            <CardPanel card={card} />
            {transcriptOpen ? <Captions lines={captions} /> : null}
          </div>
        </div>
      </aside>
      {personasEnabled ? (
        <PersonaFan
          personas={personas}
          personaId={personaId}
          disabled={live}
          rightOffset={transcriptOpen ? 380 : 0}
          onChange={setPersonaId}
        />
      ) : null}
      {dialogOpen ? (
        <StartDialog
          phone={shownPhone}
          lockedPhone={lockedPhone != null}
          phoneValid={phoneE164 != null}
          callerType={personasEnabled ? personaType(persona) : null}
          persona={persona}
          blockReason={block.reason}
          onPhone={setPhone}
          onClose={() => setDialogOpen(false)}
          onStart={() => {
            setDialogOpen(false);
            unlockBotAudio();
            void start();
          }}
        />
      ) : null}
      <LiveAudio />
    </div>
  );
}

function screenPopBlock(
  persona: DemoPersona | null,
  now: Date | null,
): { blocked: boolean; reason: string | null } {
  if (!persona || persona.source !== "outbound_campaign") {
    return { blocked: false, reason: null };
  }
  if (!now) return { blocked: true, reason: CHECKING_WINDOW };
  const result = outboundBlock(persona, now);
  if (!result.blocked) return { blocked: false, reason: null };
  return { blocked: true, reason: result.reason };
}
