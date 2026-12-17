// Export the sidebar FAQs to data/faq/customer-faqs.json so the server's search_faqs
// tool answers with the same questions and answers the sidebar shows.
//   node scripts/export_faqs.mjs          write the file
//   node scripts/export_faqs.mjs --check  exit 1 when the file is out of date
import { readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const { FAQ_GROUPS } = await import(
  path.join(root, "web/components/shell/faqs.ts")
);
const faqs = FAQ_GROUPS.flatMap((group) =>
  group.items.map((item) => ({
    id: item.id,
    group: group.title,
    source: item.source,
    question: item.question,
    answer: item.answer,
  })),
);
const text = JSON.stringify({ faqs }, null, 2) + "\n";
const target = path.join(root, "data/faq/customer-faqs.json");
if (process.argv.includes("--check")) {
  let current = "";
  try {
    current = readFileSync(target, "utf8");
  } catch {}
  if (current !== text) {
    console.error("data/faq/customer-faqs.json is out of date. Run: node scripts/export_faqs.mjs");
    process.exit(1);
  }
} else {
  writeFileSync(target, text);
  console.log(`wrote ${faqs.length} FAQs to data/faq/customer-faqs.json`);
}
