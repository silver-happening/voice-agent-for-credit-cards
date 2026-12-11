import type { CardId, Profile } from "./types";

export type Recommendation = {
  card: CardId | null;
  conflict: "fee-and-abroad" | null;
  confidence: "high" | "none";
};

const THIN = new Set(["building", "poor"]);

export function recommend(profile: Profile): Recommendation {
  const blob = [profile.goal, profile.top_categories, profile.notes, profile.employment, profile.travel_frequency]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
  const signals = [
    profile.goal,
    profile.top_categories,
    profile.credit_band,
    profile.employment,
    profile.fee_preference,
    profile.travel_frequency,
  ].filter(Boolean).length;
  if (!blob && signals === 0) return { card: null, conflict: null, confidence: "none" };

  const abroad = blob.includes("international") || blob.includes("abroad") || /foreign/.test(blob);
  const thin = THIN.has(profile.credit_band ?? "");
  if (abroad && profile.fee_preference === "avoid" && !thin && profile.employment !== "student") {
    return { card: "roam", conflict: "fee-and-abroad", confidence: "high" };
  }

  const scores = (Object.keys(SCORE) as CardId[]).map((id) => ({ id, score: SCORE[id](profile, blob) }));
  scores.sort((a, b) => b.score - a.score);
  const best = scores[0];
  if (!best || best.score < 4) return { card: null, conflict: null, confidence: "none" };
  if (!cardAllowed(best.id, profile)) {
    const fallback = scores.find((item) => item.score >= 4 && cardAllowed(item.id, profile));
    if (!fallback) return { card: thin ? "path" : null, conflict: null, confidence: thin ? "high" : "none" };
    return { card: fallback.id, conflict: null, confidence: "high" };
  }
  return { card: best.id, conflict: null, confidence: "high" };
}

export function cardAllowed(card: CardId, profile: Profile): boolean {
  const thin = THIN.has(profile.credit_band ?? "");
  if (thin && card !== "path" && card !== "everyday") return false;
  if (profile.credit_band === "fair" && card === "reserve") return false;
  return true;
}

const SCORE: Record<CardId, (profile: Profile, blob: string) => number> = {
  path: (profile, blob) => {
    let score = 0;
    if (profile.employment === "student" || profile.credit_band === "building" || /build credit|first card|thin/.test(blob)) {
      score += 8;
    } else score -= 3;
    if (profile.preferred_card === "path") score += 4;
    return score;
  },
  ledger: (profile, blob) => {
    let score = 0;
    if (profile.employment === "business" || /business|advertising|shipping|office/.test(blob)) score += 8;
    else score -= 2;
    if (profile.preferred_card === "ledger") score += 4;
    if (THIN.has(profile.credit_band ?? "")) score -= 6;
    return score;
  },
  reserve: (profile, blob) => {
    let score = 0;
    if (/lounge/.test(blob)) score += 9;
    if (/premium/.test(blob)) score += 3;
    if (profile.travel_frequency === "often") score += 3;
    if (profile.credit_band === "excellent") score += 3;
    if (profile.fee_preference === "avoid" || profile.credit_band === "fair" || THIN.has(profile.credit_band ?? "")) score -= 8;
    if (profile.preferred_card === "reserve") score += 4;
    return score;
  },
  roam: (profile, blob) => {
    let score = 0;
    if (/travel|flight|miles|hotel|dining|international/.test(blob)) score += 5;
    if (profile.travel_frequency === "often" || profile.travel_frequency === "sometimes") score += 2;
    if (/lounge/.test(blob)) score -= 2;
    if (profile.credit_band === "good" || profile.credit_band === "excellent") score += 2;
    if (profile.fee_preference === "avoid") score -= 2;
    if (THIN.has(profile.credit_band ?? "")) score -= 6;
    if (profile.preferred_card === "roam") score += 4;
    return score;
  },
  everyday: (profile, blob) => {
    let score = 0;
    if (/grocer|gas|everyday|cash back|shopping|dining/.test(blob) || profile.fee_preference === "avoid") score += 5;
    if (profile.fee_preference === "avoid") score += 2;
    if (profile.credit_band === "fair" || profile.credit_band === "good" || profile.credit_band === "excellent") score += 2;
    if (profile.credit_band === "building") score -= 1;
    if (profile.preferred_card === "everyday") score += 4;
    return score;
  },
};
