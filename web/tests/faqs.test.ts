import { readdirSync, readFileSync } from "node:fs";
import path from "node:path";

import { describe, expect, it } from "vitest";

import { FAQS } from "../components/shell/faqs";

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
});
