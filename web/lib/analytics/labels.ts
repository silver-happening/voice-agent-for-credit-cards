import type { Figures, QualityGrades, ReplyTime } from "./types";

const OUTCOME: Record<string, string> = {
  lead_captured: "Lead saved",
  callback_scheduled: "Callback booked",
  info_only: "Information only",
  not_interested: "Not interested",
  dropped: "Dropped",
};

const RULE: Record<string, string> = {
  "fact.catalog": "A figure did not match the card",
  "prohibited.phrase": "A line broke the wording rules",
  "pii.sensitive": "A secret was spoken",
  "injection.pattern": "The line left the credit-card conversation",
  "disclosure.annual_fee": "The annual fee was not said before the lead",
  "disclosure.interest_rate": "The interest rate was not said before the lead",
  "disclosure.kfs_mitc": "The key fact statement was not said before the lead",
};

const QUALITY: [keyof QualityGrades, string][] = [
  ["recommendation_fit", "Card fit"],
  ["clarity_brevity", "Clarity"],
  ["tone_empathy", "Tone"],
  ["goal_progress", "Progress"],
  ["language_match", "Language"],
];

export function phoneLabel(phone: string | null): string {
  if (!phone) return "Unknown number";
  const digits = phone.replace(/\D/g, "");
  if (digits.length === 12 && digits.startsWith("91")) {
    const local = digits.slice(2);
    return `+91 ${local.slice(0, 5)} ${local.slice(5)}`;
  }
  return phone;
}

export function whenLabel(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return new Intl.DateTimeFormat("en-IN", {
    timeZone: "Asia/Kolkata",
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export function outcomeLabel(outcome: string | null): string {
  if (!outcome) return "No outcome yet";
  return OUTCOME[outcome] ?? outcome;
}

export function replyLabel(reply: ReplyTime): string {
  if (!reply.recorded || reply.p50_ms == null) {
    return "Reply time was not recorded";
  }
  const typical = `${Math.round(reply.p50_ms)} ms`;
  if (
    reply.p95_ms == null ||
    Math.round(reply.p95_ms) === Math.round(reply.p50_ms)
  ) {
    return `Replies took ${typical}`;
  }
  return `Replies took ${typical}. The slower ones took ${Math.round(reply.p95_ms)} ms`;
}

export function figuresLabel(figures: Figures): string {
  if (!figures.checked) return "No figures were checked";
  return `${figures.correct} of ${figures.total} matched the card`;
}

export function rulesLabel(held: boolean | null): string {
  if (held == null) return "Rules were not checked";
  return held ? "The rules held" : "A rule was broken";
}

export function ruleLabel(ruleId: string): string {
  return RULE[ruleId] ?? "A rule was broken";
}

export function qualityLabel(quality: QualityGrades | null): string {
  if (!quality) return "Not graded";
  const graded = QUALITY.flatMap(([key, label]) => {
    const value = quality[key];
    return value == null ? [] : [`${label} ${value} of 5`];
  });
  return graded.length === 0 ? "Not graded" : graded.join(". ");
}

export function speakerLabel(role: string): string {
  if (role === "assistant") return "Dhwani";
  if (role === "user") return "Caller";
  return "Note";
}
