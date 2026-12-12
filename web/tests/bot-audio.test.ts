import { afterEach, describe, expect, it } from "vitest";

import {
  clearBotAudioTrack,
  notePlaybackTrack,
  subscribeBotAudio,
} from "../lib/voice/bot-audio";

function track(id: string, kind = "audio"): MediaStreamTrack {
  return { id, kind, readyState: "live" } as MediaStreamTrack;
}

describe("bot audio playback", () => {
  afterEach(() => {
    clearBotAudioTrack();
  });

  it("keeps a remote audio track for a subscriber that arrives later", () => {
    const heard: string[] = [];
    notePlaybackTrack(track("bot-1"));

    const stop = subscribeBotAudio((next) => {
      heard.push(next.id);
    });

    expect(heard).toEqual(["bot-1"]);
    stop();
  });

  it("ignores the local microphone", () => {
    const heard: string[] = [];
    notePlaybackTrack(track("mic-1"), { local: true });
    subscribeBotAudio((next) => {
      heard.push(next.id);
    });
    expect(heard).toEqual([]);
  });

  it("plays a track that arrives after the subscriber", () => {
    const heard: string[] = [];
    subscribeBotAudio((next) => {
      heard.push(next.id);
    });
    notePlaybackTrack(track("bot-2"));
    expect(heard).toEqual(["bot-2"]);
  });

  it("does not replay a track after the call clears it", () => {
    notePlaybackTrack(track("bot-3"));
    clearBotAudioTrack();
    const heard: string[] = [];
    subscribeBotAudio((next) => {
      heard.push(next.id);
    });
    expect(heard).toEqual([]);
  });

  it("does not replay a track that has already ended", () => {
    const ended = track("bot-4");
    Object.assign(ended, { readyState: "ended" });
    notePlaybackTrack(ended);
    const heard: string[] = [];
    subscribeBotAudio((next) => {
      heard.push(next.id);
    });
    expect(heard).toEqual([]);
  });
});
