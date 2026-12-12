const NATIONAL = /^[6-9]\d{9}$/;

/** `+91` and 10 digits, or null when the text is not an Indian mobile. */
export function indianMobileE164(raw: string): string | null {
  let digits = raw.replace(/\D/g, "");
  if (digits.startsWith("91") && digits.length === 12) digits = digits.slice(2);
  else if (digits.startsWith("0") && digits.length === 11)
    digits = digits.slice(1);
  if (!NATIONAL.test(digits)) return null;
  return `+91${digits}`;
}
