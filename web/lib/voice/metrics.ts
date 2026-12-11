export function clientV2vMs(
  stoppedAt: number,
  startedAt: number,
): number | null {
  if (!Number.isFinite(stoppedAt) || !Number.isFinite(startedAt)) return null;
  if (startedAt < stoppedAt) return null;
  return Math.round(startedAt - stoppedAt);
}
