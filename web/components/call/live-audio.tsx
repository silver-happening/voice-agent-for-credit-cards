"use client";

import type { PipecatClient } from "@pipecat-ai/client-js";
import {
  PipecatClientAudio,
  PipecatClientProvider,
} from "@pipecat-ai/client-react";

export default function LiveAudio({ client }: { client: PipecatClient }) {
  return (
    <PipecatClientProvider client={client}>
      <PipecatClientAudio />
    </PipecatClientProvider>
  );
}
