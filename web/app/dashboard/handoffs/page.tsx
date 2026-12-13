import type { Metadata } from "next";
import { Suspense } from "react";

import { PageFrame } from "@/components/shell/page-frame";

import { HandoffQueue } from "@/components/analytics/handoff-queue";

export const metadata: Metadata = {
  title: { absolute: "Handoffs — Dhwani" },
  description: "Requests the agent passed on to a person.",
};

export default function HandoffsPage() {
  return (
    <PageFrame
      title="Handoffs"
      intro="Requests the agent could not finish on the call: applications, callbacks, limit reviews, service requests and complaints. Nothing here is sent to HDFC Bank."
    >
      <Suspense fallback={<p>Loading handoffs…</p>}>
        <HandoffQueue />
      </Suspense>
    </PageFrame>
  );
}
