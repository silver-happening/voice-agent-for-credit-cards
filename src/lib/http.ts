export function json(data: unknown, status = 200): Response {
  return Response.json(data, { status, headers: { "cache-control": "no-store" } });
}

export function assertWrite(request: Request): Response | null {
  const site = request.headers.get("sec-fetch-site");
  if (site === "same-origin" || site === "none") return null;
  if (site == null) {
    const origin = request.headers.get("origin");
    if (origin == null || origin === "null") return json({ error: "Forbidden." }, 403);
    return null;
  }
  return json({ error: "Forbidden." }, 403);
}

export async function readBody(request: Request): Promise<Record<string, unknown> | Response> {
  const declared = Number(request.headers.get("content-length") ?? "0");
  if (Number.isFinite(declared) && declared > 20_000) return json({ error: "Request is too large." }, 413);
  let text = "";
  try {
    text = await request.text();
  } catch {
    return json({ error: "Expected JSON." }, 400);
  }
  if (text.length > 20_000) return json({ error: "Request is too large." }, 413);
  try {
    const body = JSON.parse(text) as unknown;
    if (!body || typeof body !== "object" || Array.isArray(body)) return json({ error: "Expected a JSON object." }, 400);
    return body as Record<string, unknown>;
  } catch {
    return json({ error: "Expected JSON." }, 400);
  }
}

export function asResponse(value: Record<string, unknown> | Response): value is Response {
  return value instanceof Response;
}

const buckets = globalThis as unknown as { rate?: Map<string, number[]> };

export function allowRate(key: string, limit: number, windowMs: number): boolean {
  const now = Date.now();
  const map: Map<string, number[]> = (buckets.rate ??= new Map<string, number[]>());
  const recent = (map.get(key) ?? []).filter((stamp: number) => now - stamp < windowMs);
  if (recent.length >= limit) {
    map.set(key, recent);
    return false;
  }
  recent.push(now);
  map.set(key, recent);
  return true;
}

export function logSafe(scope: string, error: unknown): void {
  console.error(`${scope}: ${error instanceof Error ? error.name : "Error"}`);
}
