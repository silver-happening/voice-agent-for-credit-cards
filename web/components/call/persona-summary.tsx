import { sourceLabel, type DemoPersona } from "@/lib/voice/personas";

/** What the bank's record says about the chosen caller, for the person testing. */
export function PersonaSummary({ persona }: { persona: DemoPersona }) {
  return (
    <div className="flex flex-col gap-1.5 rounded-2xl bg-white p-3.5 text-sm leading-relaxed">
      <p>
        <span className="font-medium">{sourceLabel(persona.source)}</span>
        {persona.holds_hdfc_card ? " · holds an HDFC card" : ""}
        {persona.dnd_banking ? " · Do Not Disturb for banking" : ""}
      </p>
      {persona.offer ? (
        <p>
          Offer: {persona.offer.card_id} (
          {persona.offer.kind.replaceAll("_", " ")})
        </p>
      ) : null}
      {persona.open_case ? (
        <p>
          Open {persona.open_case.type}: {persona.open_case.summary}
        </p>
      ) : null}
      <p>
        <span className="font-medium">For the tester. </span>
        {persona.blurb}
      </p>
    </div>
  );
}
