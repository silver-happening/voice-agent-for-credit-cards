"use client";

import { useEffect, useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { bindBotAudioUnlock, subscribeBotAudio } from "@/lib/voice/bot-audio";

export default function LiveAudio() {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [needsTap, setNeedsTap] = useState(false);

  useEffect(() => {
    const element = audioRef.current;
    if (!element) return;
    element.volume = 1;

    const play = () => {
      const pending = element.play();
      if (!element.srcObject) {
        void pending.catch(() => undefined);
        return;
      }
      void pending
        .then(() => setNeedsTap(false))
        .catch((error: unknown) => {
          if (isAbortError(error)) return;
          if (isNotAllowed(error)) {
            setNeedsTap(true);
            return;
          }
          console.warn("Failed to play bot audio", error);
        });
    };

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
    const unbind = bindBotAudioUnlock(play);

    return () => {
      unsubscribe();
      unbind();
    };
  }, []);

  return (
    <>
      <audio ref={audioRef} autoPlay />
      {needsTap ? (
        <div className="fixed inset-x-0 bottom-24 z-50 flex justify-center px-4">
          <Button
            type="button"
            size="lg"
            className="min-h-11"
            onClick={() => {
              const element = audioRef.current;
              if (!element) return;
              void element
                .play()
                .then(() => setNeedsTap(false))
                .catch(() => setNeedsTap(true));
            }}
          >
            Turn on sound
          </Button>
        </div>
      ) : null}
    </>
  );
}

function isAbortError(error: unknown): boolean {
  return namedError(error, "AbortError");
}

function isNotAllowed(error: unknown): boolean {
  return namedError(error, "NotAllowedError");
}

function namedError(error: unknown, name: string): boolean {
  return (
    typeof error === "object" &&
    error !== null &&
    "name" in error &&
    error.name === name
  );
}
