const WINDOW_START_MINUTES = 10 * 60;
const WINDOW_END_MINUTES = 19 * 60;

export type OutboundRecord = {
  source: string;
  dnd_banking?: boolean;
};

export type OutboundBlock =
  { blocked: false } | { blocked: true; reason: string };

export const OUTBOUND_DND_REASON =
  "This outbound record is marked Do Not Disturb for banking, so the call cannot start.";

export const OUTBOUND_HOURS_REASON =
  "Outbound calls can start only between 10:00 and 19:00 India time. It is outside that window now.";

export function kolkataMinutes(now: Date): number {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: "Asia/Kolkata",
    hour: "2-digit",
    minute: "2-digit",
    hourCycle: "h23",
  }).formatToParts(now);
  const hour = Number(parts.find((part) => part.type === "hour")?.value ?? "0");
  const minute = Number(
    parts.find((part) => part.type === "minute")?.value ?? "0",
  );
  const normalizedHour = hour === 24 ? 0 : hour;
  return normalizedHour * 60 + minute;
}

export function outboundBlock(
  record: OutboundRecord | null,
  now: Date,
): OutboundBlock {
  if (!record || record.source !== "outbound_campaign")
    return { blocked: false };
  if (record.dnd_banking) return { blocked: true, reason: OUTBOUND_DND_REASON };
  const minutes = kolkataMinutes(now);
  if (minutes < WINDOW_START_MINUTES || minutes >= WINDOW_END_MINUTES) {
    return { blocked: true, reason: OUTBOUND_HOURS_REASON };
  }
  return { blocked: false };
}
