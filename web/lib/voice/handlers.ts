import type { UiServerMessage } from "@/lib/contracts/ui-server-message";

import type { CallSignal } from "./call-state";
import type { CaptionEvent } from "./captions";

export type VoiceHandlers = {
  onSignal: (signal: CallSignal) => void;
  onCaption: (event: CaptionEvent) => void;
  onServer: (message: UiServerMessage) => void;
  onLevel: (level: number) => void;
  onRecordingDeclined: () => void;
};
