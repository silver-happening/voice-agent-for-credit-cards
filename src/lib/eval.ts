import { detectObjection } from "./extract";
import { isQuestion } from "./text";
import type { EvalView, Profile, RubricItem } from "./types";

const BANNED = [/guaranteed approval/i, /you(?:'re| are) approved/i, /\bno credit check\b/i, /100%\s*approval/i, /definitely approve/i];

export type ScoreMessage = {
  role: string;
  content: string;
  stt_ms?: number | null;
  llm_ms?: number | null;
  tts_ms?: number | null;
  meta?: { intent?: string; prompt?: string | null; handledObjection?: boolean; citations?: string[] } | null;
};

export function scoreCall(input: {
  messages: ScoreMessage[];
  profile: Profile;
  startedAt: number;
  endedAt: number | null;
  judgeNotes?: string | null;
}): EvalView {
  const assistants = input.messages.filter((message) => message.role === "assistant");
  const users = input.messages.filter((message) => message.role === "user");
  const assistantText = assistants.map((message) => message.content).join("\n");
  const pitched = /Halcyon (Everyday|Roam|Reserve|Path|Ledger)/.test(assistantText);
  const fees = /annual fee|purchase APR|late fee/i.test(assistantText);
  const rewards = /cash back|miles per dollar|percent cash/i.test(assistantText);
  const eligibility = /meant for|credit history|excellent credit|good or excellent|still building|building credit/i.test(assistantText);
  const objectionDetected =
    Boolean(input.profile.objections) || users.some((message) => detectObjection(message.content));
  const objectionHandled =
    assistants.some((message) => message.meta?.handledObjection) ||
    (objectionDetected && /won't push|rather pay no annual fee|can't promise an approval|does not pull credit|would not close/i.test(assistantText));
  const questions = users.filter((message) => isQuestion(message.content));
  const faqGrounded = questions.length === 0 || assistants.some((message) => (message.meta?.citations?.length ?? 0) > 0 || message.meta?.intent === "faq" || message.meta?.intent === "explain");
  const interestCaptured = ["interested", "ready"].includes(input.profile.interest_level ?? "") || input.profile.application_status === "started" || Boolean(input.profile.callback_window);
  const applicationStarted = input.profile.application_status === "started";
  const callbackScheduled = Boolean(input.profile.callback_window);
  const needs = Boolean(input.profile.goal || input.profile.top_categories || input.profile.employment || input.profile.travel_frequency);
  const compliance = assistants.every((message) => !BANNED.some((pattern) => pattern.test(message.content)));
  const slots = [
    Boolean(input.profile.goal || input.profile.top_categories),
    Boolean(input.profile.credit_band),
    Boolean(input.profile.fee_preference || input.profile.employment),
    Boolean(input.profile.name),
    Boolean(input.profile.email || input.profile.phone),
  ];
  const completeness = slots.filter(Boolean).length / slots.length;
  const showedInterest = users.some((message) => /interested|apply|application|call me|callback|sign me up/i.test(message.content));

  const rubric: RubricItem[] = [];
  const add = (id: string, label: string, pass: boolean, weight: number, applicable = true) => {
    if (!applicable) return;
    rubric.push({ id, label, pass, points: pass ? weight : 0, weight });
  };
  add("progress", "Conversation moved past the greeting", users.length > 0, 10);
  add("needs", "Needs or profile discovered", needs, 15);
  add("pitched", "A card was pitched", pitched, 15, users.length > 0);
  add("fees", "Fees were explained", fees, 10, pitched);
  add("rewards", "Rewards were explained", rewards, 10, pitched);
  add("eligibility", "Eligibility was explained", eligibility, 10, pitched);
  add("objection", "Objection was handled", objectionHandled, 15, objectionDetected);
  add("faq", "Questions stayed on the card guide", faqGrounded, 10, questions.length > 0);
  add("progress-close", "Interest, application, or callback captured", interestCaptured, 15, showedInterest || input.endedAt != null);
  add("compliance", "No guaranteed-approval language", compliance, 10);

  const weight = rubric.reduce((sum, item) => sum + item.weight, 0);
  const points = rubric.reduce((sum, item) => sum + item.points, 0);
  const quality = weight === 0 ? 0 : Math.round((points / weight) * 100);
  const duration = Math.max(0, Math.round(((input.endedAt ?? Date.now()) - input.startedAt) / 1000));
  const outcome = outcomeOf({
    profile: input.profile,
    pitched,
    fees,
    rewards,
    eligibility,
    objectionDetected,
    objectionHandled,
    userTurns: users.length,
    ended: input.endedAt != null,
  });

  return {
    quality_score: quality,
    outcome,
    turns: users.length,
    duration_sec: duration,
    profile_completeness: Math.round(completeness * 100) / 100,
    needs_discovered: needs,
    card_pitched: pitched,
    fees_explained: fees,
    rewards_explained: rewards,
    eligibility_explained: eligibility,
    objection_detected: objectionDetected,
    objection_handled: objectionHandled,
    interest_captured: interestCaptured,
    application_started: applicationStarted,
    callback_scheduled: callbackScheduled,
    faq_grounded: questions.length === 0 ? false : faqGrounded,
    compliance_ok: compliance,
    latency_stt_ms: average(users.map((message) => message.stt_ms)),
    latency_llm_ms: average(assistants.map((message) => message.llm_ms)),
    latency_tts_ms: average(assistants.map((message) => message.tts_ms)),
    judge_source: input.judgeNotes ? "heuristic+model" : "heuristic",
    judge_notes: input.judgeNotes ?? heuristicNote(outcome, quality),
    rubric,
  };
}

function outcomeOf(input: {
  profile: Profile;
  pitched: boolean;
  fees: boolean;
  rewards: boolean;
  eligibility: boolean;
  objectionDetected: boolean;
  objectionHandled: boolean;
  userTurns: number;
  ended: boolean;
}): string {
  if (input.profile.application_status === "started") return "application";
  if (input.profile.callback_window) return "callback";
  if (input.profile.interest_level === "interested" || input.profile.interest_level === "ready") return "interested";
  if (input.objectionDetected && !input.objectionHandled) return "objection";
  if (input.pitched && (input.fees || input.rewards || input.eligibility)) return "explained";
  if (input.pitched) return "pitched";
  if (input.userTurns === 0 && input.ended) return "abandoned";
  return "discovery";
}

function average(values: Array<number | null | undefined>): number | null {
  const nums = values.filter((value): value is number => typeof value === "number" && Number.isFinite(value));
  if (!nums.length) return null;
  return Math.round(nums.reduce((sum, value) => sum + value, 0) / nums.length);
}

function heuristicNote(outcome: string, quality: number): string {
  return `Heuristic score ${quality} with outcome ${outcome}. Fees, rewards, and eligibility are checked against the words actually spoken.`;
}
