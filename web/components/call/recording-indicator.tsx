export function RecordingIndicator({
  active,
  declined,
}: {
  active: boolean;
  declined: boolean;
}) {
  if (declined) {
    return (
      <p className="text-sm text-muted-foreground" role="status">
        Recording stopped
      </p>
    );
  }
  if (!active) return null;
  return (
    <p className="inline-flex items-center gap-2 text-sm font-medium">
      <span aria-hidden="true" className="size-2.5 rounded-full bg-red-600" />
      <span>Recording</span>
    </p>
  );
}
