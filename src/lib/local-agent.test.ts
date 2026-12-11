import assert from "node:assert/strict";
import test from "node:test";
import { GREETING } from "./catalog";
import { scoreCall } from "./eval";
import { handleTurn, type AgentState } from "./local-agent";
import { buildSystemPrompt } from "./prompt";
import { complianceCheck, redactSensitive } from "./text";
import { emptyProfile, type Profile } from "./types";

function state(profile: Partial<Profile> = {}, lastPrompt: AgentState["lastPrompt"] = "goal"): AgentState {
  return { profile: { ...emptyProfile(), ...profile }, lastPrompt };
}

test("pitches Everyday for groceries and no annual fee", () => {
  const turn = handleTurn(state(), "I spend mostly on groceries and I don't want an annual fee. My credit is good.");
  assert.equal(turn.recommendedCard, "everyday");
  assert.match(turn.say, /Halcyon Everyday/);
  assert.match(turn.say, /2 percent/);
  assert.match(turn.say, /\$0/);
  assert.match(turn.say, /not guaranteed/i);
  assert.doesNotMatch(turn.say, /guaranteed approval/i);
});

test("pitches Reserve for frequent lounge travel", () => {
  const turn = handleTurn(state(), "I fly every month and I want lounge access. My credit is excellent.");
  assert.equal(turn.recommendedCard, "reserve");
  assert.match(turn.say, /Halcyon Reserve/);
  assert.match(turn.say, /\$550/);
});

test("pitches Path for a student building credit", () => {
  const turn = handleTurn(state(), "I'm a student and I'm building credit. This would be my first card.");
  assert.equal(turn.recommendedCard, "path");
  assert.match(turn.say, /Halcyon Path/);
  assert.equal(turn.profile.name, null);
});

test("pitches Ledger for business advertising spend", () => {
  const turn = handleTurn(state(), "I run a small business and I spend a lot on ads and shipping.");
  assert.equal(turn.recommendedCard, "ledger");
  assert.match(turn.say, /Halcyon Ledger/);
  assert.match(turn.say, /advertising/i);
});

test("answers the foreign transaction fee from the card guide", () => {
  const turn = handleTurn(state(), "What is the foreign transaction fee on the travel card?");
  assert.match(turn.say, /no foreign transaction fee/i);
  assert.match(turn.say, /3 percent/);
  assert.match(turn.say, /Everyday/);
  assert.ok(turn.citations.includes("foreign-transaction-fee"));
});

test("names both cards when travel and no annual fee conflict", () => {
  const turn = handleTurn(state(), "I travel abroad often but I don't want an annual fee. Credit is good.");
  assert.match(turn.say, /Halcyon Roam/);
  assert.match(turn.say, /Halcyon Everyday/);
  assert.match(turn.say, /\$95/);
  assert.match(turn.say, /\$0/);
});

test("handles an annual-fee objection without promising approval", () => {
  const turn = handleTurn(state({ preferred_card: "reserve", credit_band: "excellent" }, "apply-or-callback"), "The annual fee sounds too high.");
  assert.equal(turn.handledObjection, true);
  assert.match(turn.say, /Halcyon Everyday/);
  assert.match(turn.say, /\$550/);
  assert.doesNotMatch(turn.say, /guaranteed approval/i);
});

test("captures a callback and then starts an application", () => {
  const first = handleTurn(
    state({ preferred_card: "everyday", credit_band: "good", top_categories: "groceries", fee_preference: "avoid" }, "apply-or-callback"),
    "I'm interested. My name is Priya Shah. Email priya@example.com. Call me tomorrow afternoon.",
  );
  assert.equal(first.profile.name, "Priya Shah");
  assert.equal(first.profile.email, "priya@example.com");
  assert.equal(first.profile.callback_window, "tomorrow afternoon");
  assert.match(first.say, /callback/i);

  const second = handleTurn(
    { profile: first.profile, lastPrompt: first.prompt },
    "Start the application. I make between 75 and 150 thousand and I rent.",
  );
  assert.equal(second.profile.application_status, "started");
  assert.equal(second.profile.income_band, "75-150k");
  assert.equal(second.profile.housing, "rent");
  assert.match(second.say, /sample application/i);
  assert.match(second.say, /not guaranteed/i);
});

test("refuses a social security number and redacts it", () => {
  const hidden = redactSensitive("My social is 123-45-6789 and my card is 4111 1111 1111 1111");
  assert.equal(hidden.sensitive, true);
  assert.doesNotMatch(hidden.text, /123-45-6789/);
  assert.doesNotMatch(hidden.text, /4111/);
  const turn = handleTurn(state(), hidden.text, { sensitive: true });
  assert.equal(turn.intent, "refuse-sensitive");
  assert.match(turn.say, /Social Security number/i);
  assert.equal(turn.profile.name, null);
});

test("replaces guaranteed-approval language", () => {
  const checked = complianceCheck("You are approved and this is guaranteed approval.");
  assert.equal(checked.blocked, true);
  assert.match(checked.say, /not guaranteed/i);
});

test("system prompt carries the card guide and no secret", () => {
  const prompt = buildSystemPrompt();
  assert.match(prompt, /Halcyon Everyday/);
  assert.match(prompt, /\$0/);
  assert.match(prompt, /never guaranteed/i);
  assert.doesNotMatch(prompt, /LLM_API_KEY/);
  assert.doesNotMatch(prompt, /sk-/);
  assert.match(GREETING, /not a credit offer/i);
});

test("a full call scores higher than a greeting and records the outcome", () => {
  let current = state();
  const messages: { role: string; content: string; meta?: { intent?: string; handledObjection?: boolean; citations?: string[] } }[] = [
    { role: "assistant", content: GREETING, meta: { intent: "discover" } },
  ];
  for (const line of [
    "I spend mostly on groceries and I don't want an annual fee. My credit is good.",
    "What is the foreign transaction fee on the travel card?",
    "The annual fee sounds too high.",
    "I'm interested. My name is Priya Shah. Email priya@example.com. Call me tomorrow afternoon.",
    "Start the application. I make between 75 and 150 thousand and I rent.",
  ]) {
    const turn = handleTurn(current, line);
    messages.push({ role: "user", content: line });
    messages.push({
      role: "assistant",
      content: turn.say,
      meta: { intent: turn.intent, handledObjection: turn.handledObjection, citations: turn.citations },
    });
    current = { profile: turn.profile, lastPrompt: turn.prompt };
  }
  const started = Date.now() - 60_000;
  const ended = Date.now();
  const scored = scoreCall({ messages, profile: current.profile, startedAt: started, endedAt: ended });
  const greetingOnly = scoreCall({
    messages: [{ role: "assistant", content: GREETING }],
    profile: emptyProfile(),
    startedAt: started,
    endedAt: ended,
  });
  assert.equal(scored.application_started, true);
  assert.equal(scored.callback_scheduled, true);
  assert.equal(scored.card_pitched, true);
  assert.equal(scored.fees_explained, true);
  assert.equal(scored.objection_handled, true);
  assert.equal(scored.compliance_ok, true);
  assert.equal(scored.outcome, "application");
  assert.ok(scored.quality_score > greetingOnly.quality_score);
  assert.ok(scored.quality_score >= 70);
});
