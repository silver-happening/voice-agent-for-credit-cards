import { CARDS, cardById, type Card } from "./catalog";
import { detectObjection, extractSignals } from "./extract";
import { learnedFields, mergeProfile } from "./profile";
import { cardAllowed, recommend } from "./recommend";
import { retrieveFaqs } from "./retrieve";
import { ensureNotGuaranteed, isQuestion } from "./text";
import { emptyProfile, type CardId, type Intent, type Profile, type Prompt } from "./types";

export type AgentTurn = {
  say: string;
  profile: Profile;
  recommendedCard: CardId | null;
  intent: Intent;
  prompt: Prompt | null;
  handledObjection: boolean;
  citations: string[];
  end: boolean;
};

export type AgentState = {
  profile: Profile;
  lastPrompt: Prompt | null;
};

const CARD_MENTIONS: [RegExp, CardId][] = [
  [/\beveryday\b|\bcash back card\b/i, "everyday"],
  [/\broam\b|\btravel card\b/i, "roam"],
  [/\breserve\b/i, "reserve"],
  [/\bpath\b|\bstudent card\b/i, "path"],
  [/\bledger\b|\bbusiness card\b/i, "ledger"],
];

export function handleTurn(state: AgentState, rawText: string, options?: { sensitive?: boolean }): AgentTurn {
  const text = rawText.trim();
  const before = state.profile ?? emptyProfile();
  if (!text) return reply(before, "I didn't catch that. Could you say it once more?", "discover", state.lastPrompt, null);

  if (options?.sensitive || text.includes("[redacted]") || /\b(?:social security|ssn)\b/i.test(text)) {
    return reply(
      before,
      "Please don't share a Social Security number, a card number, or an account number. I don't store those. A name and a phone or email are enough if you want a callback or a sample application.",
      "refuse-sensitive",
      "contact",
      (before.preferred_card as CardId | null) ?? null,
    );
  }

  const signals = extractSignals(text);
  if (state.lastPrompt === "callback" && !signals.callback_window) {
    const short = text.replace(/[.?!]/g, "").trim();
    if (short.length > 2 && short.length < 80 && !isQuestion(text)) signals.callback_window = short;
  }
  if (state.lastPrompt === "apply-or-callback" && /^(yes|yeah|sure|ok|okay|please)$/i.test(text.trim())) {
    signals.interest_level = signals.interest_level ?? "interested";
  }
  let profile = mergeProfile(before, signals);
  const objection = signals.objection ?? detectObjection(text);
  const recommendation = recommend(profile);
  const named = mentionedCards(text);

  if (isGoodbye(text)) {
    return reply(profile, goodbye(profile), "goodbye", null, profile.preferred_card as CardId | null, { end: true });
  }

  if (objection && !isPureFeeQuestion(text)) {
    return answerObjection(profile, objection, recommendation.card);
  }

  if (named.length >= 2 && (/compare|versus|\bvs\b|difference|or the/i.test(text) || isQuestion(text))) {
    return explainCompare(profile, named[0], named[1]);
  }

  const wantsMatch = /which card|what card|recommend|best card|right card|good fit/i.test(text);
  if (isQuestion(text) && !wantsMatch && !signals.wantsApply && !signals.wantsCallback) {
    const explained = answerQuestion(profile, text, named[0] ?? (profile.preferred_card as CardId | null));
    if (explained) return explained;
  }

  const slotAnswer =
    state.lastPrompt === "name" ||
    state.lastPrompt === "contact" ||
    state.lastPrompt === "income" ||
    state.lastPrompt === "housing" ||
    state.lastPrompt === "callback";
  const choosing =
    signals.wantsApply ||
    signals.wantsCallback ||
    signals.interest_level === "interested" ||
    signals.interest_level === "ready" ||
    signals.interest_level === "declined" ||
    learnedFields(before, profile).some((key) =>
      ["name", "email", "phone", "income_band", "housing", "callback_window"].includes(key),
    ) ||
    (slotAnswer && !isQuestion(text)) ||
    (state.lastPrompt === "apply-or-callback" && /^(yes|yeah|sure|apply|application|callback|call)\b/i.test(text.trim()));

  if (choosing) {
    const captured = answerCapture(profile, signals, recommendation.card);
    if (captured) {
      if (recommendation.card && cardAllowed(recommendation.card, captured.profile)) {
        captured.profile = mergeProfile(captured.profile, { preferred_card: recommendation.card });
        captured.recommendedCard = recommendation.card;
      }
      return captured;
    }
  }

  if (recommendation.confidence === "high" && recommendation.card) {
    profile = mergeProfile(profile, { preferred_card: recommendation.card, interest_level: profile.interest_level ?? "curious" });
    return pitch(profile, recommendation.card, recommendation.conflict);
  }

  return discover(profile, state.lastPrompt);
}

function answerObjection(profile: Profile, objection: string, suggested: CardId | null): AgentTurn {
  const current = cardById(profile.preferred_card) ?? CARDS.everyday;
  const nextCard = suggested && cardAllowed(suggested, profile) ? suggested : current.id;
  const next = mergeProfile(profile, { objections: objection, preferred_card: nextCard, fee_preference: objection === "fee" ? "avoid" : profile.fee_preference });
  const alternative = CARDS.everyday;
  let say: string;
  if (objection === "fee") {
    if (current.annualFeeUsd === 0) {
      say = `${current.name} already has no annual fee. Rewards are ${current.rewards}. The purchase APR is ${current.apr}. If you want lounge access or no foreign transaction fee, ${CARDS.roam.name} is ${CARDS.roam.annualFee}, and ${CARDS.reserve.name} is ${CARDS.reserve.annualFee}. Do you want to stay with the no-fee card?`;
    } else {
      say = `${current.name} has an annual fee of ${current.annualFee}. ${current.id === "reserve" ? "The airline credit is up to $300, and it only helps if you would spend that with airlines anyway. " : ""}If you would rather pay no annual fee, ${alternative.name} is ${alternative.annualFee} and pays ${alternative.rewards}. Which way do you want to go?`;
    }
  } else if (objection === "apr") {
    say = `The purchase APR on ${current.name} is ${current.apr}. If you pay the statement in full during the grace period, new purchases are not charged interest. A card is a poor way to borrow. Do you usually pay in full?`;
  } else if (objection === "approval") {
    say = `I can't promise an approval. ${current.credit} If your history is still thin, ${CARDS.path.name} is built for that: annual fee ${CARDS.path.annualFee}, and ${CARDS.path.rewards}. Approval is not guaranteed either way. Do you want to look at Path?`;
  } else if (objection === "existing-card") {
    say = "Keeping a card you already have is reasonable, and a Halcyon application would not close it. A second card is only useful if it earns on a category you miss today, or if it drops a fee you pay now. What is the gap, if any?";
  } else if (objection === "privacy") {
    say = "On this call I store only what you choose to tell me: a spend picture, and if you want a next step, a name and a phone or email. I will not ask for a Social Security number or a full account number. The record stays with this browser session. What would you like to do?";
  } else if (objection === "hard-pull") {
    say = "A real application can create a hard inquiry, which may nudge a score down for a short time. This demo does not pull credit. I can keep explaining the card, or set a callback so you decide later. Which do you prefer?";
  } else {
    say = "Understood. I won't push. If you want a callback later, tell me when. Otherwise we can stop here.";
  }
  const prompt: Prompt | null = objection === "not-interested" ? "callback" : "apply-or-callback";
  return reply(next, ensureNotGuaranteed(say, objection === "approval"), "objection", prompt, nextCard, { handledObjection: true });
}

function answerCapture(
  profile: Profile,
  signals: { wantsApply?: boolean; wantsCallback?: boolean },
  suggested: CardId | null,
): AgentTurn | null {
  const card = cardById(suggested ?? profile.preferred_card);
  const ack = acknowledge(profile);
  const lead = [ack, card ? `We're talking about ${card.name}.` : ""].filter(Boolean).join(" ");

  if (signals.wantsApply || profile.interest_level === "ready") {
    if (!profile.name) return reply(profile, `${lead} Who should I put on the sample application?`.trim(), "capture", "name", card?.id ?? null);
    if (!profile.email && !profile.phone) {
      return reply(profile, `${lead} What phone number or email should we use?`.trim(), "capture", "contact", card?.id ?? null);
    }
    if (!profile.income_band) {
      return reply(profile, `${lead} Which income band is closest: under $40,000, $40,000 to $75,000, $75,000 to $150,000, or over $150,000?`.trim(), "capture", "income", card?.id ?? null);
    }
    const started = mergeProfile(profile, { application_status: "started", interest_level: "ready" });
    const contact = profile.email ?? profile.phone;
    const say = `${ack} I have started the sample application for ${started.name} on ${card?.name ?? "the card we discussed"}. Contact is ${contact}. Income band is ${started.income_band}.${started.housing ? ` Housing is ${started.housing}.` : ""} Nothing is submitted to a lender. Approval is not guaranteed.`;
    return reply(started, say, "capture", null, card?.id ?? null);
  }

  if (signals.wantsCallback || profile.callback_window) {
    if (!profile.email && !profile.phone) {
      return reply(profile, `${lead} What phone number or email should the callback use?`.trim(), "capture", "contact", card?.id ?? null);
    }
    if (!profile.callback_window) {
      return reply(profile, `${lead} When should we call? Tomorrow afternoon, or another window you name.`.trim(), "capture", "callback", card?.id ?? null);
    }
    const say = `${ack} Callback set for ${profile.callback_window} at ${profile.phone ?? profile.email}. It stays on this call record and is not sent to a call center. I can also start a sample application if you want. Approval is not guaranteed.`;
    return reply(mergeProfile(profile, { interest_level: profile.interest_level === "ready" ? "ready" : "interested" }), say, "capture", "apply-or-callback", card?.id ?? null);
  }

  if (profile.interest_level === "interested" || profile.interest_level === "declined") {
    if (profile.interest_level === "declined") {
      return reply(profile, "Understood. If a callback would be useful later, tell me when. Otherwise we can stop.", "capture", "callback", card?.id ?? null);
    }
    const say = `${lead} I can start a sample application or set a callback. Which do you want?`.trim();
    return reply(profile, say, "capture", "apply-or-callback", card?.id ?? null);
  }

  if (lead.trim()) {
    return reply(profile, `${lead} What should we do next: keep comparing, start a sample application, or set a callback?`.trim(), "capture", "apply-or-callback", card?.id ?? null);
  }
  return null;
}

function answerQuestion(profile: Profile, text: string, focus: CardId | null): AgentTurn | null {
  const hits = retrieveFaqs(text);
  const facet = detectFacet(text);
  const card = focus ? cardById(focus) : null;
  if (facet && card && (!hits[0] || hits[0].score < 6)) {
    return reply(profile, facetAnswer(card, facet), "explain", "apply-or-callback", card.id, {
      citations: [facetCitation(facet)],
    });
  }
  if (!hits[0]) {
    if (facet && card) {
      return reply(profile, facetAnswer(card, facet), "explain", "apply-or-callback", card.id, {
        citations: [facetCitation(facet)],
      });
    }
    return null;
  }
  const top = hits[0].entry;
  const follow = " I can match a card to your spend, or stay on the details.";
  return reply(profile, `${top.answer}${follow}`, "faq", profile.preferred_card ? "apply-or-callback" : "goal", (profile.preferred_card as CardId | null) ?? card?.id ?? null, {
    citations: hits.map((hit) => hit.entry.id),
  });
}

function pitch(profile: Profile, id: CardId, conflict: "fee-and-abroad" | null): AgentTurn {
  const card = CARDS[id];
  let say: string;
  if (conflict === "fee-and-abroad") {
    say = `You want to avoid fees abroad, and you also want no annual fee. ${CARDS.roam.name} has no foreign transaction fee, with an annual fee of ${CARDS.roam.annualFee}. ${CARDS.everyday.name} is ${CARDS.everyday.annualFee} a year and charges a ${CARDS.everyday.ftf} foreign transaction fee. If the trips are outside the country, Roam usually costs less after a few thousand dollars abroad. Do you want the travel card or the no-annual-fee card?`;
  } else {
    say = `${fitReason(profile, card)} ${card.name} is the one I would walk through. ${card.rewards}. The annual fee is ${card.annualFee}. The purchase APR is ${card.apr}. ${card.intro} ${card.credit} I can go deeper on rewards, fees, or eligibility, or we can start an application or a callback.`;
  }
  return reply(profile, ensureNotGuaranteed(say, true), "pitch", "apply-or-callback", id);
}

function explainCompare(profile: Profile, a: CardId, b: CardId): AgentTurn {
  const left = CARDS[a];
  const right = CARDS[b];
  const say = `${left.name}: annual fee ${left.annualFee}, ${left.rewards}. Foreign transaction fee ${left.ftf}. ${left.credit} ${right.name}: annual fee ${right.annualFee}, ${right.rewards}. Foreign transaction fee ${right.ftf}. ${right.credit} Approval is not guaranteed on either. Which of those costs matters more?`;
  return reply(profile, say, "explain", "fee", left.id, { citations: ["annual-fees", "rewards-earn-redeem"] });
}

function discover(profile: Profile, lastPrompt: Prompt | null): AgentTurn {
  if (!profile.goal && !profile.top_categories && !profile.employment) {
    return reply(
      profile,
      lastPrompt === "goal"
        ? "Cash back, travel, building credit, or business spend: which of those is closest?"
        : "What should the card help with: cash back, travel, building credit, or business spend?",
      "discover",
      "goal",
      null,
    );
  }
  if (!profile.top_categories && profile.employment !== "student") {
    return reply(profile, "Where does most of the monthly spend go? Groceries, dining, travel, gas, or something else?", "discover", "categories", null);
  }
  if (!profile.fee_preference && profile.employment !== "student" && profile.employment !== "business") {
    return reply(profile, "Do you want to avoid an annual fee, or is a fee fine if the rewards cover it?", "discover", "fee", null);
  }
  if (!profile.credit_band) {
    return reply(profile, "How would you describe your credit history: excellent, good, fair, or still building?", "discover", "credit", null);
  }
  return reply(profile, "Tell me a bit more about a typical month of spend, and I will name a card.", "discover", "categories", null);
}

function goodbye(profile: Profile): string {
  if (profile.application_status === "started") {
    return `Thanks for your time. The sample application for ${profile.name ?? "you"} is marked started, and nothing was sent to a lender. Approval is not guaranteed.`;
  }
  if (profile.callback_window) {
    return `Thanks for your time. I have a callback for ${profile.callback_window}. This was a sample conversation, not a credit offer.`;
  }
  return "Thanks for your time. This was a sample conversation, not a credit offer. Approval is never guaranteed.";
}

function acknowledge(profile: Profile): string {
  const bits: string[] = [];
  if (profile.name) bits.push(profile.name);
  if (profile.email) bits.push(profile.email);
  if (profile.phone) bits.push(profile.phone);
  if (profile.income_band) bits.push(`income ${profile.income_band}`);
  if (profile.callback_window) bits.push(`callback ${profile.callback_window}`);
  if (!bits.length) return "";
  return `I have ${bits.join(", ")}.`;
}

function fitReason(profile: Profile, card: Card): string {
  if (card.id === "path") return "You are building credit, so a first card with no annual fee is the right place to start.";
  if (card.id === "ledger") return "The spend you described sits in business categories.";
  if (card.id === "reserve") return "You travel often and you want lounge access, so the premium card is the one to pressure-test.";
  if (card.id === "roam") return "Travel shows up in what you described.";
  if (card.id === "everyday" && profile.fee_preference === "avoid") return "You want everyday rewards without an annual fee.";
  if (card.id === "everyday") return "Everyday spend is the pattern here.";
  if (profile.fee_preference === "avoid") return "You want the rewards without an annual fee.";
  return "From what you have told me,";
}

function facetAnswer(card: Card, facet: Facet): string {
  if (facet === "fees") {
    return `${card.name}: the annual fee is ${card.annualFee}. The purchase APR is ${card.apr}. ${card.intro} The foreign transaction fee is ${card.ftf}. The late fee is ${card.lateFee}. Approval is not guaranteed.`;
  }
  if (facet === "rewards") return `${card.name}: ${card.rewards}. Approval is not guaranteed.`;
  if (facet === "eligibility") return `${card.name}: ${card.credit} Approval is not guaranteed. Income, existing debt, and history all sit in a real review. This demo does not decide.`;
  if (facet === "ftf") return `${card.name} foreign transaction fee: ${card.ftf}. ${CARDS.roam.name}, ${CARDS.reserve.name}, and ${CARDS.ledger.name} charge none. ${CARDS.everyday.name} and ${CARDS.path.name} charge 3 percent.`;
  return `${card.name}: ${card.perks} ${card.rewards}. The annual fee is ${card.annualFee}. Approval is not guaranteed.`;
}

type Facet = "fees" | "rewards" | "eligibility" | "ftf" | "perks";

function detectFacet(text: string): Facet | null {
  if (/foreign transaction|abroad|overseas/i.test(text)) return "ftf";
  if (/eligib|who can|qualify|credit score|credit history/i.test(text)) return "eligibility";
  if (/reward|cash back|miles|points|redeem/i.test(text)) return "rewards";
  if (/annual fee|\bapr\b|interest rate|late fee|how much/i.test(text)) return "fees";
  if (/lounge|perk|benefit|travel credit/i.test(text)) return "perks";
  return null;
}

function facetCitation(facet: Facet): string {
  if (facet === "fees") return "annual-fees";
  if (facet === "rewards") return "rewards-earn-redeem";
  if (facet === "eligibility") return "eligibility";
  if (facet === "ftf") return "foreign-transaction-fee";
  return "lounge-and-travel-credit";
}

function mentionedCards(text: string): CardId[] {
  const found: CardId[] = [];
  for (const [pattern, id] of CARD_MENTIONS) {
    if (pattern.test(text) && !found.includes(id)) found.push(id);
  }
  return found;
}

function isGoodbye(text: string): boolean {
  return /^(bye|goodbye|that(?:'| i)s all|thanks,? that(?:'| i)s (?:all|it)|end the call)\b/i.test(text.trim());
}

function isPureFeeQuestion(text: string): boolean {
  return isQuestion(text) && /what|how much|explain/i.test(text) && !/too high|too expensive|don't want|do not want/i.test(text);
}

function reply(
  profile: Profile,
  say: string,
  intent: Intent,
  prompt: Prompt | null,
  recommendedCard: CardId | null,
  extra?: { handledObjection?: boolean; citations?: string[]; end?: boolean },
): AgentTurn {
  return {
    say,
    profile,
    recommendedCard,
    intent,
    prompt,
    handledObjection: extra?.handledObjection ?? false,
    citations: extra?.citations ?? [],
    end: extra?.end ?? false,
  };
}
