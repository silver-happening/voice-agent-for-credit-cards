import type { Metadata } from "next";
import { Suspense } from "react";

import { PageFrame } from "@/components/shell/page-frame";

import { PromptEditor } from "@/components/analytics/prompt-editor";

export const metadata: Metadata = {
  title: { absolute: "Prompts — Dhwani" },
  description: "Edit what Dhwani is told and says, and see what changed.",
};

export default function PromptsPage() {
  return (
    <PageFrame
      title="Prompts"
      intro="A saved change is used by the next call, and by a call in progress at its next stage change. The full prompt is one text, rules and card figures included, and is used exactly as saved. Card figures in it do not update when the catalog changes. The call notes and current stage are added after it on every call."
    >
      <Suspense fallback={<p>Loading prompts…</p>}>
        <PromptEditor />
      </Suspense>
    </PageFrame>
  );
}
