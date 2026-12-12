import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CallExperience } from "../components/call/call-experience";
import { OUTBOUND_HOURS_REASON } from "../lib/voice/outbound-gate";

describe("screen pop gate", () => {
  it("disables start for an outbound record outside 10:00–19:00 IST", () => {
    render(
      <CallExperience
        personasEnabled
        now={new Date("2026-12-11T13:30:00.000Z")}
      />,
    );
    fireEvent.change(screen.getByLabelText("Screen pop"), {
      target: { value: "privacy-no-time" },
    });
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(screen.getByRole("button", { name: "Start call" })).toBeDisabled();
    expect(screen.getByText(OUTBOUND_HOURS_REASON)).toBeInTheDocument();
    expect(screen.getByText(/For the tester/)).toBeInTheDocument();
    expect(screen.queryByText(/asked_live/)).not.toBeInTheDocument();
  });

  it("allows that outbound record at 10:00 IST", () => {
    render(
      <CallExperience
        personasEnabled
        now={new Date("2026-12-11T04:30:00.000Z")}
      />,
    );
    fireEvent.change(screen.getByLabelText("Screen pop"), {
      target: { value: "privacy-no-time" },
    });
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(screen.getByRole("button", { name: "Start call" })).toBeEnabled();
  });

  it("hides the dropdown when demo personas are off", () => {
    render(<CallExperience personasEnabled={false} />);
    expect(screen.queryByLabelText("Screen pop")).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Start call" })).toBeDisabled();
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(screen.getByRole("button", { name: "Start call" })).toBeEnabled();
  });
});
