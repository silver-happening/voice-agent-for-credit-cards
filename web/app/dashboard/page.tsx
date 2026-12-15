import type { Metadata } from "next";

import { AnalyticsOverview } from "@/components/analytics/analytics-overview";
import { PageFrame } from "@/components/shell/page-frame";

export const metadata: Metadata = {
  title: { absolute: "Analytics — Dhwani" },
  description:
    "Finished calls in total: reply speed, call quality, outcomes and cost.",
};

export default function DashboardPage() {
  return (
    <PageFrame
      title="Analytics"
      intro="Totals across finished calls: how fast Dhwani replies, call quality, how calls ended and what they cost."
    >
      <AnalyticsOverview />
    </PageFrame>
  );
}
