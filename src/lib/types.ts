export type CardId = "everyday" | "roam" | "reserve" | "path" | "ledger";

export type Profile = {
  name: string | null;
  email: string | null;
  phone: string | null;
  income_band: string | null;
  credit_band: string | null;
  monthly_spend: string | null;
  top_categories: string | null;
  travel_frequency: string | null;
  employment: string | null;
  housing: string | null;
  goal: string | null;
  fee_preference: string | null;
  interest_level: string | null;
  preferred_card: string | null;
  callback_window: string | null;
  application_status: string | null;
  objections: string | null;
  notes: string | null;
};

export type Prompt =
  | "goal"
  | "categories"
  | "fee"
  | "credit"
  | "name"
  | "contact"
  | "income"
  | "housing"
  | "callback"
  | "apply-or-callback";

export type Intent =
  | "discover"
  | "pitch"
  | "explain"
  | "objection"
  | "capture"
  | "faq"
  | "goodbye"
  | "refuse-sensitive";

export type CardSummary = {
  id: CardId;
  name: string;
  tagline: string;
  annualFee: string;
  rewards: string;
  apr: string;
  credit: string;
  ftf: string;
  perks: string;
  intro: string;
};

export type RubricItem = {
  id: string;
  label: string;
  pass: boolean;
  points: number;
  weight: number;
};

export type EvalView = {
  quality_score: number;
  outcome: string;
  turns: number;
  duration_sec: number;
  profile_completeness: number;
  needs_discovered: boolean;
  card_pitched: boolean;
  fees_explained: boolean;
  rewards_explained: boolean;
  eligibility_explained: boolean;
  objection_detected: boolean;
  objection_handled: boolean;
  interest_captured: boolean;
  application_started: boolean;
  callback_scheduled: boolean;
  faq_grounded: boolean;
  compliance_ok: boolean;
  latency_stt_ms: number | null;
  latency_llm_ms: number | null;
  latency_tts_ms: number | null;
  judge_source: string;
  judge_notes: string | null;
  rubric: RubricItem[];
};

export const PROFILE_KEYS = [
  "name",
  "email",
  "phone",
  "income_band",
  "credit_band",
  "monthly_spend",
  "top_categories",
  "travel_frequency",
  "employment",
  "housing",
  "goal",
  "fee_preference",
  "interest_level",
  "preferred_card",
  "callback_window",
  "application_status",
  "objections",
  "notes",
] as const satisfies readonly (keyof Profile)[];

export function emptyProfile(): Profile {
  return {
    name: null,
    email: null,
    phone: null,
    income_band: null,
    credit_band: null,
    monthly_spend: null,
    top_categories: null,
    travel_frequency: null,
    employment: null,
    housing: null,
    goal: null,
    fee_preference: null,
    interest_level: null,
    preferred_card: null,
    callback_window: null,
    application_status: "none",
    objections: null,
    notes: null,
  };
}
