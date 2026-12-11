import Link from "next/link";

import { RECORDING_NOTICE } from "@/lib/voice/messages";

export function RecordingNotice() {
  return (
    <p className="text-sm leading-relaxed text-muted-foreground">
      {RECORDING_NOTICE}{" "}
      <Link className="underline underline-offset-4" href="/privacy">
        Privacy
      </Link>
    </p>
  );
}
