import type { Metadata } from "next";
import { Suspense } from "react";

import { HandoffQueue } from "@/components/analytics/handoff-queue";

export const metadata: Metadata = {
  title: { absolute: "Handoffs — Dhwani" },
  description: "Requests the agent passed on to a person.",
};

export default function HandoffsPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-6 px-6 py-10">
      <header className="flex flex-col gap-2">
        <h1 className="text-4xl font-semibold tracking-tight">Handoffs</h1>
        <p className="leading-relaxed text-muted-foreground">
          Requests the agent could not finish on the call: applications,
          callbacks, limit reviews, service requests and complaints. Nothing
          here is sent to HDFC Bank.
        </p>
      </header>
      <Suspense fallback={<p>Loading handoffs…</p>}>
        <HandoffQueue />
      </Suspense>
    </main>
  );
}
