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

export const DEMO_PERSONAS = demoPersonas as DemoPersona[];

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
    return body.personas;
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
