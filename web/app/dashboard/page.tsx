import type { Metadata } from "next";
import Link from "next/link";
import { Suspense } from "react";

import { AnalyticsBoard } from "@/components/analytics/analytics-board";

export const metadata: Metadata = {
  title: { absolute: "Analytics — Dhwani" },
  description:
    "Finished calls: reply time, whether the figures matched the card, and whether the rules held.",
};

export default function DashboardPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-2xl flex-col gap-6 px-6 py-10">
      <header className="flex flex-col gap-2">
        <h1 className="text-4xl font-semibold tracking-tight">Analytics</h1>
        <p className="leading-relaxed text-muted-foreground">
          Finished calls. Each one shows how long the replies took, whether the
          figures matched the card, and whether the rules held.
        </p>
      </header>
      <p className="text-sm">
        <Link
          className="underline underline-offset-4"
          href="/dashboard/handoffs"
        >
          Handoffs: requests passed on to a person
        </Link>
      </p>
      <p className="text-sm">
        <Link
          className="underline underline-offset-4"
          href="/dashboard/prompts"
        >
          Prompts: edit what Dhwani is told and says
        </Link>
      </p>
      <Suspense fallback={<p>Loading scores…</p>}>
        <AnalyticsBoard />
      </Suspense>
    </main>
  );
}
