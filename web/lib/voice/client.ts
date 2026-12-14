import type { PipecatClient } from "@pipecat-ai/client-js";

import type { VoiceHandlers } from "./handlers";
import {
  CallStartError,
  failureFromUnknown,
  isMicDenied,
  isNoMicrophone,
  readServiceError,
  type CallFailure,
} from "./messages";
import { iceListHasTurn, isLocalCallHost, mediaPathGaveUp } from "./media-path";
import {
  apiBase,
  browserClientInfo,
  offerRequestData,
  readIceServers,
  readOfferLimit,
  readVoiceUnavailable,
  shapeOfferBody,
} from "./offer";
import {
  clearBotAudioTrack,
  notePlaybackTrack,
  watchPeerAudio,
} from "./bot-audio";
import { captionEventFromBotOutput } from "./captions";
import { readServerMessage, recordingDeclined } from "./server-message";

export const MIC_CONSTRAINTS: MediaTrackConstraints = {
  echoCancellation: true,
  noiseSuppression: true,
  autoGainControl: true,
};

export type VoiceSession = {
  client: PipecatClient | null;
  callId: string | null;
  stop: () => Promise<void>;
};

type OfferCapture = {
  callId: string | null;
  failure: CallFailure | null;
};

type IcePeer = {
  pc: RTCPeerConnection | null;
};

function mediaPathFailure(servers: RTCIceServer[]): CallFailure {
  const host = typeof window === "undefined" ? "" : window.location.hostname;
  return {
    kind: "media_path",
    local: isLocalCallHost(host),
    turn: iceListHasTurn(servers),
  };
}

function watchMediaPath(peer: IcePeer, failure: CallFailure) {
  let ice: string | null = null;
  const started = Date.now();
  let rejectPromise: (error: CallStartError) => void = () => undefined;
  const promise = new Promise<never>((_, reject) => {
    rejectPromise = reject;
  });
  void promise.catch(() => undefined);
  let listened: RTCPeerConnection | null = null;
  let onIce: (() => void) | null = null;

  const sample = () => peer.pc?.iceConnectionState ?? ice;

  const consider = () => {
    ice = sample();
    if (mediaPathGaveUp(ice, Date.now() - started)) {
      rejectPromise(new CallStartError(failure));
    }
  };

  const arm = (pc: RTCPeerConnection) => {
    if (listened === pc) return;
    if (listened && onIce) {
      listened.removeEventListener("iceconnectionstatechange", onIce);
    }
    listened = pc;
    onIce = () => consider();
    pc.addEventListener("iceconnectionstatechange", onIce);
  };

  const timer = setInterval(() => {
    if (peer.pc) arm(peer.pc);
    consider();
  }, 250);

  return {
    promise,
    gaveUp: () => mediaPathGaveUp(sample(), Date.now() - started),
    stop: () => {
      clearInterval(timer);
      if (listened && onIce) {
        listened.removeEventListener("iceconnectionstatechange", onIce);
      }
    },
  };
}

/**
 * Load the voice libraries while the page is idle, so pressing Start does not wait
 * for them. In development the first load compiles them and can take several seconds.
 */
export function preloadVoiceClient(): void {
  void import("@pipecat-ai/client-js").catch(() => undefined);
  void import("@pipecat-ai/small-webrtc-transport").catch(() => undefined);
}

export async function requestMicrophone(): Promise<void> {
  if (!navigator.mediaDevices?.getUserMedia) {
    throw new CallStartError({ kind: "no_microphone" });
  }
  let stream: MediaStream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: MIC_CONSTRAINTS,
      video: false,
    });
  } catch (error) {
    if (isMicDenied(error)) throw new CallStartError({ kind: "mic_denied" });
    if (isNoMicrophone(error))
      throw new CallStartError({ kind: "no_microphone" });
    throw new CallStartError({ kind: "mic_denied" });
  }
  for (const track of stream.getTracks()) track.stop();
}

export async function startVoiceCall(input: {
  handlers: { current: VoiceHandlers };
  visitorId: string;
  phoneE164: string;
  personaId?: string;
}): Promise<VoiceSession> {
  await requestMicrophone();
  if (process.env.NEXT_PUBLIC_CALL_TEST_HOOK === "1") {
    const { playScriptedCall } = await import("./scripted-session");
    const scripted = playScriptedCall(input.handlers);
    return {
      client: null,
      callId: null,
      stop: async () => {
        scripted.stop();
      },
    };
  }

  clearBotAudioTrack();
  const { PipecatClient } = await import("@pipecat-ai/client-js");
  const { SmallWebRTCTransport } =
    await import("@pipecat-ai/small-webrtc-transport");
  const transport = new SmallWebRTCTransport();
  // `pc` is on the transport instance. The published types leave it off.
  const peer = transport as unknown as IcePeer;
  const client = new PipecatClient({
    transport,
    enableMic: true,
    enableCam: false,
    callbacks: bindCallbacks(input.handlers),
  });

  let media: ReturnType<typeof watchMediaPath> | null = null;
  let pathFailure: CallFailure = {
    kind: "media_path",
    local: false,
    turn: false,
  };
  try {
    const iceServers = await fetchIceServers();
    transport.iceServers = iceServers;
    pathFailure = mediaPathFailure(iceServers);
    const mediaWatch = watchMediaPath(peer, pathFailure);
    media = mediaWatch;
    const capture: OfferCapture = { callId: null, failure: null };
    await withOfferShaping(capture, () =>
      Promise.race([
        client.connect({
          webrtcRequestParams: {
            endpoint: `${apiBase()}/api/offer`,
            requestData: offerRequestData({
              visitorId: input.visitorId,
              phoneE164: input.phoneE164,
              personaId: input.personaId,
              client: browserClientInfo(),
            }),
          },
          iceConfig: { iceServers },
        }),
        mediaWatch.promise,
      ]),
    );
    if (capture.failure) {
      await client.disconnect().catch(() => undefined);
      throw new CallStartError(capture.failure);
    }
    const stopAudioWatch = watchPeerAudio(transport);
    return {
      client,
      callId: capture.callId,
      stop: async () => {
        stopAudioWatch();
        // Mute first so the mic is off even if the disconnect is slow or fails.
        try {
          client.enableMic(false);
        } catch {
          // The client may already be torn down.
        }
        await client.disconnect().catch(() => undefined);
      },
    };
  } catch (error) {
    await client.disconnect().catch(() => undefined);
    if (error instanceof CallStartError) throw error;
    if (media?.gaveUp()) throw new CallStartError(pathFailure);
    const failure = failureFromUnknown(error, null);
    throw new CallStartError(failure);
  } finally {
    media?.stop();
  }
}

export async function postClientMetric(
  callId: string,
  turnIndex: number,
  clientV2vMs: number,
): Promise<void> {
  try {
    await fetch(`${apiBase()}/api/calls/${callId}/client-metrics`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        turn_index: turnIndex,
        client_v2v_ms: clientV2vMs,
      }),
    });
  } catch {
    // A missed latency sample should not end the call.
  }
}

async function fetchIceServers(): Promise<RTCIceServer[]> {
  let response: Response;
  try {
    response = await fetch(`${apiBase()}/api/ice-servers`);
  } catch {
    throw new CallStartError({ kind: "unreachable" });
  }
  if (!response.ok) throw new CallStartError({ kind: "unreachable" });
  let body: unknown;
  try {
    body = await response.json();
  } catch {
    throw new CallStartError({ kind: "unreachable" });
  }
  const servers = readIceServers(body);
  if (!servers) throw new CallStartError({ kind: "unreachable" });
  return servers;
}

async function withOfferShaping(
  capture: OfferCapture,
  run: () => Promise<unknown>,
): Promise<void> {
  const original = globalThis.fetch.bind(globalThis);
  globalThis.fetch = async (input: RequestInfo | URL, init?: RequestInit) => {
    const shaped = await shapeOfferInit(input, init);
    const response = await original(shaped.input, shaped.init);
    await noteOfferResponse(shaped, response, capture);
    return response;
  };
  try {
    await run();
  } catch (error) {
    if (capture.failure) throw new CallStartError(capture.failure);
    throw error;
  } finally {
    globalThis.fetch = original;
  }
}

async function shapeOfferInit(
  input: RequestInfo | URL,
  init?: RequestInit,
): Promise<{ input: RequestInfo | URL; init?: RequestInit }> {
  const request = input instanceof Request ? input : null;
  const method = (init?.method ?? request?.method ?? "GET").toUpperCase();
  const url = requestUrl(input);
  if (method !== "POST" || !isOfferUrl(url)) return { input, init };

  let rawBody: string | null = null;
  if (typeof init?.body === "string") rawBody = init.body;
  else if (request) rawBody = await request.clone().text();
  if (!rawBody) return { input, init };

  let shaped: Record<string, unknown>;
  try {
    shaped = shapeOfferBody(JSON.parse(rawBody));
  } catch {
    return { input, init };
  }
  const body = JSON.stringify(shaped);
  if (request) {
    return { input: new Request(request, { body }), init: undefined };
  }
  return { input, init: { ...init, body } };
}

async function noteOfferResponse(
  shaped: { input: RequestInfo | URL; init?: RequestInit },
  response: Response,
  capture: OfferCapture,
): Promise<void> {
  const method = (
    shaped.init?.method ??
    (shaped.input instanceof Request ? shaped.input.method : "GET")
  ).toUpperCase();
  if (method !== "POST" || !isOfferUrl(requestUrl(shaped.input))) return;
  if (response.status === 429) {
    const body = await response
      .clone()
      .json()
      .catch(() => null);
    capture.failure = { kind: readOfferLimit(body) ?? "capacity" };
    return;
  }
  if (!response.ok) {
    const body = await response
      .clone()
      .json()
      .catch(() => null);
    if (readVoiceUnavailable(body)) {
      capture.failure = { kind: "voice_unconfigured" };
      return;
    }
    const limit = readOfferLimit(body);
    if (limit) {
      capture.failure = { kind: limit };
      return;
    }
    capture.failure = { kind: "unreachable" };
    return;
  }
  const body = await response
    .clone()
    .json()
    .catch(() => null);
  if (body && typeof body === "object" && "call_id" in body) {
    const callId = (body as { call_id?: unknown }).call_id;
    if (typeof callId === "string") capture.callId = callId;
  }
}

function isOfferUrl(url: string): boolean {
  try {
    return new URL(url, "http://localhost").pathname.endsWith("/api/offer");
  } catch {
    return url.includes("/api/offer");
  }
}

function requestUrl(input: RequestInfo | URL): string {
  if (typeof input === "string") return input;
  if (input instanceof URL) return input.toString();
  return input.url;
}

function bindCallbacks(handlers: { current: VoiceHandlers }) {
  let sawUserInput = false;
  let sawBotOutput = false;
  return {
    onBotReady: () => handlers.current.onSignal({ type: "ready" }),
    onDisconnected: () => {
      clearBotAudioTrack();
      handlers.current.onSignal({ type: "ended" });
    },
    onBotDisconnected: () => {
      clearBotAudioTrack();
      handlers.current.onSignal({ type: "ended" });
    },
    onTrackStarted: (
      track: MediaStreamTrack,
      participant?: { local?: boolean },
    ) => {
      notePlaybackTrack(track, participant);
    },
    onError: (event: unknown) => {
      const parsed = readServiceError(event);
      if (!parsed.fatal) return;
      handlers.current.onSignal({
        type: "error",
        detail: parsed.message || undefined,
      });
    },
    onUserStartedSpeaking: () =>
      handlers.current.onSignal({ type: "user-started-speaking" }),
    onUserStoppedSpeaking: () =>
      handlers.current.onSignal({ type: "user-stopped-speaking" }),
    onBotStartedSpeaking: () =>
      handlers.current.onSignal({ type: "bot-started-speaking" }),
    onBotStoppedSpeaking: () =>
      handlers.current.onSignal({ type: "bot-stopped-speaking" }),
    onBotInterrupted: () =>
      handlers.current.onSignal({ type: "bot-interrupted" }),
    onBotLlmStarted: () =>
      handlers.current.onSignal({ type: "bot-llm-started" }),
    onClientUserAudioLevel: (level: number) => handlers.current.onLevel(level),
    onUserInput: (data: {
      text?: string;
      final?: boolean;
      input_type?: string;
    }) => {
      if (data.input_type === "backchannel") return;
      sawUserInput = true;
      handlers.current.onCaption({
        type: "user",
        text: data.text ?? "",
        final: data.final !== false,
      });
    },
    onUserTranscript: (data: { text?: string; final?: boolean }) => {
      if (sawUserInput) return;
      handlers.current.onCaption({
        type: "user",
        text: data.text ?? "",
        final: Boolean(data.final),
      });
    },
    onBotOutput: (data: { text?: string; output_type?: string }) => {
      sawBotOutput = true;
      const event = captionEventFromBotOutput(data);
      if (event && event.type !== "reset") handlers.current.onCaption(event);
    },
    onBotTtsText: (data: { text?: string }) => {
      if (sawBotOutput) return;
      handlers.current.onCaption({ type: "bot-tts", text: data.text ?? "" });
    },
    onBotTranscript: (data: { text?: string }) => {
      if (sawBotOutput) return;
      handlers.current.onCaption({
        type: "bot-transcript",
        text: data.text ?? "",
      });
    },
    onServerMessage: (data: unknown) => {
      const message = readServerMessage(data);
      if (message) handlers.current.onServer(message);
    },
    onLLMFunctionCallInProgress: (data: {
      function_name?: string;
      arguments?: Record<string, unknown>;
    }) => {
      if (recordingDeclined(data)) handlers.current.onRecordingDeclined();
    },
  };
}
