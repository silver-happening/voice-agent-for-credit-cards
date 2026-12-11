import { Mic, MicOff, Phone, PhoneOff } from "lucide-react";

import { Button } from "@/components/ui/button";
import { isLivePhase, type CallPhase } from "@/lib/voice/call-state";

export function CallControls({
  phase,
  startDisabled,
  startDescribedBy,
  muted,
  onStart,
  onEnd,
  onToggleMute,
}: {
  phase: CallPhase;
  startDisabled: boolean;
  startDescribedBy?: string;
  muted: boolean;
  onStart: () => void;
  onEnd: () => void;
  onToggleMute: () => void;
}) {
  const live = isLivePhase(phase);
  return (
    <div className="flex flex-col gap-2 sm:flex-row">
      {live ? (
        <Button
          type="button"
          variant="destructive"
          size="lg"
          className="min-h-11 w-full sm:w-auto"
          onClick={onEnd}
        >
          <PhoneOff />
          End call
        </Button>
      ) : (
        <Button
          type="button"
          size="lg"
          className="min-h-11 w-full sm:w-auto"
          disabled={startDisabled}
          aria-describedby={startDescribedBy}
          onClick={onStart}
        >
          <Phone />
          Start call
        </Button>
      )}
      <Button
        type="button"
        variant="outline"
        size="lg"
        className="min-h-11 w-full sm:w-auto"
        disabled={!live || phase === "connecting"}
        aria-pressed={muted}
        onClick={onToggleMute}
      >
        {muted ? <MicOff /> : <Mic />}
        {muted ? "Unmute" : "Mute"}
      </Button>
    </div>
  );
}
