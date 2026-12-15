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
  duration_s?: number | null;
  phone_e164: string | null;
  display_name: string | null;
  outcome: string | null;
  stage_reached: string;
  reply: ReplyTime;
  figures: Figures;
  rules_held: boolean | null;
  tools?: Record<string, number>;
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
  overall?: number | null;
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

type At = { at_ms: number };

export type JourneyItem =
  | (At & {
      kind: "said";
      role: string;
      text: string;
      interrupted: boolean;
    })
  | (At & {
      kind: "timing";
      reply_ms: number | null;
      llm_ms: number | null;
      voice_ms: number | null;
      input_tokens: number | null;
    })
  | (At & {
      kind: "stage";
      stage: string | null;
      previous: string | null;
      card_id: string | null;
      by: string;
    })
  | (At & {
      kind: "tool";
      name: string;
      arguments: Record<string, unknown>;
      ok: boolean | null;
      error: string | null;
      result: Record<string, unknown> | null;
    })
  | (At & { kind: "lookup"; chunk_ids: string[]; latency_ms: number | null })
  | (At & {
      kind: "rule";
      rule_id: string;
      severity: string | null;
      action: string | null;
      detail: string;
    })
  | (At & {
      kind: "handoff";
      handoff_kind?: string | null;
      [key: string]: unknown;
    })
  | (At & { kind: "voice"; label: string; detail?: string });

export type StageLatency = {
  key: string;
  label: string;
  p90_ms: number | null;
};

export type QualityRow = {
  key: string;
  label: string;
  average: number | null;
  count: number;
};

export type Summary = {
  quality?: {
    judged: number;
    overall: number | null;
    acceptable: { yes: number; no: number };
    grades: QualityRow[];
  };
  latency: {
    replies: number;
    p50_ms: number | null;
    p90_ms: number | null;
    stages: StageLatency[];
  };
  outcomes: {
    finished: number;
    completed: {
      total: number;
      by_outcome: { key: string; label: string; count: number }[];
    };
    dropped: {
      total: number;
      within_5s: number;
      within_30s: number;
      over_30s: number;
    };
  };
  cost: {
    currency: string;
    calls: number;
    per_call: number | null;
    models: {
      key: string;
      kind: string;
      model: string;
      per_call: number | null;
      total: number;
    }[];
  };
};

export type CustomerFact = {
  key: string;
  value: unknown;
  source: string;
  confidence: number;
};

export type Customer = {
  id: string;
  name: string | null;
  phone_e164: string | null;
  email: string | null;
  persona_id: string | null;
  since: string | null;
  calls: number;
  profile: {
    age_band: string | null;
    employment_type: string | null;
    income_band_annual: string | null;
    credit_score_band: string | null;
    monthly_spend_band: string | null;
    spend_categories: string[] | null;
    existing_cards: string[] | null;
    goals: string[] | null;
    preferred_language: string | null;
    holds_hdfc_card: boolean | null;
    consent_marketing: boolean | null;
    dnd_banking: boolean | null;
    source: string | null;
  };
  offer: { card_id?: string; kind?: string } | null;
  open_case: Record<string, unknown> | null;
  facts: CustomerFact[];
  leads: {
    card_id: string;
    status: string;
    intent: string;
    city: string | null;
    created_at: string | null;
  }[];
  callbacks: { scheduled_for: string | null; topic: string; status: string }[];
};
