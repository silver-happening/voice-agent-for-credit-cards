import type { CaptionLine } from "@/lib/voice/captions";

export function Captions({ lines }: { lines: CaptionLine[] }) {
  return (
    <section aria-label="Captions" className="flex flex-col gap-3.5">
      {lines.length === 0 ? (
        <p className="text-sm text-[#5b5b63]">
          What you and Dhwani say appears here.
        </p>
      ) : (
        <ol className="flex flex-col gap-3.5">
          {lines.map((line) => {
            const you = line.speaker === "user";
            return (
              <li
                key={line.id}
                className={`rise-in flex flex-col ${you ? "items-end" : "items-start"}`}
              >
                <span className="mb-1 text-xs text-[#5b5b63]">
                  {you ? "You" : "Dhwani"}
                </span>
                <span
                  className={[
                    "max-w-[290px] rounded-[18px] px-[15px] py-[11px] text-[15px] leading-relaxed",
                    you
                      ? "rounded-br-md bg-[#2a2c33] text-white"
                      : "rounded-bl-md bg-[#f3f1ec] text-[#1f1f1f]",
                    line.final ? "" : "opacity-60",
                  ].join(" ")}
                >
                  {line.text}
                </span>
              </li>
            );
          })}
        </ol>
      )}
    </section>
  );
}
