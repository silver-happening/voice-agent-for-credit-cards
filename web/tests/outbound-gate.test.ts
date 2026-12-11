import { describe, expect, it } from "vitest";

import {
  OUTBOUND_DND_REASON,
  OUTBOUND_HOURS_REASON,
  kolkataMinutes,
  outboundBlock,
} from "../lib/voice/outbound-gate";

describe("outboundBlock", () => {
  it("reads India time", () => {
    expect(kolkataMinutes(new Date("2026-12-11T04:30:00.000Z"))).toBe(10 * 60);
    expect(kolkataMinutes(new Date("2026-12-11T13:30:00.000Z"))).toBe(19 * 60);
  });

  it("allows a non-outbound record at any hour", () => {
    expect(
      outboundBlock(
        { source: "existing_customer", dnd_banking: true },
        new Date("2026-12-11T03:00:00.000Z"),
      ),
    ).toEqual({ blocked: false });
  });

  it("blocks outbound before 10:00 and from 19:00 IST", () => {
    expect(
      outboundBlock(
        { source: "outbound_campaign" },
        new Date("2026-12-11T04:29:00.000Z"),
      ),
    ).toEqual({ blocked: true, reason: OUTBOUND_HOURS_REASON });
    expect(
      outboundBlock(
        { source: "outbound_campaign" },
        new Date("2026-12-11T04:30:00.000Z"),
      ),
    ).toEqual({ blocked: false });
    expect(
      outboundBlock(
        { source: "outbound_campaign" },
        new Date("2026-12-11T13:29:00.000Z"),
      ),
    ).toEqual({ blocked: false });
    expect(
      outboundBlock(
        { source: "outbound_campaign" },
        new Date("2026-12-11T13:30:00.000Z"),
      ),
    ).toEqual({ blocked: true, reason: OUTBOUND_HOURS_REASON });
  });

  it("blocks outbound when banking Do Not Disturb is set", () => {
    expect(
      outboundBlock(
        { source: "outbound_campaign", dnd_banking: true },
        new Date("2026-12-11T08:00:00.000Z"),
      ),
    ).toEqual({ blocked: true, reason: OUTBOUND_DND_REASON });
  });
});
