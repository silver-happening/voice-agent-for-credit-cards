export const OUTCOMES: Record<string, string> = {
  application: "Application started",
  callback: "Callback set",
  interested: "Interest captured",
  objection: "Objection open",
  explained: "Features explained",
  pitched: "Card pitched",
  abandoned: "Ended early",
  discovery: "Still discovering",
};

export function outcomeLabel(value: string | null | undefined): string {
  if (!value) return "In progress";
  return OUTCOMES[value] ?? value;
}

export function percent(value: number | null | undefined): string {
  if (value == null) return "—";
  return `${Math.round(value * 100)}%`;
}

export function when(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { month: "short", day: "numeric", hour: "numeric", minute: "2-digit" });
}
