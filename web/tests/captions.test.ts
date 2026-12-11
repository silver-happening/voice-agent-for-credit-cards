import { describe, expect, it } from "vitest";

import {
  captionEventFromBotOutput,
  mergeBotChunk,
  reduceCaptions,
  type CaptionEvent,
  type CaptionLine,
} from "../lib/voice/captions";

function apply(events: CaptionEvent[]): CaptionLine[] {
  let id = 0;
  return events.reduce<CaptionLine[]>(
    (lines, event) =>
      reduceCaptions(lines, event, () => {
        id += 1;
        return String(id);
      }),
    [],
  );
}

describe("reduceCaptions", () => {
  it("keeps the user interim grey line and then finalises it", () => {
    const lines = apply([
      { type: "user", text: "hel", final: false },
      { type: "user", text: "hello", final: false },
      { type: "user", text: "hello there", final: true },
    ]);
    expect(lines).toEqual([
      { id: "1", speaker: "user", text: "hello there", final: true },
    ]);
  });

  it("starts a new user line after a final one", () => {
    const lines = apply([
      { type: "user", text: "hello", final: true },
      { type: "user", text: "again", final: true },
    ]);
    expect(lines.map((line) => line.text)).toEqual(["hello", "again"]);
  });

  it("joins bot speech chunks and replaces them with the transcript", () => {
    const lines = apply([
      { type: "bot-tts", text: "Namaste" },
      { type: "bot-tts", text: "there" },
      { type: "bot-transcript", text: "Namaste there." },
    ]);
    expect(lines).toEqual([
      { id: "1", speaker: "bot", text: "Namaste there.", final: true },
    ]);
  });

  it("replaces an interim bot line when the chunk is the accumulated text", () => {
    expect(mergeBotChunk("Namaste", "Namaste there")).toBe("Namaste there");
    const lines = apply([
      { type: "bot-tts", text: "Namaste" },
      { type: "bot-tts", text: "Namaste there" },
    ]);
    expect(lines[0]).toMatchObject({ text: "Namaste there", final: false });
  });

  it("ignores a repeated final transcript and empty text", () => {
    const lines = apply([
      { type: "bot-transcript", text: "Hello." },
      { type: "bot-transcript", text: "Hello." },
      { type: "user", text: "   ", final: true },
    ]);
    expect(lines).toHaveLength(1);
  });

  it("resets", () => {
    expect(
      apply([{ type: "user", text: "hello", final: true }, { type: "reset" }]),
    ).toEqual([]);
  });

  it("maps bot-output words to interim text and sentences to finals", () => {
    expect(
      captionEventFromBotOutput({ text: "fee", output_type: "word" }),
    ).toEqual({
      type: "bot-tts",
      text: "fee",
    });
    expect(
      captionEventFromBotOutput({
        text: "The fee is ₹499.",
        output_type: "sentence",
      }),
    ).toEqual({ type: "bot-transcript", text: "The fee is ₹499." });
    expect(
      captionEventFromBotOutput({ text: "mhm", output_type: "backchannel" }),
    ).toBeNull();
  });
});
