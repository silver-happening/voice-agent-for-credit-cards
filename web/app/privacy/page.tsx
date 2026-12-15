import type { Metadata } from "next";
import Link from "next/link";

import { PROTOTYPE_BANNER, RECORDING_NOTICE } from "@/lib/voice/messages";

export const metadata: Metadata = {
  title: { absolute: "Privacy — Dhwani" },
  description: "Recording and privacy notice for the Dhwani concept prototype.",
};

export default function PrivacyPage() {
  return (
    <main className="dhwani-glow min-h-dvh">
      <div className="mx-auto flex max-w-2xl flex-col gap-4 px-6 py-16 text-white">
        <h1 className="font-display text-5xl">Privacy</h1>
        <p className="text-lg leading-relaxed">{RECORDING_NOTICE}</p>
        <p className="leading-relaxed text-white/85">
          If you ask Dhwani to stop recording, recording stops and the audio
          buffered so far is deleted. Do not share a card number, CVV, OTP,
          password, Aadhaar number, or full PAN on this call.
        </p>
        <p className="text-sm leading-relaxed">{PROTOTYPE_BANNER}</p>
        <p className="text-sm">
          <Link className="underline underline-offset-4" href="/">
            Back to the call
          </Link>
        </p>
      </div>
    </main>
  );
}
