export type CaptionLine = {
  id: string;
  speaker: "user" | "bot";
  text: string;
  final: boolean;
};

export type CaptionEvent =
  | { type: "user"; text: string; final: boolean }
  | { type: "bot-tts"; text: string }
  | { type: "bot-transcript"; text: string }
  | { type: "reset" };

export type BotOutputLike = {
  text?: string;
  output_type?: string;
};

export function captionEventFromBotOutput(
  data: BotOutputLike,
): CaptionEvent | null {
  const text = data.text?.trim() ?? "";
  if (!text) return null;
  if (
    data.output_type === "backchannel" ||
    data.output_type === "expression_sound" ||
    data.output_type === "expression_pause"
  ) {
    return null;
  }
  if (data.output_type === "word" || data.output_type === "token") {
    return { type: "bot-tts", text };
  }
  return { type: "bot-transcript", text };
}

export function reduceCaptions(
  lines: CaptionLine[],
  event: CaptionEvent,
  nextId: () => string,
): CaptionLine[] {
  if (event.type === "reset") return [];
  const text = event.text.trim();
  if (!text) return lines;
  if (event.type === "user") return applyUser(lines, text, event.final, nextId);
  if (event.type === "bot-tts") return applyBotChunk(lines, text, nextId);
  return applyBotFinal(lines, text, nextId);
}

function applyUser(
  lines: CaptionLine[],
  text: string,
  final: boolean,
  nextId: () => string,
): CaptionLine[] {
  const last = lines[lines.length - 1];
  if (last?.speaker === "user" && !last.final) {
    if (last.text === text && last.final === final) return lines;
    return [...lines.slice(0, -1), { ...last, text, final }];
  }
  if (last?.speaker === "user" && last.final && last.text === text)
    return lines;
  return [...lines, { id: nextId(), speaker: "user", text, final }];
}

function applyBotChunk(
  lines: CaptionLine[],
  text: string,
  nextId: () => string,
): CaptionLine[] {
  const last = lines[lines.length - 1];
  if (last?.speaker === "bot" && !last.final) {
    const merged = mergeBotChunk(last.text, text);
    if (merged === last.text) return lines;
    return [...lines.slice(0, -1), { ...last, text: merged }];
  }
  return [...lines, { id: nextId(), speaker: "bot", text, final: false }];
}

function applyBotFinal(
  lines: CaptionLine[],
  text: string,
  nextId: () => string,
): CaptionLine[] {
  const last = lines[lines.length - 1];
  if (last?.speaker === "bot" && !last.final) {
    return [...lines.slice(0, -1), { ...last, text, final: true }];
  }
  if (last?.speaker === "bot" && last.final && last.text === text) return lines;
  return [...lines, { id: nextId(), speaker: "bot", text, final: true }];
}

export function mergeBotChunk(current: string, chunk: string): string {
  if (chunk.startsWith(current)) return chunk;
  if (current.endsWith(chunk)) return current;
  const needsSpace = !current.endsWith(" ") && !chunk.startsWith(" ");
  return `${current}${needsSpace ? " " : ""}${chunk}`;
}
