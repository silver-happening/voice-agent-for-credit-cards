import { phoneLabel, plainLabel, whenLabel } from "@/lib/analytics/labels";
import type { Customer } from "@/lib/analytics/types";
import { Pill, StatPill } from "@/components/ui/pill";

function Group({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <h4 className="text-xs font-medium text-muted-foreground">{title}</h4>
      <div className="flex flex-wrap gap-1.5">{children}</div>
    </div>
  );
}

function factText(value: unknown): string {
  if (Array.isArray(value)) return value.map(plainLabel).join(", ");
  if (typeof value === "object" && value !== null) return JSON.stringify(value);
  return plainLabel(value);
}

/** What is stored about the caller, so a reviewer sees who was on the line. */
export function CustomerPanel({ customer }: { customer: Customer | null }) {
  if (!customer) {
    return (
      <aside className="rounded-2xl bg-white px-5 py-4 text-sm text-muted-foreground">
        No customer record is linked to this call.
      </aside>
    );
  }
  const p = customer.profile;
  const bands: [string, string | null][] = [
    ["Age", p.age_band],
    ["Work", p.employment_type && plainLabel(p.employment_type)],
    ["Income", p.income_band_annual],
    ["Credit score", p.credit_score_band],
    ["Monthly spend", p.monthly_spend_band],
  ];
  const flags: [string, boolean | null][] = [
    ["Holds an HDFC card", p.holds_hdfc_card],
    ["Marketing OK", p.consent_marketing],
    ["On DND", p.dnd_banking],
  ];
  const hasProfile =
    bands.some(([, v]) => v) ||
    (p.spend_categories?.length ?? 0) > 0 ||
    (p.existing_cards?.length ?? 0) > 0 ||
    (p.goals?.length ?? 0) > 0;

  return (
    <aside
      aria-label="Customer"
      className="flex flex-col gap-4 rounded-2xl bg-white px-5 py-4"
    >
      <div className="flex flex-col gap-0.5">
        <h3 className="font-display text-xl">
          {customer.name ?? "Unnamed caller"}
        </h3>
        <p className="text-sm text-muted-foreground">
          {phoneLabel(customer.phone_e164)}
          {customer.email ? ` · ${customer.email}` : ""}
        </p>
      </div>
      <div className="flex flex-wrap gap-1.5">
        <StatPill label="Calls" value={String(customer.calls)} />
        {customer.since ? (
          <StatPill
            label="Since"
            value={whenLabel(customer.since).split(",")[0]}
          />
        ) : null}
        {p.preferred_language ? (
          <Pill tone="info">{plainLabel(p.preferred_language)}</Pill>
        ) : null}
        {p.source ? <Pill>{plainLabel(p.source)}</Pill> : null}
        {customer.persona_id ? (
          <Pill tone="warn">Demo: {plainLabel(customer.persona_id)}</Pill>
        ) : null}
      </div>

      {customer.open_case ? (
        <Group title="Open case">
          <Pill tone="bad">Service request open</Pill>
        </Group>
      ) : null}

      {hasProfile ? (
        <>
          <Group title="Profile">
            {bands.map(([label, value]) =>
              value ? (
                <StatPill key={label} label={label} value={value} />
              ) : null,
            )}
          </Group>
          {(p.spend_categories?.length ?? 0) > 0 ? (
            <Group title="Spends on">
              {p.spend_categories?.map((c) => (
                <Pill key={c}>{plainLabel(c)}</Pill>
              ))}
            </Group>
          ) : null}
          {(p.existing_cards?.length ?? 0) > 0 ? (
            <Group title="Cards held">
              {p.existing_cards?.map((c) => (
                <Pill key={c}>{c}</Pill>
              ))}
            </Group>
          ) : null}
          {(p.goals?.length ?? 0) > 0 ? (
            <Group title="Wants">
              {p.goals?.map((g) => (
                <Pill key={g} tone="info">
                  {plainLabel(g)}
                </Pill>
              ))}
            </Group>
          ) : null}
        </>
      ) : (
        <p className="text-sm text-muted-foreground">
          Nothing is stored in the profile yet.
        </p>
      )}

      <Group title="Flags">
        {flags.map(([label, value]) =>
          value == null ? null : (
            <Pill key={label} tone={value ? "good" : "neutral"}>
              {label}: {value ? "yes" : "no"}
            </Pill>
          ),
        )}
      </Group>

      {customer.offer?.card_id ? (
        <Group title="Offer on the record">
          <Pill tone="info">{customer.offer.card_id}</Pill>
          {customer.offer.kind ? (
            <Pill>{plainLabel(customer.offer.kind)}</Pill>
          ) : null}
        </Group>
      ) : null}

      {customer.leads.length > 0 ? (
        <Group title="Leads">
          {customer.leads.map((lead) => (
            <Pill key={`${lead.card_id}-${lead.created_at}`} tone="good">
              {lead.card_id} · {plainLabel(lead.status)}
            </Pill>
          ))}
        </Group>
      ) : null}

      {customer.callbacks.length > 0 ? (
        <Group title="Callbacks">
          {customer.callbacks.map((cb, index) => (
            <Pill
              key={`${cb.scheduled_for}-${index}`}
              tone="warn"
              title={cb.topic}
            >
              {cb.scheduled_for ? whenLabel(cb.scheduled_for) : "Time not set"}{" "}
              · {plainLabel(cb.status)}
            </Pill>
          ))}
        </Group>
      ) : null}

      {customer.facts.length > 0 ? (
        <details>
          <summary className="cursor-pointer text-xs font-medium text-muted-foreground">
            Noted on calls ({customer.facts.length})
          </summary>
          <div className="mt-2 flex flex-wrap gap-1.5">
            {customer.facts.map((fact, index) => (
              <Pill
                key={`${fact.key}-${index}`}
                title={`${fact.source}, ${Math.round(fact.confidence * 100)}% sure`}
              >
                <span className="font-normal opacity-70">
                  {plainLabel(fact.key)}
                </span>
                {factText(fact.value)}
              </Pill>
            ))}
          </div>
        </details>
      ) : null}
    </aside>
  );
}
