import {
  personaOptionLabel,
  sourceLabel,
  type DemoPersona,
} from "@/lib/voice/personas";

export function PersonaPicker({
  personas,
  personaId,
  persona,
  blockReason,
  onChange,
}: {
  personas: DemoPersona[];
  personaId: string;
  persona: DemoPersona | null;
  blockReason: string | null;
  onChange: (personaId: string) => void;
}) {
  return (
    <section className="flex flex-col gap-3">
      <label
        className="flex flex-col gap-1.5 text-sm font-medium"
        htmlFor="screen-pop"
      >
        Screen pop
        <select
          id="screen-pop"
          className="min-h-11 rounded-lg border bg-background px-3 text-base font-normal"
          value={personaId}
          onChange={(event) => onChange(event.target.value)}
        >
          <option value="">New visitor</option>
          {personas.map((option) => (
            <option key={option.persona_id} value={option.persona_id}>
              {personaOptionLabel(option)}
            </option>
          ))}
        </select>
      </label>
      <div className="rounded-xl border bg-card p-4 text-sm leading-relaxed">
        {persona ? (
          <RecordSummary persona={persona} />
        ) : (
          <p>New visitor. Dhwani has no bank record for this call.</p>
        )}
      </div>
      {blockReason ? (
        <p
          id="start-block-reason"
          className="text-sm text-destructive"
          role="status"
        >
          {blockReason}
        </p>
      ) : null}
    </section>
  );
}

function RecordSummary({ persona }: { persona: DemoPersona }) {
  return (
    <div className="flex flex-col gap-2">
      <p>
        <span className="font-medium">{sourceLabel(persona.source)}</span>
        {" · "}
        {persona.display_name}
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
