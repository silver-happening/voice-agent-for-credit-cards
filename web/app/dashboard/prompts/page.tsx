import type { Metadata } from "next";
import { Suspense } from "react";

import { PromptEditor } from "@/components/analytics/prompt-editor";

export const metadata: Metadata = {
  title: { absolute: "Prompts — Dhwani" },
  description: "Edit what Dhwani is told and says, and see what changed.",
};

export default function PromptsPage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col gap-6 px-6 py-10">
      <header className="flex flex-col gap-2">
        <h1 className="text-4xl font-semibold tracking-tight">Prompts</h1>
        <p className="leading-relaxed text-muted-foreground">
          A saved change is used by the next call, and by a call in progress at
          its next stage change. The compliance rules and card figures come from
          the data files and are not edited here.
        </p>
      </header>
      <Suspense fallback={<p>Loading prompts…</p>}>
        <PromptEditor />
      </Suspense>
    </main>
  );
}
