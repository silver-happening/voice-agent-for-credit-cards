const STORAGE_KEY = "dhwani.visitor_id";

const UUID_RE =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export function uuidv7(
  now = Date.now(),
  bytes: Uint8Array = crypto.getRandomValues(new Uint8Array(16)),
): string {
  const view = bytes;
  const timestamp = BigInt(now);
  const mask = BigInt(255);
  view[0] = Number((timestamp >> BigInt(40)) & mask);
  view[1] = Number((timestamp >> BigInt(32)) & mask);
  view[2] = Number((timestamp >> BigInt(24)) & mask);
  view[3] = Number((timestamp >> BigInt(16)) & mask);
  view[4] = Number((timestamp >> BigInt(8)) & mask);
  view[5] = Number(timestamp & mask);
  view[6] = (view[6]! & 0x0f) | 0x70;
  view[8] = (view[8]! & 0x3f) | 0x80;
  const hex = [...view]
    .map((byte) => byte.toString(16).padStart(2, "0"))
    .join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export function readOrCreateVisitorId(
  storage: Pick<Storage, "getItem" | "setItem">,
): string {
  try {
    const existing = storage.getItem(STORAGE_KEY);
    if (existing && UUID_RE.test(existing)) return existing;
    const created = uuidv7();
    storage.setItem(STORAGE_KEY, created);
    return created;
  } catch {
    return uuidv7();
  }
}
