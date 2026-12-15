import demoPersonas from "./fixtures/demo-personas.json";

export type DemoSource = "existing_customer" | "web_lead" | "outbound_campaign";

export type DemoPersona = {
  persona_id: string;
  display_name: string;
  source: DemoSource;
  blurb: string;
  holds_hdfc_card: boolean;
  offer: { card_id: string; kind: "new_card" | "upgrade" | "fd_path" } | null;
  open_case: { type: "service" | "complaint"; summary: string } | null;
  dnd_banking: boolean;
  phone_e164?: string | null;
};

/** The caller types the picker offers, in this order. The rest stay in the data. */
export const SHOWN_PERSONA_IDS = [
  "retired-low-spend",
  "online-shopper",
  "homemaker",
  "student",
  "business-owner",
  "fee-objection",
] as const;

/** Keeps only the offered caller types, in the offered order. */
export function shownPersonas(list: DemoPersona[]): DemoPersona[] {
  return SHOWN_PERSONA_IDS.flatMap((id) =>
    list.filter((persona) => persona.persona_id === id),
  );
}

export const DEMO_PERSONAS = shownPersonas(demoPersonas as DemoPersona[]);

/** On unless `NEXT_PUBLIC_DEMO_PERSONAS_ENABLED=false`. */
export function demoPersonasEnabled(value: string | undefined): boolean {
  return value !== "false";
}

/** The list from the server. The bundled copy is used when it is not reachable. */
export async function loadPersonas(
  base: string,
  fetcher: typeof fetch = fetch,
): Promise<DemoPersona[]> {
  try {
    const response = await fetcher(`${base}/api/personas`);
    if (!response.ok) return DEMO_PERSONAS;
    const body = (await response.json()) as {
      available?: boolean;
      personas?: DemoPersona[];
    };
    if (!body.available || !body.personas?.length) return DEMO_PERSONAS;
    const shown = shownPersonas(body.personas);
    return shown.length > 0 ? shown : body.personas;
  } catch {
    return DEMO_PERSONAS;
  }
}

export function sourceLabel(source: DemoSource | "empty"): string {
  switch (source) {
    case "existing_customer":
      return "Existing customer";
    case "web_lead":
      return "Web lead";
    case "outbound_campaign":
      return "Outbound campaign";
    case "empty":
      return "New visitor";
  }
}

export function personaOptionLabel(persona: DemoPersona): string {
  return `${sourceLabel(persona.source)} — ${persona.display_name}`;
}

export function findPersona(
  personaId: string,
  list: DemoPersona[] = DEMO_PERSONAS,
): DemoPersona | null {
  return list.find((persona) => persona.persona_id === personaId) ?? null;
}

const PERSONA_TYPES: Record<string, string> = {
  "online-shopper": "Online shopper",
  "frequent-traveller": "Frequent traveller",
  "fee-objection": "Fee-conscious",
  "returning-caller": "Returning caller",
  "thin-file-gig": "Thin credit file",
  student: "Student",
  "already-has-cards": "Has other cards",
  "interest-and-score": "Credit score worries",
  "privacy-no-time": "Privacy-minded",
  "retired-low-spend": "Retired, low spend",
  homemaker: "Homemaker",
  "bad-experience": "Unhappy past customer",
  "faq-only": "Just has questions",
  "cold-new-caller": "Unknown caller",
  "nri-web-lead": "NRI lead",
  "senior-hindi": "Senior Hindi speaker",
  "business-owner": "Business owner",
  "impatient-short": "In a hurry",
  "holds-card-asks-second": "Wants second card",
};

/** What kind of caller this is, in three words or fewer. Never the person's name. */
export function personaType(persona: DemoPersona | null): string {
  if (!persona) return "New visitor";
  const known = PERSONA_TYPES[persona.persona_id];
  if (known) return known;
  const words = persona.persona_id.split(/[-_]+/).filter(Boolean).slice(0, 3);
  const text = words.join(" ");
  return text ? text[0].toUpperCase() + text.slice(1) : "Caller";
}
