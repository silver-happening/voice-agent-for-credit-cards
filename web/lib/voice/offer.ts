export type OfferClient = {
  ua: string;
  tz: string;
};

export type OfferLimit = "rate_limited" | "capacity";

const OFFER_KEYS = new Set([
  "sdp",
  "type",
  "pc_id",
  "visitor_id",
  "phone_e164",
  "persona_id",
  "client",
]);

/**
 * The Small WebRTC transport nests caller fields under `requestData` and adds
 * `restart_pc`. The session API expects those caller fields on the offer body
 * itself: `{sdp, type, pc_id?, visitor_id, phone_e164, persona_id?, client}`.
 */
export function shapeOfferBody(raw: unknown): Record<string, unknown> {
  if (!raw || typeof raw !== "object") return {};
  const body = raw as Record<string, unknown>;
  const extra =
    body.requestData && typeof body.requestData === "object"
      ? (body.requestData as Record<string, unknown>)
      : {};
  const shaped: Record<string, unknown> = {};
  if (typeof body.sdp === "string") shaped.sdp = body.sdp;
  if (typeof body.type === "string") shaped.type = body.type;
  if (typeof body.pc_id === "string" && body.pc_id) shaped.pc_id = body.pc_id;
  if (typeof extra.visitor_id === "string")
    shaped.visitor_id = extra.visitor_id;
  if (typeof extra.phone_e164 === "string")
    shaped.phone_e164 = extra.phone_e164;
  if (typeof extra.persona_id === "string" && extra.persona_id) {
    shaped.persona_id = extra.persona_id;
  }
  if (extra.client && typeof extra.client === "object")
    shaped.client = extra.client;
  for (const key of Object.keys(shaped)) {
    if (!OFFER_KEYS.has(key)) delete shaped[key];
  }
  return shaped;
}

export function offerRequestData(input: {
  visitorId: string;
  phoneE164: string;
  personaId?: string;
  client: OfferClient;
}): Record<string, unknown> {
  const data: Record<string, unknown> = {
    visitor_id: input.visitorId,
    phone_e164: input.phoneE164,
    client: { ua: input.client.ua, tz: input.client.tz },
  };
  if (input.personaId) data.persona_id = input.personaId;
  return data;
}

export function readIceServers(body: unknown): RTCIceServer[] | null {
  if (!body || typeof body !== "object" || !("ice_servers" in body))
    return null;
  const servers = (body as { ice_servers: unknown }).ice_servers;
  if (!Array.isArray(servers)) return null;
  return servers as RTCIceServer[];
}

export function readOfferLimit(body: unknown): OfferLimit | null {
  if (!body || typeof body !== "object" || !("error" in body)) return null;
  const error = (body as { error: unknown }).error;
  if (error === "rate_limited" || error === "capacity") return error;
  return null;
}

export function readVoiceUnavailable(body: unknown): boolean {
  if (!body || typeof body !== "object" || !("error" in body)) return false;
  return (body as { error: unknown }).error === "voice_unconfigured";
}

export function resolveApiBase(input: {
  configured: string | undefined;
  production: boolean;
}): string {
  const configured = input.configured?.trim();
  if (configured) return configured.replace(/\/$/, "");
  // Same host as the call page. In `next dev`, Next rewrites /api to the
  // voice process. The production public link does the same through Caddy.
  return "";
}

export function apiBase(): string {
  return resolveApiBase({
    configured: process.env.NEXT_PUBLIC_API_BASE_URL,
    production: process.env.NODE_ENV === "production",
  });
}

export function browserClientInfo(): OfferClient {
  const ua = typeof navigator === "undefined" ? "" : navigator.userAgent;
  let tz = "UTC";
  try {
    tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
  } catch {
    tz = "UTC";
  }
  return { ua, tz };
}
