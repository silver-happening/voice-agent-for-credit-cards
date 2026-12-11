import { cardById, faqEntries, toSummary } from "./catalog";
import { allowRate } from "./http";
import { completeJson, llmSettings, messagesForTurn, reviewCall } from "./llm";
import { handleTurn, type AgentState, type AgentTurn } from "./local-agent";
import { mergeProfile } from "./profile";
import { cardAllowed } from "./recommend";
import { loadConversation, recentUserTurns, saveExchange, userTurnCount, endConversation, getBundle } from "./store";
import { clip, complianceCheck, ensureNotGuaranteed, redactSensitive } from "./text";
import { emptyProfile, type CardId, type Intent, type Profile, type Prompt } from "./types";

const INTENTS = new Set<Intent>(["discover", "pitch", "explain", "objection", "capture", "faq", "goodbye", "refuse-sensitive"]);
const PROMPTS = new Set<Prompt>(["goal", "categories", "fee", "credit", "name", "contact", "income", "housing", "callback", "apply-or-callback"]);
const INCOME = new Set(["under-40k", "40-75k", "75-150k", "over-150k"]);
const CREDIT = new Set(["excellent", "good", "fair", "building"]);
const FAQ_IDS = new Set(faqEntries().map((entry) => entry.id));

export async function runTurn(input: {
  sessionId: string;
  conversationId: string;
  text: string;
  sttMs: number | null;
  source: string;
}) {
  const owned = await loadConversation(input.sessionId, input.conversationId);
  if (!owned) return { error: "Call not found.", status: 404 } as const;
  if (owned.status === "completed") return { error: "This call has ended.", status: 409 } as const;
  if (!allowRate(`turn:${input.sessionId}`, 12, 60_000) || !allowRate(`turn-hour:${input.sessionId}`, 40, 60 * 60_000)) {
    return { error: "Too many messages. Wait a minute and try again.", status: 429 } as const;
  }
  if ((await recentUserTurns(input.sessionId)) >= 40) {
    return { error: "This session has reached the hourly message limit.", status: 429 } as const;
  }
  if ((await userTurnCount(input.conversationId)) >= 24) {
    return { error: "This call has reached its turn limit. End it and start another.", status: 409 } as const;
  }

  const redacted = redactSensitive(input.text);
  const bundle = await getBundle(input.sessionId, input.conversationId);
  if (!bundle) return { error: "Call not found.", status: 404 } as const;
  const state: AgentState = {
    profile: bundle.profile ?? emptyProfile(),
    lastPrompt: lastPrompt(bundle.messages),
  };
  const local = handleTurn(state, redacted.text, { sensitive: redacted.sensitive });
  let result = local;
  let responder: "local" | "model" = "local";
  let llmMs: number | null = null;

  const modelAllowed = llmSettings().enabled && allowRate(`model:${input.sessionId}`, 20, 60 * 60_000) && !redacted.sensitive;
  if (modelAllowed) {
    const history = bundle.messages
      .filter((message) => message.role === "user" || message.role === "assistant")
      .map((message) => ({ role: message.role as "user" | "assistant", content: message.content }));
    const completed = await completeJson(messagesForTurn(history, local.profile, redacted.text));
    if (completed) {
      const blended = blend(local, completed.json);
      if (blended) {
        result = blended;
        responder = "model";
        llmMs = completed.ms;
      }
    }
  }

  const saved = await saveExchange({
    sessionId: input.sessionId,
    conversationId: input.conversationId,
    userText: redacted.text,
    userSource: input.source,
    sttMs: input.sttMs,
    say: result.say,
    llmMs,
    responder,
    profile: result.profile,
    recommendedCard: result.recommendedCard,
    end: result.end,
    meta: {
      intent: result.intent,
      prompt: result.prompt,
      responder,
      citations: result.citations,
      handledObjection: result.handledObjection,
    },
  });

  const card = cardById(result.recommendedCard);
  return {
    conversation_id: input.conversationId,
    user_message_id: saved.userId,
    assistant_message_id: saved.assistantId,
    say: result.say,
    responder,
    recommended_card: card ? toSummary(card) : null,
    profile: result.profile,
    eval: saved.evaluation,
    llm_ms: llmMs,
    ended: result.end,
  };
}

export async function finishCall(sessionId: string, conversationId: string) {
  const bundle = await getBundle(sessionId, conversationId);
  if (!bundle) return null;
  let note: string | null = null;
  if (llmSettings().enabled && bundle.messages.filter((message) => message.role === "user").length >= 2) {
    const transcript = bundle.messages.map((message) => `${message.role}: ${message.content}`).join("\n");
    note = await reviewCall(transcript);
  }
  return endConversation(sessionId, conversationId, note);
}

function blend(local: AgentTurn, json: Record<string, unknown>): AgentTurn | null {
  const sayRaw = typeof json.say === "string" ? json.say.trim() : "";
  if (sayRaw.length < 2) return null;
  const compliance = complianceCheck(sayRaw.slice(0, 1200));
  if (compliance.blocked) return null;
  const profile = applyModelProfile(local.profile, json.profile);
  const requested = json.recommended_card === "null" ? null : json.recommended_card;
  if (typeof requested === "string" && isCard(requested) && !cardAllowed(requested, profile)) return null;
  const recommended = typeof requested === "string" && isCard(requested) ? requested : local.recommendedCard;
  const intent = typeof json.intent === "string" && INTENTS.has(json.intent as Intent) ? (json.intent as Intent) : local.intent;
  const prompt = json.prompt === null || json.prompt === "null" ? null : typeof json.prompt === "string" && PROMPTS.has(json.prompt as Prompt) ? (json.prompt as Prompt) : local.prompt;
  const citations = Array.isArray(json.citations)
    ? json.citations.filter((id): id is string => typeof id === "string" && FAQ_IDS.has(id)).slice(0, 3)
    : local.citations;
  const handled = local.handledObjection || (Boolean(profile.objections) && json.handled_objection === true);
  return {
    say: ensureNotGuaranteed(compliance.say, intent === "pitch" || profile.application_status === "started"),
    profile: recommended ? { ...profile, preferred_card: profile.preferred_card ?? recommended } : profile,
    recommendedCard: recommended,
    intent,
    prompt,
    handledObjection: handled,
    citations: citations.length ? citations : local.citations,
    end: local.end || intent === "goodbye",
  };
}

function applyModelProfile(base: Profile, raw: unknown): Profile {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return base;
  const source = raw as Record<string, unknown>;
  const patch: Partial<Profile> = {};
  for (const key of ["name", "email", "phone", "monthly_spend", "top_categories", "travel_frequency", "employment", "housing", "goal", "notes", "callback_window"] as const) {
    if (base[key]) continue;
    const value = source[key];
    if (typeof value === "string" && value.trim()) patch[key] = clip(value);
  }
  if (!base.income_band && typeof source.income_band === "string" && INCOME.has(source.income_band)) patch.income_band = source.income_band;
  if (!base.credit_band && typeof source.credit_band === "string" && CREDIT.has(source.credit_band)) patch.credit_band = source.credit_band;
  if (!base.fee_preference && (source.fee_preference === "avoid" || source.fee_preference === "open")) patch.fee_preference = source.fee_preference;
  if (typeof source.interest_level === "string" && ["curious", "interested", "ready", "declined"].includes(source.interest_level)) {
    patch.interest_level = source.interest_level;
  }
  if (source.application_status === "started") patch.application_status = "started";
  if (typeof source.objections === "string" && source.objections.trim()) patch.objections = clip(source.objections, 80);
  if (typeof source.preferred_card === "string" && isCard(source.preferred_card) && cardAllowed(source.preferred_card, { ...base, ...patch, application_status: patch.application_status ?? base.application_status })) {
    patch.preferred_card = source.preferred_card;
  }
  return mergeProfile(base, patch);
}

function lastPrompt(messages: { role: string; meta?: { prompt?: string | null } | null }[]): Prompt | null {
  for (let index = messages.length - 1; index >= 0; index -= 1) {
    const message = messages[index];
    if (message.role !== "assistant") continue;
    const prompt = message.meta && "prompt" in message.meta ? message.meta.prompt : null;
    return typeof prompt === "string" && PROMPTS.has(prompt as Prompt) ? (prompt as Prompt) : null;
  }
  return "goal";
}

function isCard(value: string): value is CardId {
  return value === "everyday" || value === "roam" || value === "reserve" || value === "path" || value === "ledger";
}
