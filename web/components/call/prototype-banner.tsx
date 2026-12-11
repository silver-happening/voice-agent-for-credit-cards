import { PROTOTYPE_BANNER } from "@/lib/voice/messages";

export function PrototypeBanner() {
  return (
    <div
      className="sticky top-0 z-10 border-b border-amber-200 bg-amber-50 px-4 py-2 text-center text-sm leading-snug text-amber-950"
      role="region"
      aria-label="Prototype notice"
    >
      {PROTOTYPE_BANNER}
    </div>
  );
}
