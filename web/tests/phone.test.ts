import { describe, expect, it } from "vitest";

import { indianMobileE164 } from "../lib/voice/phone";

describe("Indian mobile numbers", () => {
  it("accepts a 10-digit mobile and common prefixes", () => {
    expect(indianMobileE164("98765 43210")).toBe("+919876543210");
    expect(indianMobileE164("09876543210")).toBe("+919876543210");
    expect(indianMobileE164("+91 98765 43210")).toBe("+919876543210");
  });

  it("rejects landlines, short input, and empty text", () => {
    expect(indianMobileE164("1234567890")).toBeNull();
    expect(indianMobileE164("98765")).toBeNull();
    expect(indianMobileE164("")).toBeNull();
  });
});
