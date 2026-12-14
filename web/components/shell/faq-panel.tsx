"use client";

import { ArrowLeft, ChevronRight, Search } from "lucide-react";
import { useState } from "react";

import { FAQ_GROUPS, FAQS } from "./faqs";

/**
 * FAQs as their own page inside the sidebar: a searchable list, then one
 * answer at a time. Read-only. The Back button returns to the main menu.
 */
export function FaqPanel({ onBack }: { onBack: () => void }) {
  const [openId, setOpenId] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const open = FAQS.find((faq) => faq.id === openId) ?? null;
  const needle = query.trim().toLowerCase();

  const groups = FAQ_GROUPS.map((group) => ({
    ...group,
    items: needle
      ? group.items.filter(
          (faq) =>
            faq.question.toLowerCase().includes(needle) ||
            faq.answer.toLowerCase().includes(needle),
        )
      : group.items,
  })).filter((group) => group.items.length > 0);

  return (
    <section
      aria-label="FAQs"
      className="rise-in flex min-h-0 flex-1 flex-col gap-3"
    >
      <button
        type="button"
        onClick={open ? () => setOpenId(null) : onBack}
        className="flex h-10 w-fit items-center gap-2 rounded-full px-3 text-sm font-medium hover:bg-[#f1eee9]"
      >
        <ArrowLeft aria-hidden="true" className="size-4" />
        {open ? "All FAQs" : "Back"}
      </button>

      {open ? (
        <article className="flex min-h-0 flex-1 flex-col gap-3 overflow-y-auto px-1.5 pb-4">
          <h2 className="font-display text-[28px] leading-tight">
            {open.question}
          </h2>
          <p className="text-[15px] leading-relaxed text-[#2d2d35]">
            {open.answer}
          </p>
        </article>
      ) : (
        <>
          <div className="px-1.5">
            <h2 className="font-display text-[32px] leading-none">FAQs</h2>
            <p className="mt-1.5 text-xs text-[#5b5b63]">
              {FAQS.length} questions Dhwani answers about HDFC credit cards
            </p>
          </div>
          <label className="mx-1.5 flex h-11 items-center gap-2 rounded-full border border-[#e3dfd8] bg-white px-3.5 focus-within:border-[#2a2c33]">
            <Search
              aria-hidden="true"
              className="size-4 flex-none text-[#5b5b63]"
            />
            <input
              type="search"
              aria-label="Search FAQs"
              placeholder="Search"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
              className="min-w-0 flex-1 bg-transparent text-sm outline-none"
            />
          </label>
          <div className="flex min-h-0 flex-1 flex-col gap-4 overflow-y-auto px-1.5 pb-4">
            {groups.length === 0 ? (
              <p className="text-sm text-[#5b5b63]">
                No FAQ matches that. Try a different word.
              </p>
            ) : null}
            {groups.map((group) => (
              <div key={group.title} className="flex flex-col gap-1">
                <h3 className="px-2 text-xs font-medium tracking-wide text-[#5b5b63] uppercase">
                  {group.title}
                </h3>
                {group.items.map((faq) => (
                  <button
                    key={faq.id}
                    type="button"
                    onClick={() => setOpenId(faq.id)}
                    className="flex min-h-11 items-center justify-between gap-2 rounded-2xl px-3 py-2 text-left text-sm hover:bg-[#f1eee9]"
                  >
                    <span>{faq.question}</span>
                    <ChevronRight
                      aria-hidden="true"
                      className="size-4 flex-none text-[#8a8a92]"
                    />
                  </button>
                ))}
              </div>
            ))}
          </div>
        </>
      )}
    </section>
  );
}
