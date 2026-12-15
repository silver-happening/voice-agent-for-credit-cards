"use client";

import { Search } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

import { initialOf, phoneLabel, whenLabel } from "@/lib/analytics/labels";
import type { FinishedCall } from "@/lib/analytics/types";

import { CallPills } from "./call-pills";

/** A call matches when the name contains the text, or the number contains the digits. */
export function matchesCall(call: FinishedCall, query: string): boolean {
  const text = query.trim().toLowerCase();
  if (!text) return true;
  if ((call.display_name ?? "").toLowerCase().includes(text)) return true;
  const digits = text.replace(/\D/g, "");
  if (!digits) return false;
  return (call.phone_e164 ?? "").replace(/\D/g, "").includes(digits);
}

export function CallList({ calls }: { calls: FinishedCall[] }) {
  const [query, setQuery] = useState("");

  if (calls.length === 0) {
    return <p className="text-muted-foreground">No finished calls yet.</p>;
  }
  const shown = calls.filter((call) => matchesCall(call, query));

  return (
    <div className="flex flex-col gap-3">
      <label className="flex h-11 items-center gap-2 rounded-full border border-[#e3dfd8] bg-white px-3.5 focus-within:border-[#2a2c33]">
        <Search
          aria-hidden="true"
          className="size-4 flex-none text-[#5b5b63]"
        />
        <input
          type="search"
          aria-label="Search calls by name or number"
          placeholder="Search by name or number"
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          className="min-w-0 flex-1 bg-transparent text-sm outline-none"
        />
        {query.trim() ? (
          <span className="flex-none text-xs text-muted-foreground">
            {shown.length} of {calls.length}
          </span>
        ) : null}
      </label>
      {shown.length === 0 ? (
        <p role="status" className="text-sm text-muted-foreground">
          No call matches that name or number.
        </p>
      ) : null}
      <ul className="flex flex-col gap-3">
        {shown.map((call) => (
          <li key={call.call_id}>
            <Link
              href={`/dashboard/calls?call=${call.call_id}`}
              className="flex flex-col gap-3 rounded-2xl bg-white px-5 py-4 transition-colors hover:bg-[#f3f1ec]"
            >
              <span className="flex items-center gap-3">
                <span
                  aria-hidden
                  className="grid size-9 shrink-0 place-items-center rounded-full bg-[#2a2c33] text-sm font-medium text-white"
                >
                  {initialOf(call.display_name, call.phone_e164)}
                </span>
                <span className="flex min-w-0 flex-1 flex-col">
                  <span className="truncate font-medium">
                    {call.display_name ?? phoneLabel(call.phone_e164)}
                  </span>
                  {call.display_name ? (
                    <span className="truncate text-xs text-muted-foreground">
                      {phoneLabel(call.phone_e164)}
                    </span>
                  ) : null}
                </span>
                <span className="shrink-0 text-xs text-muted-foreground">
                  {whenLabel(call.started_at)}
                </span>
              </span>
              <CallPills call={call} />
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
