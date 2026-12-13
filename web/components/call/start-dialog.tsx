"use client";

import Link from "next/link";
import { useEffect, useRef } from "react";

import { PROTOTYPE_BANNER, RECORDING_NOTICE } from "@/lib/voice/messages";
import type { DemoPersona } from "@/lib/voice/personas";

import { PersonaSummary } from "./persona-summary";

export function StartDialog({
  phone,
  lockedPhone,
  phoneValid,
  callerType,
  persona,
  blockReason,
  onPhone,
  onStart,
  onClose,
}: {
  phone: string;
  lockedPhone: boolean;
  phoneValid: boolean;
  callerType: string | null;
  persona: DemoPersona | null;
  blockReason: string | null;
  onPhone: (value: string) => void;
  onStart: () => void;
  onClose: () => void;
}) {
  const input = useRef<HTMLInputElement>(null);
  const close = useRef(onClose);
  close.current = onClose;

  useEffect(() => {
    input.current?.focus();
    function onKey(event: KeyboardEvent) {
      if (event.key === "Escape") close.current();
    }
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, []);

  const canStart = phoneValid && !blockReason;
  const hint = lockedPhone
    ? "This number is on the customer's record, so it is filled in."
    : phone.length > 0 && !phoneValid
      ? "Enter a 10-digit Indian mobile number."
      : "Dhwani uses this number to recognise you next time.";

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[rgb(31_31_31/0.35)] p-5"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <form
        role="dialog"
        aria-modal="true"
        aria-labelledby="start-dialog-title"
        className="rise-in flex max-h-[calc(100dvh-40px)] w-full max-w-[440px] flex-col gap-4 overflow-y-auto rounded-[28px] bg-[#fbfaf8] p-7 shadow-[0_30px_80px_rgb(31_31_31/0.25)]"
        onSubmit={(event) => {
          event.preventDefault();
          if (canStart) onStart();
        }}
      >
        <h2
          id="start-dialog-title"
          className="font-display text-[38px] leading-tight"
        >
          Your number
        </h2>
        {callerType ? (
          <p className="text-[13px] text-[#5b5b63]">
            Calling as:{" "}
            <strong className="font-semibold text-[#1f1f1f]">
              {callerType}
            </strong>
          </p>
        ) : null}
        {persona ? <PersonaSummary persona={persona} /> : null}
        <label htmlFor="caller-phone" className="text-sm font-semibold">
          Mobile number
        </label>
        <div className="flex items-stretch overflow-hidden rounded-2xl border border-[#d9d4cb] bg-white focus-within:border-[#2a2c33]">
          <span className="flex items-center border-r border-[#ece9e4] px-3.5 text-base text-[#3d3d45]">
            +91
          </span>
          <input
            ref={input}
            id="caller-phone"
            name="phone"
            type="tel"
            inputMode="numeric"
            autoComplete="tel"
            required
            placeholder="98765 43210"
            value={phone}
            readOnly={lockedPhone}
            aria-invalid={phone.length > 0 && !phoneValid}
            aria-describedby="caller-phone-hint"
            onChange={(event) => onPhone(event.target.value)}
            className="min-w-0 flex-1 bg-transparent px-3.5 py-4 text-lg outline-none read-only:text-[#5b5b63]"
          />
        </div>
        <p id="caller-phone-hint" className="text-[13px] text-[#5b5b63]">
          {hint}
        </p>
        {blockReason ? (
          <p
            id="start-block-reason"
            role="status"
            className="text-sm text-[#b3261e]"
          >
            {blockReason}
          </p>
        ) : null}
        <p className="text-[13px] leading-relaxed text-[#3d3d45]">
          {RECORDING_NOTICE}{" "}
          <Link className="underline underline-offset-4" href="/privacy">
            Privacy
          </Link>
        </p>
        <p className="text-xs leading-relaxed text-[#5b5b63]">
          {PROTOTYPE_BANNER}
        </p>
        <div className="flex justify-end gap-2.5">
          <button
            type="button"
            onClick={onClose}
            className="min-h-12 rounded-full bg-[#ece9e4] px-6 text-base font-medium"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={!canStart}
            aria-describedby={
              [
                blockReason ? "start-block-reason" : null,
                !phoneValid ? "caller-phone-hint" : null,
              ]
                .filter(Boolean)
                .join(" ") || undefined
            }
            className="min-h-12 rounded-full bg-[#2a2c33] px-6 text-base font-medium text-white disabled:opacity-50"
          >
            Start call
          </button>
        </div>
      </form>
    </div>
  );
}
