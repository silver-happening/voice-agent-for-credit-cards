"use client";

import type { PipecatClient } from "@pipecat-ai/client-js";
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
  type DemoPersona,
} from "@/lib/voice/personas";
import { apiBase } from "@/lib/voice/offer";
import { indianMobileE164 } from "@/lib/voice/phone";
import { readOrCreateVisitorId } from "@/lib/voice/visitor";

import { CallControls } from "./call-controls";
import { CallToasts } from "./call-toasts";
import { Captions } from "./captions";
import { CardPanel } from "./card-panel";
import { LevelMeter } from "./level-meter";
import LiveAudio from "./live-audio";
import { PersonaPicker } from "./persona-picker";
import { PrototypeBanner } from "./prototype-banner";
import { RecordingIndicator } from "./recording-indicator";
import { RecordingNotice } from "./recording-notice";
import { SiteMenu } from "./site-menu";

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
  const shownPhone = lockedPhone ?? phone;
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

  return (
    <div className="flex min-h-dvh flex-col">
      <PrototypeBanner />
      <main className="mx-auto flex w-full max-w-lg flex-1 flex-col gap-5 px-4 py-6">
        <header className="flex flex-col gap-2">
          <p className="text-sm font-medium text-muted-foreground">
            HDFC Bank credit cards
          </p>
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h1 className="text-4xl font-semibold tracking-tight">Dhwani</h1>
            <div className="flex items-center gap-2">
              <SiteMenu />
              <RecordingIndicator
                active={live && !recordingOff}
                declined={recordingOff && live}
              />
            </div>
          </div>
          <p role="status">
            <span className="sr-only">Call status: </span>
            {PHASE_LABEL[phase]}
          </p>
          {stage ? (
            <p className="text-sm text-muted-foreground">
              Stage: {stage.replaceAll("_", " ")}
            </p>
          ) : null}
        </header>
        <RecordingNotice />
        {personasEnabled ? (
          <aside
            aria-label="Choose a caller to impersonate"
            className="lg:fixed lg:right-4 lg:bottom-4 lg:z-20 lg:max-h-[85vh] lg:w-96 lg:overflow-y-auto lg:rounded-2xl lg:border lg:bg-background lg:p-4 lg:shadow-lg"
          >
            <PersonaPicker
              personas={personas}
              personaId={personaId}
              persona={persona}
              blockReason={block.reason}
              onChange={setPersonaId}
            />
          </aside>
        ) : null}
        <CallToasts messages={toasts} />
        <CardPanel card={card} />
        <Captions lines={captions} />
        {failure ? (
          <p role="alert" className="text-sm text-destructive">
            {failureMessage(failure)}
          </p>
        ) : null}
      </main>
      <div className="sticky bottom-0 border-t bg-background px-4 py-3 lg:pr-[26rem]">
        <div className="mx-auto flex w-full max-w-lg flex-col gap-3">
          <label
            className="flex flex-col gap-1.5 text-sm font-medium"
            htmlFor="caller-phone"
          >
            Mobile number
            <input
              id="caller-phone"
              name="phone"
              type="tel"
              inputMode="numeric"
              autoComplete="tel"
              required
              placeholder="98765 43210"
              value={shownPhone}
              disabled={live}
              readOnly={lockedPhone != null}
              aria-invalid={shownPhone.length > 0 && phoneE164 == null}
              aria-describedby="caller-phone-hint"
              onChange={(event) => setPhone(event.target.value)}
              className="min-h-11 rounded-lg border bg-background px-3 text-base font-normal read-only:bg-muted read-only:text-muted-foreground"
            />
          </label>
          <p id="caller-phone-hint" className="text-sm text-muted-foreground">
            {lockedPhone
              ? "This number is on the customer's record, so it is filled in."
              : phone.length > 0 && phoneE164 == null
                ? "Enter a 10-digit Indian mobile number."
                : "Dhwani uses this number to recognise you next time."}
          </p>
          <LevelMeter level={muted ? 0 : level} />
          <CallControls
            phase={phase}
            startDisabled={block.blocked || phoneE164 == null}
            startDescribedBy={
              [
                block.blocked ? "start-block-reason" : null,
                phoneE164 == null ? "caller-phone-hint" : null,
              ]
                .filter(Boolean)
                .join(" ") || undefined
            }
            muted={muted}
            onStart={() => {
              unlockBotAudio();
              void start();
            }}
            onEnd={() => handlers.current.onSignal({ type: "ended" })}
            onToggleMute={toggleMute}
          />
        </div>
      </div>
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
