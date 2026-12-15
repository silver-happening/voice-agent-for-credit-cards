import { describe, expect, it } from "vitest";

import { readOrCreateVisitorId, uuidv7 } from "../lib/voice/visitor";
import {
  DEMO_PERSONAS,
  demoPersonasEnabled,
  loadPersonas,
} from "../lib/voice/personas";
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
  "phone_e164",
]);

describe("demo personas", () => {
  it("offers only the six chosen caller types, in order", () => {
    expect(DEMO_PERSONAS.map((item) => item.persona_id)).toEqual([
      "retired-low-spend",
      "online-shopper",
      "homemaker",
      "student",
      "business-owner",
      "fee-objection",
    ]);
    expect(demoPersonasEnabled("true")).toBe(true);
    expect(demoPersonasEnabled("false")).toBe(false);
    expect(demoPersonasEnabled(undefined)).toBe(true);
    const raw = JSON.stringify(DEMO_PERSONAS);
    expect(raw).not.toMatch(/asked_live|expected_/);
    expect(raw).not.toMatch(/example\.com/);
    expect(
      DEMO_PERSONAS.every((item) => item.phone_e164?.startsWith("+91")),
    ).toBe(true);
    for (const persona of DEMO_PERSONAS) {
      expect(Object.keys(persona).every((key) => ALLOWED.has(key))).toBe(true);
    }
    expect(
      DEMO_PERSONAS.find((persona) => persona.persona_id === "student"),
    ).toMatchObject({ source: "web_lead", dnd_banking: false });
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

describe("persona list from the server", () => {
  const reply = (body: unknown, ok = true) =>
    (async () => ({ ok, json: async () => body })) as unknown as typeof fetch;

  it("uses the server list when it has one", async () => {
    const one = { ...DEMO_PERSONAS[0], persona_id: "from-server" };
    const list = await loadPersonas(
      "http://api",
      reply({ available: true, personas: [one] }),
    );
    expect(list.map((item) => item.persona_id)).toEqual(["from-server"]);
  });

  it("drops server personas that are not offered", async () => {
    const extra = { ...DEMO_PERSONAS[0], persona_id: "faq-only" };
    const list = await loadPersonas(
      "http://api",
      reply({ available: true, personas: [extra, ...DEMO_PERSONAS] }),
    );
    expect(list.map((item) => item.persona_id)).not.toContain("faq-only");
    expect(list).toHaveLength(6);
  });

  it("falls back to the bundled list", async () => {
    expect(
      await loadPersonas("http://api", reply({ available: false }, true)),
    ).toBe(DEMO_PERSONAS);
    expect(await loadPersonas("http://api", reply({}, false))).toBe(
      DEMO_PERSONAS,
    );
    const broken = (async () => {
      throw new Error("down");
    }) as unknown as typeof fetch;
    expect(await loadPersonas("http://api", broken)).toBe(DEMO_PERSONAS);
  });
});
