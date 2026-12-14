import { describe, expect, it } from "vitest";

import { failureMessage } from "../lib/voice/messages";
import {
  iceListHasTurn,
  isLocalCallHost,
  mediaPathGaveUp,
} from "../lib/voice/media-path";
import { readVoiceUnavailable } from "../lib/voice/offer";

describe("media path", () => {
  it("keeps waiting while ICE is still checking", () => {
    expect(mediaPathGaveUp("checking", 1_000)).toBe(false);
    expect(mediaPathGaveUp("new", 19_000)).toBe(false);
    expect(mediaPathGaveUp("connected", 30_000)).toBe(false);
    expect(mediaPathGaveUp("completed", 30_000)).toBe(false);
  });

  it("gives up when the check fails or sits on checking", () => {
    expect(mediaPathGaveUp("failed", 0)).toBe(true);
    expect(mediaPathGaveUp("disconnected", 0)).toBe(true);
    expect(mediaPathGaveUp("closed", 0)).toBe(true);
    expect(mediaPathGaveUp("checking", 20_000)).toBe(true);
    expect(mediaPathGaveUp(null, 20_000)).toBe(true);
  });

  it("recognises a local page and a TURN server", () => {
    expect(isLocalCallHost("localhost")).toBe(true);
    expect(isLocalCallHost("127.0.0.1")).toBe(true);
    expect(isLocalCallHost("preview.example")).toBe(false);
    expect(iceListHasTurn([{ urls: "stun:stun.l.google.com:19302" }])).toBe(
      false,
    );
    expect(
      iceListHasTurn([{ urls: ["stun:example", "turn:turn.example:3478"] }]),
    ).toBe(true);
    expect(readVoiceUnavailable({ error: "voice_unconfigured" })).toBe(true);
    expect(readVoiceUnavailable({ error: "invalid_sdp" })).toBe(false);
  });

  it("words connection failures without developer commands", () => {
    const messages = [
      failureMessage({ kind: "voice_unconfigured" }),
      failureMessage({ kind: "media_path", local: false, turn: false }),
      failureMessage({ kind: "media_path", local: false, turn: true }),
      failureMessage({ kind: "media_path", local: true, turn: false }),
    ];
    for (const message of messages) {
      expect(message).not.toMatch(/make dev|localhost:3000|SARVAM_API_KEY/);
    }
    expect(messages[1]).toMatch(/network/);
    expect(messages[3]).toMatch(/Reload the page/);
  });
});
