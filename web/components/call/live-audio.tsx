"use client";

import { useEffect, useRef } from "react";

import { subscribeBotAudio } from "@/lib/voice/bot-audio";

export default function LiveAudio() {
  const audioRef = useRef<HTMLAudioElement>(null);

  useEffect(() => {
    const element = audioRef.current;
    if (!element) return;

    const play = () => {
      const pending = element.play();
      if (!element.srcObject) {
        void pending.catch(() => undefined);
        return;
      }
      void pending.catch((error: unknown) => {
        if (isAbortError(error)) return;
        console.warn("Failed to play bot audio", error);
      });
    };
    for (const eventName of ["pointerdown", "keydown"] as const) {
      document.addEventListener(eventName, play, true);
    }

    const unsubscribe = subscribeBotAudio((track) => {
      const existing = element.srcObject;
      const current =
        existing instanceof MediaStream
          ? existing.getAudioTracks()[0]
          : undefined;
      if (current?.id !== track.id) {
        element.srcObject = new MediaStream([track]);
      }
      play();
    });

    return () => {
      unsubscribe();
      for (const eventName of ["pointerdown", "keydown"] as const) {
        document.removeEventListener(eventName, play, true);
      }
    };
  }, []);

  return <audio ref={audioRef} autoPlay />;
}

function isAbortError(error: unknown): boolean {
  return (
    typeof error === "object" &&
    error !== null &&
    "name" in error &&
    error.name === "AbortError"
  );
}
