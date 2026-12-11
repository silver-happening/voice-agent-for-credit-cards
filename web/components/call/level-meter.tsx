export function LevelMeter({ level }: { level: number }) {
  const clamped = Math.min(1, Math.max(0, level));
  const percent = Math.round(clamped * 100);
  return (
    <div
      className="h-2 overflow-hidden rounded-full bg-muted"
      role="meter"
      aria-label="Microphone level"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={percent}
    >
      <div
        className="h-full rounded-full bg-primary transition-[width] duration-75"
        style={{ width: `${percent}%` }}
      />
    </div>
  );
}
