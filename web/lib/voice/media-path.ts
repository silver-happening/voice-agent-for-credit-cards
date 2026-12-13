export const MEDIA_PATH_LIMIT_MS = 20_000;

export function isLocalCallHost(hostname: string): boolean {
  return (
    hostname === "localhost" || hostname === "127.0.0.1" || hostname === "::1"
  );
}

export function iceListHasTurn(
  servers: readonly { urls?: string | string[] }[],
): boolean {
  return servers.some((server) => {
    const urls = server.urls;
    const list =
      typeof urls === "string" ? [urls] : Array.isArray(urls) ? urls : [];
    return list.some(
      (url) => url.startsWith("turn:") || url.startsWith("turns:"),
    );
  });
}

/**
 * The caption channel opens only after ICE connects. `failed`, `disconnected`,
 * and `closed` mean that path is gone. Still `checking` (or `new`) past the
 * limit means it never will: a remote browser with no TURN relay sits there.
 */
export function mediaPathGaveUp(
  ice: string | null,
  elapsedMs: number,
  limitMs = MEDIA_PATH_LIMIT_MS,
): boolean {
  if (ice === "failed" || ice === "disconnected" || ice === "closed") {
    return true;
  }
  if (elapsedMs < limitMs) return false;
  return ice !== "connected" && ice !== "completed";
}
