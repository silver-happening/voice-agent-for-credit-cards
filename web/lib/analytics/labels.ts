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

const STAGE: Record<string, string> = {
  greeting: "Greeting",
  discovery: "Finding out needs",
  recommend: "Recommending a card",
  service: "Servicing a request",
  explain: "Explaining a card",
  objection: "Handling a concern",
  close: "Closing",
  wrap_up: "Wrapping up",
};

const TOOL: Record<string, string> = {
  move_stage: "Moved the conversation on",
  update_customer_profile: "Saved what the caller said",
  recommend_cards: "Picked cards",
  check_eligibility: "Checked eligibility",
  list_cards: "Listed the cards",
  get_card_details: "Looked up a card",
  search_faqs: "Looked up the FAQs",
  search_knowledge: "Searched the card notes",
  capture_lead: "Saved a lead",
  schedule_callback: "Booked a callback",
  set_consent: "Recorded consent",
  end_call: "Ended the call",
  forward_request: "Passed the request to a person",
};

export function stageLabel(stage: string | null | undefined): string {
  if (!stage) return "Unknown stage";
  return STAGE[stage] ?? stage.replace(/_/g, " ");
}

export function toolLabel(name: string): string {
  return TOOL[name] ?? name.replace(/_/g, " ");
}

export function offsetLabel(ms: number): string {
  const total = Math.round(ms / 1000);
  const minutes = Math.floor(total / 60);
  const seconds = total % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

export function msLabel(ms: number | null | undefined): string {
  if (ms == null) return "–";
  return ms >= 1000 ? `${(ms / 1000).toFixed(1)} s` : `${Math.round(ms)} ms`;
}

export function rupeeLabel(value: number | null | undefined): string {
  if (value == null) return "–";
  const digits = Math.abs(value) < 1 ? 3 : 2;
  return `₹${value.toFixed(digits)}`;
}

export function shareLabel(part: number, whole: number): string {
  if (whole === 0) return "–";
  return `${Math.round((part / whole) * 100)}%`;
}

export function durationLabel(seconds: number | null | undefined): string {
  if (seconds == null) return "–";
  const total = Math.round(seconds);
  if (total < 60) return `${total}s`;
  return `${Math.floor(total / 60)}m ${String(total % 60).padStart(2, "0")}s`;
}

/** "online_shopping" → "Online shopping". */
export function plainLabel(value: unknown): string {
  const text = String(value ?? "")
    .replace(/[_-]+/g, " ")
    .trim();
  return text ? text.charAt(0).toUpperCase() + text.slice(1) : "";
}

export function initialOf(name: string | null, phone: string | null): string {
  const first = (name ?? "").trim().charAt(0);
  if (first) return first.toUpperCase();
  return phone ? "#" : "?";
}
