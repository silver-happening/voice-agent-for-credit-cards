import type { ReactNode } from "react";

export type Tone =
  "neutral" | "good" | "warn" | "bad" | "info" | "tool" | "lookup";

const TONE: Record<Tone, string> = {
  neutral: "bg-[#f1eee9] text-[#3b3d45]",
  good: "bg-[#e3f1e5] text-[#1f5a2b]",
  warn: "bg-[#fbeed8] text-[#7a4a0c]",
  bad: "bg-[#fbe3e0] text-[#8a1f17]",
  info: "bg-[#e6e8fb] text-[#33407f]",
  tool: "bg-[#efe3fa] text-[#5b2a86]",
  lookup: "bg-[#dcf0f1] text-[#145a60]",
};

/** A small rounded label. Use it for a number, a status or one profile value. */
export function Pill({
  children,
  tone = "neutral",
  title,
}: {
  children: ReactNode;
  tone?: Tone;
  title?: string;
}) {
  return (
    <span
      title={title}
      className={`inline-flex items-center gap-1 whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-medium tabular-nums ${TONE[tone]}`}
    >
      {children}
    </span>
  );
}

/** A pill with a muted label in front of its value, such as "Reply 1.4 s". */
export function StatPill({
  label,
  value,
  tone = "neutral",
  title,
}: {
  label: string;
  value: string;
  tone?: Tone;
  title?: string;
}) {
  return (
    <Pill tone={tone} title={title}>
      <span className="font-normal opacity-70">{label}</span>
      {value}
    </Pill>
  );
}
