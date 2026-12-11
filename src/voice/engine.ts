"use client";

type Progress = (label: string) => void;
type Transcriber = (audio: Float32Array) => Promise<{ text?: string } | string>;
type Speech = {
  generate: (text: string, options: { voice: string }) => Promise<{ audio: Float32Array; sampling_rate: number }>;
};
type Vad = {
  start: () => Promise<void>;
  pause: () => Promise<void>;
  destroy: () => Promise<void>;
};

let transcriberPromise: Promise<Transcriber> | null = null;
let speechPromise: Promise<Speech> | null = null;
let vad: Vad | null = null;
let audioContext: AudioContext | null = null;
let source: AudioBufferSourceNode | null = null;
let stopFlag = false;
let speaking = false;

export function isSpeaking(): boolean {
  return speaking;
}

export async function primeMicrophone(): Promise<void> {
  const stream = await navigator.mediaDevices.getUserMedia({
    audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true },
  });
  stream.getTracks().forEach((track) => track.stop());
}

export async function prepareSpeech(onProgress: Progress): Promise<void> {
  onProgress("Loading speech recognition");
  await loadTranscriber(onProgress);
  onProgress("Loading the voice");
  await loadSpeech(onProgress);
  onProgress("Speech models ready");
}

export async function transcribe(audio: Float32Array): Promise<string> {
  const clip = audio.length > 16000 * 28 ? audio.slice(audio.length - 16000 * 28) : audio;
  if (clip.length < 16000 * 0.35) return "";
  try {
    const transcriber = await loadTranscriber();
    const output = await transcriber(clip);
    const text = typeof output === "string" ? output : (output.text ?? "");
    return text.trim();
  } catch (error) {
    transcriberPromise = null;
    if ((error instanceof Error ? error.message : "").toLowerCase().includes("matmulnbits")) {
      return transcribeWith(clip, "fp32");
    }
    throw error;
  }
}

export async function speak(text: string): Promise<number> {
  const started = performance.now();
  stopFlag = false;
  speaking = true;
  try {
    const tts = await loadSpeech();
    const context = getContext();
    if (context.state === "suspended") await context.resume();
    for (const sentence of sentences(text).slice(0, 6)) {
      if (stopFlag) break;
      const raw = await tts.generate(sentence, { voice: "af_heart" });
      if (stopFlag) break;
      await play(context, raw.audio, raw.sampling_rate);
    }
    return Math.round(performance.now() - started);
  } finally {
    speaking = false;
  }
}

export function stopSpeaking(): void {
  stopFlag = true;
  speaking = false;
  try {
    source?.stop();
  } catch {
    /* already stopped */
  }
}

export async function startListening(handlers: {
  onSpeech: (audio: Float32Array) => void;
  onLevel: (level: number) => void;
}): Promise<void> {
  const { MicVAD } = await import("@ricky0123/vad-web");
  if (vad) await vad.destroy().catch(() => undefined);
  const created = await MicVAD.new({
    startOnLoad: false,
    baseAssetPath: "/vad/",
    onnxWASMBasePath: "/vad/",
    model: "legacy",
    minSpeechMs: 400,
    redemptionMs: 800,
    preSpeechPadMs: 240,
    positiveSpeechThreshold: 0.5,
    negativeSpeechThreshold: 0.35,
    submitUserSpeechOnPause: false,
    ortConfig: (ort) => {
      ort.env.logLevel = "error";
      ort.env.wasm.numThreads = 1;
    },
    onFrameProcessed: (probabilities: { isSpeech: number }) => handlers.onLevel(probabilities.isSpeech),
    onSpeechEnd: (audio: Float32Array) => {
      if (!speaking) handlers.onSpeech(audio);
    },
  });
  vad = created;
  await created.start();
}

export async function pauseListening(): Promise<void> {
  await vad?.pause();
}

export async function resumeListening(): Promise<void> {
  await vad?.start();
}

export async function stopListening(): Promise<void> {
  stopSpeaking();
  const current = vad;
  vad = null;
  if (current) await current.destroy().catch(() => undefined);
}

async function loadTranscriber(onProgress?: Progress, dtype: "q8" | "fp32" = "q8"): Promise<Transcriber> {
  if (!transcriberPromise || dtype === "fp32") {
    transcriberPromise = (async () => {
      const { pipeline, env } = await import("@huggingface/transformers");
      env.allowLocalModels = false;
      if (env.backends.onnx.wasm) env.backends.onnx.wasm.numThreads = 1;
      const model = await pipeline("automatic-speech-recognition", "Xenova/whisper-tiny.en", {
        dtype,
        device: "wasm",
        progress_callback: (info: { status?: string; progress?: number }) => {
          onProgress?.(progressLabel("speech recognition", info));
        },
      });
      return model as Transcriber;
    })();
  }
  return transcriberPromise;
}

async function transcribeWith(audio: Float32Array, dtype: "fp32"): Promise<string> {
  const transcriber = await loadTranscriber(undefined, dtype);
  const output = await transcriber(audio);
  return (typeof output === "string" ? output : (output.text ?? "")).trim();
}

async function loadSpeech(onProgress?: Progress): Promise<Speech> {
  speechPromise ??= (async () => {
    const { KokoroTTS } = await import("kokoro-js");
    const device = await pickDevice();
    const options = {
      dtype: device === "webgpu" ? "fp16" : "q8",
      device,
      progress_callback: (info: { status?: string; progress?: number }) => {
        onProgress?.(progressLabel("the voice", info));
      },
    } as const;
    try {
      return (await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", options)) as Speech;
    } catch {
      return (await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", {
        dtype: "q8",
        device: "wasm",
      })) as Speech;
    }
  })();
  return speechPromise;
}

async function pickDevice(): Promise<"webgpu" | "wasm"> {
  const gpu = (navigator as Navigator & { gpu?: { requestAdapter: () => Promise<unknown> } }).gpu;
  if (!gpu) return "wasm";
  try {
    const adapter = await gpu.requestAdapter();
    return adapter ? "webgpu" : "wasm";
  } catch {
    return "wasm";
  }
}

function getContext(): AudioContext {
  audioContext ??= new AudioContext();
  return audioContext;
}

function play(context: AudioContext, data: Float32Array, rate: number): Promise<void> {
  return new Promise((resolve) => {
    const copy = new Float32Array(data);
    const buffer = context.createBuffer(1, copy.length, rate);
    buffer.copyToChannel(copy, 0);
    const node = context.createBufferSource();
    source = node;
    node.buffer = buffer;
    node.connect(context.destination);
    node.onended = () => resolve();
    node.start();
  });
}

function progressLabel(what: string, info: { status?: string; progress?: number }): string {
  const pct = typeof info.progress === "number" ? ` ${Math.round(info.progress)}%` : "";
  if (info.status === "progress" || info.status === "download") return `Downloading ${what}${pct}`;
  return `Loading ${what}${pct}`;
}

function sentences(text: string): string[] {
  const parts = text
    .split(/(?<=[.!?])\s+/)
    .map((part) => part.trim())
    .filter(Boolean);
  return parts.length ? parts : [text];
}
