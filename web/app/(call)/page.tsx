import type { Metadata } from "next";

import { CallExperience } from "@/components/call/call-experience";
import { PAGE_TITLE } from "@/lib/voice/messages";
import { demoPersonasEnabled } from "@/lib/voice/personas";

export const metadata: Metadata = {
  title: { absolute: PAGE_TITLE },
  description:
    "Concept prototype of an HDFC Bank credit-card voice agent. Not a live HDFC service.",
};

export default function HomePage() {
  return (
    <CallExperience
      personasEnabled={demoPersonasEnabled(
        process.env.NEXT_PUBLIC_DEMO_PERSONAS_ENABLED,
      )}
    />
  );
}
