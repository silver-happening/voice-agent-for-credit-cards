import { describe, expect, it } from "vitest";

import { failureMessage, readServiceError } from "../lib/voice/messages";
import {
  offerRequestData,
  readIceServers,
  readOfferLimit,
  resolveApiBase,
  shapeOfferBody,
} from "../lib/voice/offer";

describe("offer body", () => {
  it("flattens caller fields onto the session contract and drops tester fields", () => {
    expect(
      shapeOfferBody({
        sdp: "v=0",
        type: "offer",
        pc_id: null,
        restart_pc: false,
        requestData: {
          visitor_id: "visitor-1",
          phone_e164: "+919876543210",
          persona_id: "online-shopper",
          client: { ua: "TestBrowser", tz: "Asia/Kolkata" },
          blurb: "do not send",
          asked_live: "do not send",
          expected_outcome: "lead",
          expected_top_card_id: "hdfc-millennia",
        },
      }),
    ).toEqual({
      sdp: "v=0",
      type: "offer",
      visitor_id: "visitor-1",
      phone_e164: "+919876543210",
      persona_id: "online-shopper",
      client: { ua: "TestBrowser", tz: "Asia/Kolkata" },
    });
  });

  it("keeps pc_id when the transport is reconnecting and omits an empty persona", () => {
    expect(
      shapeOfferBody({
        sdp: "v=0",
        type: "offer",
        pc_id: "pc-1",
        requestData: {
          visitor_id: "visitor-1",
          phone_e164: "+919876543210",
          client: { ua: "ua", tz: "Asia/Kolkata" },
        },
      }),
    ).toEqual({
      sdp: "v=0",
      type: "offer",
      pc_id: "pc-1",
      visitor_id: "visitor-1",
      phone_e164: "+919876543210",
      client: { ua: "ua", tz: "Asia/Kolkata" },
    });
  });

  it("builds request data without a persona for a new visitor", () => {
    expect(
      offerRequestData({
        visitorId: "visitor-1",
        phoneE164: "+919876543210",
        client: { ua: "ua", tz: "Asia/Kolkata" },
      }),
    ).toEqual({
      visitor_id: "visitor-1",
      phone_e164: "+919876543210",
      client: { ua: "ua", tz: "Asia/Kolkata" },
    });
  });

  it("reads ice servers and the 429 reason", () => {
    expect(readIceServers({ ice_servers: [{ urls: "stun:example" }] })).toEqual(
      [{ urls: "stun:example" }],
    );
    expect(readIceServers({})).toBeNull();
    expect(readOfferLimit({ error: "rate_limited" })).toBe("rate_limited");
    expect(readOfferLimit({ error: "capacity" })).toBe("capacity");
    expect(readOfferLimit({ error: "other" })).toBeNull();
    expect(failureMessage({ kind: "rate_limited" })).toMatch(/wait a bit/i);
    expect(failureMessage({ kind: "capacity" })).toMatch(/as many people/i);
    expect(failureMessage({ kind: "mic_denied" })).toMatch(
      /microphone is blocked/i,
    );
    expect(
      readServiceError({
        data: { error: "TTS Error: timeout", fatal: false },
      }),
    ).toEqual({ message: "TTS Error: timeout", fatal: false });
    expect(
      readServiceError({ data: { message: "pipeline failed", fatal: true } }),
    ).toEqual({ message: "pipeline failed", fatal: true });
    expect(readServiceError(undefined)).toEqual({ message: "", fatal: true });
  });

  it("uses the same host for the public link", () => {
    expect(resolveApiBase({ configured: undefined, production: false })).toBe(
      "http://localhost:8000",
    );
    expect(resolveApiBase({ configured: undefined, production: true })).toBe(
      "",
    );
    expect(
      resolveApiBase({
        configured: "https://voice.example/",
        production: true,
      }),
    ).toBe("https://voice.example");
  });
});
