export type ReplyTime = {
  recorded: boolean;
  p50_ms: number | null;
  p95_ms: number | null;
  llm_ttft_p50_ms: number | null;
  stt_p50_ms: number | null;
  tts_ttfb_p50_ms: number | null;
};

export type FigureMismatch = {
  claim: string;
  expected: string;
};

export type Figures = {
  checked: boolean;
  total: number;
  correct: number;
  mismatches: FigureMismatch[];
};

export type FinishedCall = {
  call_id: string;
  started_at: string;
  ended_at: string | null;
  phone_e164: string | null;
  display_name: string | null;
  outcome: string | null;
  stage_reached: string;
  reply: ReplyTime;
  figures: Figures;
  rules_held: boolean | null;
};

export type RuleBreak = {
  rule_id: string;
  turn_index: number | null;
  detail: string;
};

export type QualityGrades = {
  recommendation_fit: number | null;
  clarity_brevity: number | null;
  tone_empathy: number | null;
  goal_progress: number | null;
  language_match: number | null;
};

export type CallScore = {
  reply: ReplyTime;
  figures: Figures;
  rules: { held: boolean | null; violations: RuleBreak[] };
  quality: QualityGrades;
  note: string;
};

export type SpokenLine = {
  index: number;
  role: string;
  text: string;
  interrupted: boolean;
};

export type Handoff = {
  id: string;
  call_id: string;
  kind: string;
  label: string;
  queue: string;
  card_id: string | null;
  summary: string;
  caller_question: string | null;
  documents: string[];
  customer_name: string | null;
  phone_e164: string | null;
  email: string | null;
  consent_contact: boolean;
  preferred_time_text: string | null;
  status: string;
  created_at: string;
};
