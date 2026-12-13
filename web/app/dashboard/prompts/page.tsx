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
      intro="A saved change is used by the next call, and by a call in progress at its next stage change. The compliance rules and card figures come from the data files and are not edited here."
    >
      <Suspense fallback={<p>Loading prompts…</p>}>
        <PromptEditor />
      </Suspense>
    </PageFrame>
  );
}
