import type { Metadata } from "next";

import { AnalyticsOverview } from "@/components/analytics/analytics-overview";
import { PageFrame } from "@/components/shell/page-frame";

export const metadata: Metadata = {
  title: { absolute: "Analytics — Dhwani" },
  description:
    "Finished calls in total: reply time, whether the figures matched the card, and whether the rules held.",
};

export default function DashboardPage() {
  return (
    <PageFrame
      title="Analytics"
      intro="Totals across finished calls: how long the replies took, whether the figures matched the card, whether the rules held, how calls ended and which tools ran."
    >
      <AnalyticsOverview />
    </PageFrame>
  );
}
