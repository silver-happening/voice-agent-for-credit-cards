import { describe, expect, it } from "vitest";

import { readOrCreateVisitorId, uuidv7 } from "../lib/voice/visitor";
import { DEMO_PERSONAS, demoPersonasEnabled } from "../lib/voice/personas";
import { readServerMessage } from "../lib/voice/server-message";

const ALLOWED = new Set([
  "persona_id",
  "display_name",
  "source",
  "blurb",
  "holds_hdfc_card",
  "offer",
  "open_case",
  "dnd_banking",
]);

describe("demo personas", () => {
  it("bundles the 13 fixtures without tester-only fields", () => {
    expect(DEMO_PERSONAS).toHaveLength(13);
    expect(demoPersonasEnabled("true")).toBe(true);
    expect(demoPersonasEnabled("false")).toBe(false);
    expect(demoPersonasEnabled(undefined)).toBe(false);
    const raw = JSON.stringify(DEMO_PERSONAS);
    expect(raw).not.toMatch(/asked_live|expected_/);
    expect(raw).not.toMatch(/\+91/);
    for (const persona of DEMO_PERSONAS) {
      expect(Object.keys(persona).every((key) => ALLOWED.has(key))).toBe(true);
    }
    expect(
      DEMO_PERSONAS.find((persona) => persona.persona_id === "privacy-no-time"),
    ).toMatchObject({ source: "outbound_campaign", dnd_banking: false });
  });

  it("keeps a visitor id in storage", () => {
    const values = new Map<string, string>();
    const storage = {
      getItem: (key: string) => values.get(key) ?? null,
      setItem: (key: string, value: string) => {
        values.set(key, value);
      },
    };
    const first = readOrCreateVisitorId(storage);
    const second = readOrCreateVisitorId(storage);
    expect(second).toBe(first);
    expect(first.split("-")[2]?.startsWith("7")).toBe(true);
    expect(uuidv7(0)[14]).toBe("7");
  });

  it("reads card focus and ignores unknown server messages", () => {
    expect(
      readServerMessage({
        type: "card_focus",
        card_id: "hdfc-millennia",
        name: "Millennia",
        highlights: ["Cashback"],
      }),
    ).toMatchObject({ type: "card_focus", name: "Millennia" });
    expect(
      readServerMessage({ data: { type: "call_ending", reason: "idle" } }),
    ).toMatchObject({
      type: "call_ending",
    });
    expect(readServerMessage({ type: "recording_consent" })).toBeNull();
  });
});
