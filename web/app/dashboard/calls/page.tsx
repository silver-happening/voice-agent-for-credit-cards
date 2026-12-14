import type { Metadata } from "next";
import { Suspense } from "react";

import { AnalyticsBoard } from "@/components/analytics/analytics-board";
import { PageFrame } from "@/components/shell/page-frame";

export const metadata: Metadata = {
  title: { absolute: "Call logs — Dhwani" },
  description: "Every finished call, with its transcript and call journey.",
};

export default function CallLogsPage() {
  return (
    <PageFrame
      title="Call logs"
      intro="Every finished call. Open one to see what was said, the stages it went through, and the tools and lookups it used."
    >
      <Suspense fallback={<p>Loading calls…</p>}>
        <AnalyticsBoard />
      </Suspense>
    </PageFrame>
  );
}
