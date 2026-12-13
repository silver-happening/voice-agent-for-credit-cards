"use client";

import { useEffect, useRef, useState } from "react";

import { personaType, type DemoPersona } from "@/lib/voice/personas";

const TINTS: [string, string][] = [
  ["#dde2fa", "#4f5fc4"],
  ["#fbddc0", "#b4531a"],
  ["#cdebf3", "#1f7390"],
  ["#f8d2cf", "#b04540"],
  ["#dcedc9", "#4f7a2e"],
  ["#ebd7f4", "#7646a0"],
  ["#dadde2", "#474d58"],
  ["#f6e8b8", "#7a5f10"],
];

type Choice = { id: string; label: string; tint: [string, string] };

/**
 * A round button in the bottom-right corner. It opens a right-aligned stack
 * of pills, longest at the top, each naming only the kind of caller.
 */
export function PersonaFan({
  personas,
  personaId,
  disabled,
  rightOffset,
  onChange,
}: {
  personas: DemoPersona[];
  personaId: string;
  disabled: boolean;
  rightOffset: number;
  onChange: (personaId: string) => void;
}) {
  const [open, setOpen] = useState(false);
  const root = useRef<HTMLDivElement>(null);

  const choices: Choice[] = [
    { id: "", label: "New visitor", tint: TINTS[0] },
    ...personas.map((persona, index) => ({
      id: persona.persona_id,
      label: personaType(persona),
      tint: TINTS[(index + 1) % TINTS.length],
    })),
  ];
  const current =
    choices.find((choice) => choice.id === personaId) ?? choices[0];
  // Shortest nearest the button, so the longest ends up on top.
  const stacked = [...choices].sort((a, b) => a.label.length - b.label.length);

  useEffect(() => {
    if (!open) return;
    function onDocument(event: MouseEvent) {
      if (root.current && !root.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") setOpen(false);
    }
    document.addEventListener("mousedown", onDocument);
    document.addEventListener("keydown", onKey);
    return () => {
      document.removeEventListener("mousedown", onDocument);
      document.removeEventListener("keydown", onKey);
    };
  }, [open]);

  return (
    <div
      ref={root}
      className="fixed bottom-5 z-40 transition-[right] duration-500"
      style={{ right: rightOffset + 20 }}
    >
      {open ? (
        <div
          id="persona-choices"
          role="group"
          aria-label="Caller type"
          className="absolute right-0 bottom-[68px] flex max-h-[calc(100dvh-120px)] flex-col-reverse items-end gap-1.5 overflow-y-auto p-1"
        >
          {stacked.map((choice, index) => {
            const selected = choice.id === current.id;
            return (
              <button
                key={choice.id || "new"}
                type="button"
                aria-pressed={selected}
                onClick={() => {
                  onChange(choice.id);
                  setOpen(false);
                }}
                className="persona-pill h-[34px] flex-none rounded-full border px-4 text-sm font-medium whitespace-nowrap shadow-[0_6px_16px_rgb(31_31_31/0.12)] hover:shadow-[0_0_0_2px_#ee8a3c] focus-visible:shadow-[0_0_0_2px_#ee8a3c] focus-visible:outline-none"
                style={{
                  animationDelay: `${index * 35}ms`,
                  background: selected ? choice.tint[1] : choice.tint[0],
                  color: selected ? "#fff" : "#1f1f1f",
                  borderColor: selected
                    ? choice.tint[1]
                    : `${choice.tint[1]}55`,
                }}
              >
                {choice.label}
              </button>
            );
          })}
        </div>
      ) : null}
      <div className="relative flex items-center">
        {!open ? (
          <span
            aria-hidden="true"
            className="pointer-events-none absolute right-[68px] rounded-full bg-white px-3 py-1.5 text-[13px] whitespace-nowrap shadow-[0_6px_18px_rgb(31_31_31/0.12)]"
          >
            {current.label}
          </span>
        ) : null}
        <button
          type="button"
          disabled={disabled}
          aria-expanded={open}
          aria-controls="persona-choices"
          aria-label={`Caller type: ${current.label}. Change caller type`}
          title="Caller type"
          onClick={() => setOpen((value) => !value)}
          className="relative size-14 rounded-full border-[3px] border-white p-0 shadow-[0_10px_28px_rgb(31_31_31/0.25)] transition-transform hover:scale-[1.08] disabled:opacity-60 disabled:hover:scale-100"
        >
          <span
            className="block size-full overflow-hidden rounded-full"
            style={{
              background: `linear-gradient(135deg, ${current.tint[0]}, ${current.tint[1]})`,
            }}
          >
            <svg
              viewBox="0 0 40 40"
              className="block size-full"
              aria-hidden="true"
            >
              <circle cx="20" cy="16" r="7" fill="#fff" fillOpacity="0.92" />
              <path
                d="M6 40c1-9 7-13 14-13s13 4 14 13z"
                fill="#fff"
                fillOpacity="0.92"
              />
            </svg>
          </span>
          <span
            aria-hidden="true"
            className="absolute -right-[3px] -bottom-[3px] box-border flex size-5 items-center justify-center rounded-full border-2 border-white bg-[#2a2c33] text-sm leading-none text-white"
          >
            {open ? "×" : "+"}
          </span>
        </button>
      </div>
    </div>
  );
}
