import { randomUUID } from "node:crypto";
import { cardById, GREETING, toSummary } from "./catalog";
import { sql } from "./db";
import { scoreCall, type ScoreMessage } from "./eval";
import { profileFromRow } from "./profile";
import { emptyProfile, type CardSummary, type EvalView, type Profile } from "./types";

type ConvRow = {
  id: string;
  session_id: string;
  started_at: string | Date;
  ended_at: string | Date | null;
  status: string;
  outcome: string | null;
  recommended_card: string | null;
  llm_mode: string;
  summary: string | null;
};

type MessageRow = {
  id: string;
  conversation_id: string;
  role: string;
  content: string;
  created_at: string | Date;
  stt_ms: number | null;
  llm_ms: number | null;
  tts_ms: number | null;
  source: string | null;
  meta: string | null;
};

export type PublicMessage = {
  id: string;
  role: string;
  content: string;
  created_at: string;
  stt_ms: number | null;
  llm_ms: number | null;
  tts_ms: number | null;
  source: string | null;
  meta: ScoreMessage["meta"];
};

export async function createConversation(sessionId: string) {
  const open = await sql<{ id: string }>(
    "select id from conversations where session_id = $1 and status = 'active' order by started_at desc limit 5",
    [sessionId],
  );
  for (const row of open) await endConversation(sessionId, row.id);

  const id = randomUUID();
  await sql("insert into conversations (id, session_id, llm_mode) values ($1, $2, 'local')", [id, sessionId]);
  await sql("insert into customer_profiles (conversation_id) values ($1)", [id]);
  const messageId = randomUUID();
  await sql(
    "insert into messages (id, conversation_id, role, content, source, meta) values ($1, $2, 'assistant', $3, 'greeting', $4)",
    [messageId, id, GREETING, JSON.stringify({ intent: "discover", prompt: "goal", responder: "local", citations: [], handledObjection: false })],
  );
  const evaluation = await recomputeEval(id);
  return { id, greeting: GREETING, message_id: messageId, profile: emptyProfile(), eval: evaluation };
}

export async function endConversation(sessionId: string, id: string, judgeNotes?: string | null) {
  const owned = await loadConversation(sessionId, id);
  if (!owned) return null;
  if (owned.status !== "completed") {
    await sql("update conversations set status = 'completed', ended_at = coalesce(ended_at, now()) where id = $1 and session_id = $2", [
      id,
      sessionId,
    ]);
  }
  const evaluation = await recomputeEval(id, judgeNotes);
  const bundle = await getBundle(sessionId, id);
  if (bundle && evaluation) {
    const summary = `${evaluation.outcome} · ${bundle.conversation.recommended_card ?? "no card"} · ${bundle.profile.name ?? "no name"}`;
    await sql("update conversations set summary = $2, outcome = $3 where id = $1", [id, summary, evaluation.outcome]);
  }
  return getBundle(sessionId, id);
}

export async function loadConversation(sessionId: string, id: string): Promise<ConvRow | null> {
  const rows = await sql<ConvRow>("select * from conversations where id = $1 and session_id = $2", [id, sessionId]);
  return rows[0] ?? null;
}

export async function getOpenBundle(sessionId: string) {
  const rows = await sql<{ id: string }>(
    "select id from conversations where session_id = $1 and status = 'active' order by started_at desc limit 1",
    [sessionId],
  );
  if (!rows[0]) return null;
  return getBundle(sessionId, rows[0].id);
}

export async function getBundle(sessionId: string, id: string) {
  const conversation = await loadConversation(sessionId, id);
  if (!conversation) return null;
  const messages = await messageRows(id);
  const profiles = await sql<Record<string, unknown>>("select * from customer_profiles where conversation_id = $1", [id]);
  const evals = await sql<Record<string, unknown>>("select * from call_evals where conversation_id = $1", [id]);
  const profile = profileFromRow(profiles[0]);
  return {
    conversation: publicConversation(conversation),
    messages: messages.map(publicMessage),
    profile,
    card: cardSummary(conversation.recommended_card),
    eval: evals[0] ? publicEval(evals[0]) : null,
  };
}

export async function saveExchange(input: {
  sessionId: string;
  conversationId: string;
  userText: string;
  userSource: string;
  sttMs: number | null;
  say: string;
  llmMs: number | null;
  responder: "local" | "model";
  profile: Profile;
  recommendedCard: string | null;
  meta: Record<string, unknown>;
  end: boolean;
}) {
  const userId = randomUUID();
  const assistantId = randomUUID();
  await sql(
    "insert into messages (id, conversation_id, role, content, stt_ms, source, meta) values ($1, $2, 'user', $3, $4, $5, $6)",
    [userId, input.conversationId, input.userText, input.sttMs, input.userSource, JSON.stringify({ source: input.userSource })],
  );
  await sql(
    "insert into messages (id, conversation_id, role, content, llm_ms, source, meta) values ($1, $2, 'assistant', $3, $4, $5, $6)",
    [assistantId, input.conversationId, input.say, input.llmMs, input.responder, JSON.stringify(input.meta)],
  );
  await writeProfile(input.conversationId, input.profile);
  const current = await sql<{ llm_mode: string }>("select llm_mode from conversations where id = $1", [input.conversationId]);
  const llmMode = nextMode(current[0]?.llm_mode ?? "local", input.responder);
  await sql("update conversations set recommended_card = coalesce($2, recommended_card), llm_mode = $3 where id = $1", [
    input.conversationId,
    input.recommendedCard,
    llmMode,
  ]);
  if (input.end) {
    await sql("update conversations set status = 'completed', ended_at = coalesce(ended_at, now()) where id = $1", [input.conversationId]);
  }
  const evaluation = await recomputeEval(input.conversationId);
  return { userId, assistantId, evaluation };
}

export async function setTtsLatency(sessionId: string, conversationId: string, messageId: string, ttsMs: number) {
  const owned = await loadConversation(sessionId, conversationId);
  if (!owned) return null;
  const updated = await sql<{ id: string }>(
    "update messages set tts_ms = $3 where id = $1 and conversation_id = $2 and role = 'assistant' returning id",
    [messageId, conversationId, ttsMs],
  );
  if (!updated[0]) return null;
  return recomputeEval(conversationId);
}

export async function userTurnCount(conversationId: string): Promise<number> {
  const rows = await sql<{ count: string | number }>(
    "select count(*) as count from messages where conversation_id = $1 and role = 'user'",
    [conversationId],
  );
  return Number(rows[0]?.count ?? 0);
}

export async function recentUserTurns(sessionId: string): Promise<number> {
  const rows = await sql<{ created_at: string | Date }>(
    `select m.created_at from messages m
     join conversations c on c.id = m.conversation_id
     where c.session_id = $1 and m.role = 'user'
     order by m.created_at desc
     limit 50`,
    [sessionId],
  );
  const cutoff = Date.now() - 60 * 60 * 1000;
  return rows.filter((row) => new Date(row.created_at).getTime() >= cutoff).length;
}

export async function analytics(sessionId: string) {
  const conversations = await sql<ConvRow>(
    "select * from conversations where session_id = $1 order by started_at desc limit 100",
    [sessionId],
  );
  const detailed = [];
  for (const conversation of conversations) {
    const bundle = await getBundle(sessionId, conversation.id);
    if (bundle) detailed.push(bundle);
  }
  const evals = detailed.map((bundle) => bundle.eval).filter((item): item is EvalView => item != null);
  const calls = detailed.length;
  const avg = (pick: (item: EvalView) => number | null) => {
    const nums = evals.map(pick).filter((value): value is number => value != null);
    if (!nums.length) return null;
    return Math.round(nums.reduce((sum, value) => sum + value, 0) / nums.length);
  };
  const rate = (pick: (item: EvalView) => boolean) => (evals.length ? evals.filter(pick).length / evals.length : 0);
  const outcomes = new Map<string, number>();
  for (const item of evals) outcomes.set(item.outcome, (outcomes.get(item.outcome) ?? 0) + 1);
  return {
    summary: {
      calls,
      active: detailed.filter((bundle) => bundle.conversation.status === "active").length,
      avg_quality: avg((item) => item.quality_score),
      avg_duration_sec: avg((item) => item.duration_sec),
      pitch_rate: rate((item) => item.card_pitched),
      interest_rate: rate((item) => item.interest_captured),
      application_rate: rate((item) => item.application_started),
      callback_rate: rate((item) => item.callback_scheduled),
      objection_handle_rate: (() => {
        const objected = evals.filter((item) => item.objection_detected);
        if (!objected.length) return null;
        return objected.filter((item) => item.objection_handled).length / objected.length;
      })(),
      compliance_rate: rate((item) => item.compliance_ok),
      avg_stt_ms: avg((item) => item.latency_stt_ms),
      avg_llm_ms: avg((item) => item.latency_llm_ms),
      avg_tts_ms: avg((item) => item.latency_tts_ms),
      profile_completeness: avg((item) => Math.round(item.profile_completeness * 100)),
    },
    scenarios: {
      needs_discovered: evals.filter((item) => item.needs_discovered).length,
      card_pitched: evals.filter((item) => item.card_pitched).length,
      fees_explained: evals.filter((item) => item.fees_explained).length,
      rewards_explained: evals.filter((item) => item.rewards_explained).length,
      eligibility_explained: evals.filter((item) => item.eligibility_explained).length,
      objection_handled: evals.filter((item) => item.objection_detected && item.objection_handled).length,
      interest_captured: evals.filter((item) => item.interest_captured).length,
      application_started: evals.filter((item) => item.application_started).length,
      callback_scheduled: evals.filter((item) => item.callback_scheduled).length,
    },
    outcomes: [...outcomes.entries()].map(([outcome, count]) => ({ outcome, count })),
    calls: detailed.map((bundle) => ({
      id: bundle.conversation.id,
      started_at: bundle.conversation.started_at,
      status: bundle.conversation.status,
      outcome: bundle.eval?.outcome ?? bundle.conversation.outcome,
      quality_score: bundle.eval?.quality_score ?? null,
      recommended_card: bundle.card?.name ?? null,
      duration_sec: bundle.eval?.duration_sec ?? null,
      interest_level: bundle.profile.interest_level,
      name: bundle.profile.name,
      llm_mode: bundle.conversation.llm_mode,
    })),
  };
}

async function recomputeEval(conversationId: string, judgeNotes?: string | null): Promise<EvalView | null> {
  const conversations = await sql<ConvRow>("select * from conversations where id = $1", [conversationId]);
  const conversation = conversations[0];
  if (!conversation) return null;
  const messages = await messageRows(conversationId);
  const profiles = await sql<Record<string, unknown>>("select * from customer_profiles where conversation_id = $1", [conversationId]);
  const existing = await sql<{ judge_notes: string | null }>("select judge_notes from call_evals where conversation_id = $1", [conversationId]);
  const notes = judgeNotes === undefined ? (existing[0]?.judge_notes ?? null) : judgeNotes;
  const evaluation = scoreCall({
    messages: messages.map((message) => ({
      role: message.role,
      content: message.content,
      stt_ms: message.stt_ms,
      llm_ms: message.llm_ms,
      tts_ms: message.tts_ms,
      meta: parseMeta(message.meta),
    })),
    profile: profileFromRow(profiles[0]),
    startedAt: new Date(conversation.started_at).getTime(),
    endedAt: conversation.ended_at ? new Date(conversation.ended_at).getTime() : null,
    judgeNotes: notes,
  });
  await sql(
    `insert into call_evals (
      conversation_id, scored_at, turns, duration_sec, profile_completeness, needs_discovered, card_pitched,
      fees_explained, rewards_explained, eligibility_explained, objection_detected, objection_handled,
      interest_captured, application_started, callback_scheduled, faq_grounded, compliance_ok,
      latency_stt_ms, latency_llm_ms, latency_tts_ms, quality_score, judge_source, judge_notes, rubric, outcome
    ) values (
      $1, now(), $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18, $19, $20, $21, $22, $23, $24
    )
    on conflict (conversation_id) do update set
      scored_at = now(), turns = excluded.turns, duration_sec = excluded.duration_sec,
      profile_completeness = excluded.profile_completeness, needs_discovered = excluded.needs_discovered,
      card_pitched = excluded.card_pitched, fees_explained = excluded.fees_explained,
      rewards_explained = excluded.rewards_explained, eligibility_explained = excluded.eligibility_explained,
      objection_detected = excluded.objection_detected, objection_handled = excluded.objection_handled,
      interest_captured = excluded.interest_captured, application_started = excluded.application_started,
      callback_scheduled = excluded.callback_scheduled, faq_grounded = excluded.faq_grounded,
      compliance_ok = excluded.compliance_ok, latency_stt_ms = excluded.latency_stt_ms,
      latency_llm_ms = excluded.latency_llm_ms, latency_tts_ms = excluded.latency_tts_ms,
      quality_score = excluded.quality_score, judge_source = excluded.judge_source,
      judge_notes = excluded.judge_notes, rubric = excluded.rubric, outcome = excluded.outcome`,
    [
      conversationId,
      evaluation.turns,
      evaluation.duration_sec,
      evaluation.profile_completeness,
      evaluation.needs_discovered,
      evaluation.card_pitched,
      evaluation.fees_explained,
      evaluation.rewards_explained,
      evaluation.eligibility_explained,
      evaluation.objection_detected,
      evaluation.objection_handled,
      evaluation.interest_captured,
      evaluation.application_started,
      evaluation.callback_scheduled,
      evaluation.faq_grounded,
      evaluation.compliance_ok,
      evaluation.latency_stt_ms,
      evaluation.latency_llm_ms,
      evaluation.latency_tts_ms,
      evaluation.quality_score,
      evaluation.judge_source,
      evaluation.judge_notes,
      JSON.stringify(evaluation.rubric),
      evaluation.outcome,
    ],
  );
  await sql("update conversations set outcome = $2 where id = $1", [conversationId, evaluation.outcome]);
  return evaluation;
}

async function writeProfile(conversationId: string, profile: Profile) {
  await sql(
    `update customer_profiles set
      name = $2, email = $3, phone = $4, income_band = $5, credit_band = $6, monthly_spend = $7,
      top_categories = $8, travel_frequency = $9, employment = $10, housing = $11, goal = $12,
      fee_preference = $13, interest_level = $14, preferred_card = $15, callback_window = $16,
      application_status = $17, objections = $18, notes = $19, updated_at = now()
     where conversation_id = $1`,
    [
      conversationId,
      profile.name,
      profile.email,
      profile.phone,
      profile.income_band,
      profile.credit_band,
      profile.monthly_spend,
      profile.top_categories,
      profile.travel_frequency,
      profile.employment,
      profile.housing,
      profile.goal,
      profile.fee_preference,
      profile.interest_level,
      profile.preferred_card,
      profile.callback_window,
      profile.application_status ?? "none",
      profile.objections,
      profile.notes,
    ],
  );
}

async function messageRows(conversationId: string): Promise<MessageRow[]> {
  return sql<MessageRow>("select * from messages where conversation_id = $1 order by created_at asc, role desc", [conversationId]);
}

function parseMeta(value: string | null): ScoreMessage["meta"] {
  if (!value) return null;
  try {
    const parsed = JSON.parse(value) as ScoreMessage["meta"];
    return parsed ?? null;
  } catch {
    return null;
  }
}

function publicMessage(row: MessageRow): PublicMessage {
  return {
    id: row.id,
    role: row.role,
    content: row.content,
    created_at: toIso(row.created_at),
    stt_ms: row.stt_ms,
    llm_ms: row.llm_ms,
    tts_ms: row.tts_ms,
    source: row.source,
    meta: parseMeta(row.meta),
  };
}

function publicConversation(row: ConvRow) {
  return {
    id: row.id,
    started_at: toIso(row.started_at),
    ended_at: row.ended_at ? toIso(row.ended_at) : null,
    status: row.status,
    outcome: row.outcome,
    recommended_card: row.recommended_card,
    llm_mode: row.llm_mode,
    summary: row.summary,
  };
}

function publicEval(row: Record<string, unknown>): EvalView {
  let rubric: EvalView["rubric"] = [];
  if (typeof row.rubric === "string") {
    try {
      rubric = JSON.parse(row.rubric) as EvalView["rubric"];
    } catch {
      rubric = [];
    }
  }
  return {
    quality_score: Number(row.quality_score ?? 0),
    outcome: String(row.outcome ?? "discovery"),
    turns: Number(row.turns ?? 0),
    duration_sec: Number(row.duration_sec ?? 0),
    profile_completeness: Number(row.profile_completeness ?? 0),
    needs_discovered: Boolean(row.needs_discovered),
    card_pitched: Boolean(row.card_pitched),
    fees_explained: Boolean(row.fees_explained),
    rewards_explained: Boolean(row.rewards_explained),
    eligibility_explained: Boolean(row.eligibility_explained),
    objection_detected: Boolean(row.objection_detected),
    objection_handled: Boolean(row.objection_handled),
    interest_captured: Boolean(row.interest_captured),
    application_started: Boolean(row.application_started),
    callback_scheduled: Boolean(row.callback_scheduled),
    faq_grounded: Boolean(row.faq_grounded),
    compliance_ok: Boolean(row.compliance_ok),
    latency_stt_ms: row.latency_stt_ms == null ? null : Number(row.latency_stt_ms),
    latency_llm_ms: row.latency_llm_ms == null ? null : Number(row.latency_llm_ms),
    latency_tts_ms: row.latency_tts_ms == null ? null : Number(row.latency_tts_ms),
    judge_source: String(row.judge_source ?? "heuristic"),
    judge_notes: row.judge_notes == null ? null : String(row.judge_notes),
    rubric,
  };
}

function cardSummary(id: string | null): CardSummary | null {
  const card = cardById(id);
  return card ? toSummary(card) : null;
}

function toIso(value: string | Date): string {
  const date = value instanceof Date ? value : new Date(value);
  return Number.isNaN(date.getTime()) ? String(value) : date.toISOString();
}

function nextMode(current: string, responder: string): string {
  if (current === "mixed") return "mixed";
  if (current === responder) return current;
  if (current === "local") return responder;
  return "mixed";
}
