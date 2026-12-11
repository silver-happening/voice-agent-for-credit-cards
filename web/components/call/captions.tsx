import type { CaptionLine } from "@/lib/voice/captions";

export function Captions({ lines }: { lines: CaptionLine[] }) {
  return (
    <section aria-label="Captions" className="min-h-40 flex-1">
      {lines.length === 0 ? (
        <p className="text-sm text-muted-foreground">
          Captions will appear here once the call starts.
        </p>
      ) : (
        <ol className="flex max-h-[40vh] flex-col gap-3 overflow-y-auto pr-1 sm:max-h-80">
          {lines.map((line) => (
            <li
              key={line.id}
              className={
                line.final
                  ? "text-base leading-relaxed text-black"
                  : "text-base leading-relaxed text-neutral-500"
              }
            >
              <span className="font-medium">
                {line.speaker === "user" ? "You" : "Dhwani"}:{" "}
              </span>
              {line.text}
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
