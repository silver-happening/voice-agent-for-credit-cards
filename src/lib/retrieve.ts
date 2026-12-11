import { faqEntries, type Faq } from "./catalog";
import { tokenize } from "./text";

export function retrieveFaqs(query: string, limit = 2): { entry: Faq; score: number }[] {
  const tokens = tokenize(query);
  return faqEntries()
    .map((entry) => {
      const tags = new Set(entry.tags);
      let score = 0;
      for (const token of tokens) {
        if (tags.has(token)) score += 2;
        if (entry.question.toLowerCase().includes(token)) score += 1;
      }
      return { entry, score };
    })
    .filter((hit) => hit.score >= 4)
    .sort((a, b) => b.score - a.score)
    .slice(0, limit);
}
