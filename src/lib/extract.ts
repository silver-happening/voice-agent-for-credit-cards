import type { Profile } from "./types";

const NAME_STOP = new Set([
  "a", "an", "the", "not", "just", "really", "very", "so", "still", "looking", "trying",
  "hoping", "interested", "worried", "spending", "calling", "wondering", "here", "good",
  "fine", "ready", "unsure", "student", "retired", "employed", "self", "email", "e-mail",
  "at", "fair", "excellent", "building", "poor", "bad", "ok", "okay", "yes", "no",
]);

export type Extraction = Partial<Profile> & {
  objection?: string;
  wantsApply?: boolean;
  wantsCallback?: boolean;
  abroad?: boolean;
};

export function extractSignals(text: string): Extraction {
  const patch: Extraction = {};
  const lower = text.toLowerCase();

  const name = pullName(text);
  if (name) patch.name = name;

  const email = text.match(/[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/i);
  if (email) patch.email = email[0].toLowerCase();

  const phone = pullPhone(text);
  if (phone) patch.phone = phone;

  const income = pullIncome(lower);
  if (income) patch.income_band = income;

  const credit = pullCredit(lower);
  if (credit) patch.credit_band = credit;

  const categories = pullCategories(lower);
  if (categories.length) patch.top_categories = categories.join(", ");

  const travel = pullTravel(lower);
  if (travel) patch.travel_frequency = travel;

  const employment = pullEmployment(lower);
  if (employment) patch.employment = employment;

  const housing = pullHousing(lower);
  if (housing) patch.housing = housing;

  const spend = text.match(/(?:about|around|roughly)?\s*\$?\s*(\d{2,5})\s*(?:a|per)\s*month/i);
  if (spend) patch.monthly_spend = `$${spend[1]} a month`;

  if (/build(?:ing)? credit|first card|thin (?:file|credit)|new to credit/i.test(lower)) patch.goal = "build credit";
  else if (/cash ?back/i.test(lower)) patch.goal = "cash back";
  else if (/lounge|miles|travel reward/i.test(lower)) patch.goal = "travel rewards";
  else if (/business spend|for (?:my |the )?business/i.test(lower)) patch.goal = "business spend";

  if (
    /no annual fee|without an annual fee|do not want (?:an )?annual fee|don'?t want (?:an )?annual fee|zero annual|avoid the fee|fee is too high|fee sounds|too expensive|rather not pay a fee|no fee/i.test(
      lower,
    )
  ) {
    patch.fee_preference = "avoid";
  } else if (/don'?t mind (?:an |the )?annual fee|fee is fine|willing to pay|happy to pay a fee|premium card/i.test(lower)) {
    patch.fee_preference = "open";
  }

  if (/foreign|abroad|overseas|international/i.test(lower)) patch.abroad = true;

  const objection = detectObjection(text);
  if (objection) patch.objection = objection;

  if (/\b(start the application|start an application|sign me up|i want to apply|let'?s apply|begin the application)\b/i.test(lower)) {
    patch.wantsApply = true;
    patch.interest_level = "ready";
  } else if (/\b(i(?:'| a)?m interested|sounds good|i like this|i want this one|let'?s do (?:it|the)|go with that)\b/i.test(lower)) {
    patch.interest_level = "interested";
  }

  if (/\b(call me|callback|call back|schedule a call|have someone call)\b/i.test(lower)) patch.wantsCallback = true;

  const when = pullWhen(lower);
  if (when && (patch.wantsCallback || /\b(tomorrow|tonight|weekend|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b/i.test(lower))) {
    patch.callback_window = when;
  }

  if (/\b(not interested|no thanks|stop calling|i(?:'| a)?m good,? thanks)\b/i.test(lower)) {
    patch.interest_level = "declined";
    patch.objection = patch.objection ?? "not-interested";
  }

  const chosen = explicitCard(lower);
  if (chosen) patch.preferred_card = chosen;

  return patch;
}

export function detectObjection(text: string): string | null {
  const lower = text.toLowerCase();
  if (/\b(not interested|no thanks|stop calling)\b/i.test(lower)) return "not-interested";
  if (/already have|another card|existing card|don'?t need another/i.test(lower)) return "existing-card";
  if (/won'?t (?:get |be )?approved|bad credit|denied|worried about approval|might not qualify/i.test(lower)) return "approval";
  if (/hard pull|hard inquiry|don'?t want (?:a |another )?credit (?:check|pull|inquiry)/i.test(lower)) return "hard-pull";
  if (/privacy|sell my data|who sees this|don'?t want to share/i.test(lower)) return "privacy";
  if (/\bapr\b|interest rate|carrying a balance|too much interest/i.test(lower) && /high|worried|don'?t|hate|expensive|much/i.test(lower)) {
    return "apr";
  }
  if (
    /fee is (?:too )?(?:high|steep|much)|fee sounds|too expensive|can'?t justify the fee|not worth the (?:annual )?fee|annual fee is (?:too )?(?:high|steep|much)/i.test(
      lower,
    ) &&
    !/^what\b|^how\b/i.test(lower.trim())
  ) {
    return "fee";
  }
  return null;
}

function pullName(text: string): string | null {
  const patterns = [
    /\bmy name is\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+){0,2})/i,
    /\bthis is\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+){0,2})/i,
    /\bi'm\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+){0,2})/i,
    /\bi am\s+([a-z][a-z'-]+(?:\s+[a-z][a-z'-]+){0,2})/i,
  ];
  for (const pattern of patterns) {
    const match = text.match(pattern);
    const name = match ? cleanName(match[1]) : null;
    if (name) return name;
  }
  return null;
}

function cleanName(raw: string): string | null {
  const kept: string[] = [];
  for (const word of raw.split(/\s+/)) {
    if (NAME_STOP.has(word.toLowerCase())) break;
    kept.push(word);
  }
  if (!kept.length || NAME_STOP.has(kept[0].toLowerCase())) return null;
  return kept.map((word) => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase()).join(" ");
}

function pullPhone(text: string): string | null {
  const match = text.match(/(?:\+?1[\s.-]*)?(?:\(\d{3}\)|\d{3})[\s.-]*\d{3}[\s.-]*\d{4}/);
  if (!match) return null;
  const digits = match[0].replace(/\D/g, "");
  const local = digits.length === 11 && digits.startsWith("1") ? digits.slice(1) : digits;
  if (local.length !== 10) return null;
  return `(${local.slice(0, 3)}) ${local.slice(3, 6)}-${local.slice(6)}`;
}

function pullIncome(lower: string): string | null {
  if (/under\s*\$?\s*40|less than\s*\$?\s*40|below\s*\$?\s*40/.test(lower)) return "under-40k";
  if (/40\s*(?:to|-|and)\s*75/.test(lower)) return "40-75k";
  if (/75\s*(?:to|-|and)\s*150/.test(lower)) return "75-150k";
  if (/over\s*\$?\s*150|more than\s*\$?\s*150|above\s*\$?\s*150|150k\s*\+/.test(lower)) return "over-150k";
  const thousands = lower.match(/\$?\s*(\d{2,3})\s*k\b/);
  if (thousands) return bandFromThousands(Number(thousands[1]));
  const raw = lower.match(/(?:make|earn|income(?: is)?|salary(?: is)?)\s*\$?\s*(\d{4,6})/);
  if (raw) return bandFromThousands(Number(raw[1]) / 1000);
  return null;
}

function bandFromThousands(value: number): string {
  if (value < 40) return "under-40k";
  if (value < 75) return "40-75k";
  if (value <= 150) return "75-150k";
  return "over-150k";
}

function pullCredit(lower: string): string | null {
  if (/excellent credit|credit is excellent|credit'?s excellent|\b750\b|\b780\b|\b800\b/.test(lower)) return "excellent";
  if (/building credit|thin file|thin credit|no credit|limited credit|poor credit|bad credit/.test(lower)) return "building";
  if (/fair credit|credit is fair/.test(lower)) return "fair";
  if (/good credit|credit is good/.test(lower)) return "good";
  return null;
}

function pullCategories(lower: string): string[] {
  const rules: [RegExp, string][] = [
    [/grocer/, "groceries"],
    [/dining|restaurant/, "dining"],
    [/\bgas\b|fuel/, "gas"],
    [/flight|airline|\bfly\b/, "flights"],
    [/hotel/, "hotels"],
    [/lounge/, "lounges"],
    [/travel/, "travel"],
    [/advertis|\bads\b|marketing/, "advertising"],
    [/shipping|postage/, "shipping"],
    [/office/, "office"],
    [/shop|online/, "shopping"],
    [/foreign|abroad|overseas|international/, "international"],
  ];
  return rules.filter(([pattern]) => pattern.test(lower)).map(([, label]) => label);
}

function pullTravel(lower: string): string | null {
  if (/every month|each month|frequently|a lot of travel|weekly|several times a year|fly every/.test(lower)) return "often";
  if (/sometimes|a few times|occasionally|once or twice/.test(lower)) return "sometimes";
  if (/rarely|never travel|don'?t travel|no travel/.test(lower)) return "rarely";
  if (/abroad|overseas|international/.test(lower)) return "often";
  return null;
}

function pullEmployment(lower: string): string | null {
  if (/\bstudent\b/.test(lower)) return "student";
  if (/business|freelance|self-employed|my company/.test(lower)) return "business";
  if (/retired/.test(lower)) return "retired";
  if (/employed|salary|\bjob\b/.test(lower)) return "employed";
  return null;
}

function pullHousing(lower: string): string | null {
  if (/\brent(?:ing)?\b/.test(lower)) return "rent";
  if (/\bmortgage\b/.test(lower)) return "mortgage";
  if (/\bown(?:ing)?\b/.test(lower)) return "own";
  return null;
}

function pullWhen(lower: string): string | null {
  const match = lower.match(
    /\b(tomorrow(?:\s+(?:morning|afternoon|evening))?|tonight|this afternoon|this morning|this weekend|next week|(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday)(?:\s+(?:morning|afternoon|evening))?)\b/,
  );
  return match ? match[1] : null;
}

function explicitCard(lower: string): string | null {
  if (!/\b(want|take|choose|go with|switch to|i'?ll take|let'?s do)\b/.test(lower)) return null;
  if (/\beveryday\b|\bcash back card\b/.test(lower)) return "everyday";
  if (/\broam\b|\btravel card\b/.test(lower)) return "roam";
  if (/\breserve\b/.test(lower)) return "reserve";
  if (/\bpath\b|\bstudent card\b/.test(lower)) return "path";
  if (/\bledger\b|\bbusiness card\b/.test(lower)) return "ledger";
  return null;
}
