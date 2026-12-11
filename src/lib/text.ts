const BANNED = [
  /guaranteed approval/i,
  /you(?:'re| are) approved/i,
  /\bno credit check\b/i,
  /100%\s*approval/i,
  /definitely approve/i,
  /approval is guaranteed/i,
];

export function redactSensitive(text: string): { text: string; sensitive: boolean } {
  const sensitive =
    /\b\d{3}-\d{2}-\d{4}\b/.test(text) ||
    /\b(?:social security|ssn)\b/i.test(text) ||
    /\b(?:\d[ -]?){13,19}\b/.test(text);
  const cleaned = text
    .replace(/\b\d{3}-\d{2}-\d{4}\b/g, "[redacted]")
    .replace(/\b(?:\d[ -]?){13,19}\b/g, "[redacted]")
    .replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "")
    .trim();
  return { text: cleaned.slice(0, 1500), sensitive };
}

export function isQuestion(text: string): boolean {
  const trimmed = text.trim();
  if (trimmed.includes("?")) return true;
  return /^(what|what's|whats|how|when|why|who|does|do|is|are|can|could|should|will|explain|tell me|walk me)\b/i.test(
    trimmed,
  );
}

export function tokenize(text: string): string[] {
  const stop = new Set([
    "a", "an", "the", "on", "of", "to", "and", "or", "for", "is", "are", "do", "does",
    "what", "whats", "what's", "how", "when", "why", "who", "i", "my", "me", "you",
    "card", "cards", "halcyon", "please", "tell", "about", "with", "that", "this",
    "it", "in", "if", "can", "could", "would", "should", "just", "your",
  ]);
  return text
    .toLowerCase()
    .replace(/[^a-z0-9%$.\s-]/g, " ")
    .split(/\s+/)
    .map((token) => token.replace(/^[.$]+|[.$]+$/g, ""))
    .filter((token) => token.length > 2 && !stop.has(token));
}

export function complianceCheck(say: string): { say: string; blocked: boolean } {
  if (!BANNED.some((pattern) => pattern.test(say))) return { say, blocked: false };
  return {
    blocked: true,
    say: "I need to correct that. Approval is not guaranteed, and the terms depend on a credit review. I can explain fees, rewards, and eligibility from the Halcyon card guide.",
  };
}

export function ensureNotGuaranteed(say: string, needed: boolean): string {
  if (!needed) return say;
  if (/not guaranteed|never guaranteed/i.test(say)) return say;
  return `${say.trim()} Approval is not guaranteed.`;
}

export function clip(value: string, max = 160): string {
  const clean = value.replace(/\s+/g, " ").trim();
  return clean.length > max ? clean.slice(0, max) : clean;
}
