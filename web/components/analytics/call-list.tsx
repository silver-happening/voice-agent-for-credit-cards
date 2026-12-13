import Link from "next/link";

import {
  figuresLabel,
  outcomeLabel,
  phoneLabel,
  replyLabel,
  rulesLabel,
  whenLabel,
} from "@/lib/analytics/labels";
import type { FinishedCall } from "@/lib/analytics/types";

export function CallList({ calls }: { calls: FinishedCall[] }) {
  if (calls.length === 0) {
    return <p className="text-muted-foreground">No finished calls yet.</p>;
  }

  return (
    <div className="flex flex-col gap-6">
      <ul className="flex flex-col gap-3">
        {calls.map((call) => (
          <li key={call.call_id}>
            <Link
              href={`/dashboard/calls?call=${call.call_id}`}
              className="flex flex-col gap-1 rounded-2xl bg-white px-5 py-4 transition-colors hover:bg-[#f3f1ec]"
            >
              <span className="font-medium">
                {call.display_name ? `${call.display_name} · ` : ""}
                {phoneLabel(call.phone_e164)}
              </span>
              <span className="text-sm text-muted-foreground">
                {whenLabel(call.started_at)} · {outcomeLabel(call.outcome)}
              </span>
              <span className="text-sm">{replyLabel(call.reply)}</span>
              <span className="text-sm">{figuresLabel(call.figures)}</span>
              <span className="text-sm">{rulesLabel(call.rules_held)}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
