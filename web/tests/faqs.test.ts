import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { FAQS, HIDDEN_FAQ_SOURCES } from "../components/shell/faqs";

const KB = path.resolve(import.meta.dirname, "../../data/kb/faq");

function knowledgeBase(): Map<string, string> {
  const entries = new Map<string, string>();
  for (const file of readdirSync(KB).filter((name) => name.endsWith(".md"))) {
    const sections = readFileSync(path.join(KB, file), "utf8").split(/^## Q:/m);
    for (const section of sections.slice(1)) {
      const id = /^chunk_id:\s*(\S+)/m.exec(section)?.[1];
      if (id) entries.set(id, section);
    }
  }
  return entries;
}

function fingerprint(section: string): string {
  const flat = section.trim().split(/\s+/).join(" ");
  return createHash("sha256").update(flat).digest("hex").slice(0, 12);
}

function amounts(text: string): string[] {
  return (text.replaceAll(",", "").match(/₹?\d+(?:\.\d+)?%?/g) ?? []).map(
    (value) => value.replace("₹", ""),
  );
}

describe("sidebar FAQs", () => {
  const kb = knowledgeBase();

  it("has 20 FAQs, each from a different knowledge base entry", () => {
    expect(FAQS).toHaveLength(20);
    expect(new Set(FAQS.map((faq) => faq.id)).size).toBe(20);
    expect(new Set(FAQS.map((faq) => faq.source)).size).toBe(20);
  });

  it("answers only from entries Dhwani can search", () => {
    for (const faq of FAQS) {
      expect(kb.has(faq.source), `${faq.id} -> ${faq.source}`).toBe(true);
    }
  });

  it("uses no amount that the knowledge base entry does not state", () => {
    for (const faq of FAQS) {
      const source = amounts(kb.get(faq.source) ?? "");
      for (const value of amounts(faq.answer)) {
        expect(source, `${faq.id}: ${value}`).toContain(value);
      }
    }
  });

  it("notices when a knowledge base entry changes under a rewrite", () => {
    for (const faq of FAQS) {
      const actual = fingerprint(kb.get(faq.source) ?? "");
      expect(
        actual,
        `${faq.id}: ${faq.source} changed. Read it again, update the answer if it no longer matches, then set sourceHash to "${actual}".`,
      ).toBe(faq.sourceHash);
    }
  });

  it("shows or deliberately hides every knowledge base FAQ", () => {
    const shown = new Set(FAQS.map((faq) => faq.source));
    const hidden = new Set(Object.keys(HIDDEN_FAQ_SOURCES));
    for (const id of kb.keys()) {
      expect(
        shown.has(id) || hidden.has(id),
        `${id} is in the knowledge base but neither in the sidebar nor in HIDDEN_FAQ_SOURCES`,
      ).toBe(true);
    }
    for (const id of hidden) {
      expect(
        kb.has(id),
        `HIDDEN_FAQ_SOURCES lists ${id}, which no longer exists`,
      ).toBe(true);
      expect(shown.has(id), `${id} is both shown and hidden`).toBe(false);
    }
    expect(shown.size + hidden.size).toBe(kb.size);
  });
});
