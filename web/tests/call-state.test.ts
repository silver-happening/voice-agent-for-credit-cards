import { describe, expect, it } from "vitest";

import {
  reduceCallPhase,
  type CallPhase,
  type CallSignal,
} from "../lib/voice/call-state";

function run(signals: CallSignal[], start: CallPhase = "idle"): CallPhase {
  return signals.reduce(reduceCallPhase, start);
}

describe("reduceCallPhase", () => {
  it("walks a turn from connecting to speaking and back to listening", () => {
    expect(
      run([
        { type: "start" },
        { type: "ready" },
        { type: "user-started-speaking" },
        { type: "user-stopped-speaking" },
        { type: "bot-llm-started" },
        { type: "bot-started-speaking" },
        { type: "bot-stopped-speaking" },
      ]),
    ).toBe("listening");
  });

  it("switches to listening when the caller barges in", () => {
    expect(
      run(
        [{ type: "user-started-speaking" }, { type: "bot-interrupted" }],
        "speaking",
      ),
    ).toBe("listening");
  });

  it("accepts bot speech that arrives while the call is still connecting", () => {
    expect(run([{ type: "start" }, { type: "bot-started-speaking" }])).toBe(
      "speaking",
    );
  });

  it("does not let a late ready signal leave the speaking state", () => {
    expect(reduceCallPhase("speaking", { type: "ready" })).toBe("speaking");
  });

  it("ignores speech events before the call starts", () => {
    expect(run([{ type: "bot-started-speaking" }])).toBe("idle");
  });

  it("ends the call and can start again", () => {
    expect(run([{ type: "start" }, { type: "ready" }, { type: "ended" }])).toBe(
      "ended",
    );
    expect(reduceCallPhase("ended", { type: "start" })).toBe("connecting");
    expect(reduceCallPhase("idle", { type: "ended" })).toBe("idle");
  });

  it("enters error from a live call and reset returns to idle", () => {
    expect(reduceCallPhase("listening", { type: "error" })).toBe("error");
    expect(reduceCallPhase("error", { type: "reset" })).toBe("idle");
    expect(reduceCallPhase("error", { type: "start" })).toBe("connecting");
    expect(reduceCallPhase("error", { type: "ended" })).toBe("error");
  });
});
