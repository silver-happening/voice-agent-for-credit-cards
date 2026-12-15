import type { CardFocusMessage } from "@/lib/contracts/ui-server-message";

export function CardPanel({ card }: { card: CardFocusMessage | null }) {
  if (!card) return null;
  return (
    <section
      aria-label={card.name}
      className="rounded-xl border bg-card p-4 text-card-foreground shadow-sm"
    >
      <p className="text-xs font-medium tracking-wide text-muted-foreground uppercase">
        Card
      </p>
      <h2 className="mt-1 text-lg font-semibold">{card.name}</h2>
      {card.highlights.length > 0 ? (
        <ul className="mt-2 list-disc space-y-1 pl-5 text-sm leading-relaxed">
          {card.highlights.map((highlight) => (
            <li key={highlight}>{highlight}</li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}
