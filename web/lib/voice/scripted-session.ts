import type { VoiceHandlers } from "./handlers";

/**
 * Drives the call UI through listening and speaking without a voice server.
 * Used only when NEXT_PUBLIC_CALL_TEST_HOOK=1.
 */
export function playScriptedCall(handlers: { current: VoiceHandlers }): {
  stop: () => void;
} {
  const timers: number[] = [];
  const at = (delayMs: number, run: () => void) => {
    timers.push(window.setTimeout(run, delayMs));
  };
  at(40, () =>
    handlers.current.onCaption({ type: "user", text: "Hello", final: false }),
  );
  at(80, () =>
    handlers.current.onCaption({
      type: "user",
      text: "Hello Dhwani",
      final: true,
    }),
  );
  at(120, () => handlers.current.onSignal({ type: "user-stopped-speaking" }));
  at(160, () =>
    handlers.current.onCaption({ type: "bot-tts", text: "Namaste" }),
  );
  at(200, () => handlers.current.onSignal({ type: "bot-started-speaking" }));
  at(240, () =>
    handlers.current.onCaption({
      type: "bot-transcript",
      text: "Namaste, I am Dhwani.",
    }),
  );
  return {
    stop: () => {
      for (const timer of timers) window.clearTimeout(timer);
    },
  };
}
