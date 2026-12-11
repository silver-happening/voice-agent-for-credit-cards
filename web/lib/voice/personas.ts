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
};

export const DEMO_PERSONAS = demoPersonas as DemoPersona[];

export function demoPersonasEnabled(value: string | undefined): boolean {
  return value === "true";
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

export function findPersona(personaId: string): DemoPersona | null {
  return (
    DEMO_PERSONAS.find((persona) => persona.persona_id === personaId) ?? null
  );
}
