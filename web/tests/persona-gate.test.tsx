import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CallExperience } from "../components/call/call-experience";
import { OUTBOUND_HOURS_REASON } from "../lib/voice/outbound-gate";

function pickCaller(type: string) {
  fireEvent.click(screen.getByRole("button", { name: /Change caller type/ }));
  fireEvent.click(screen.getByRole("button", { name: type }));
}

function openDialog() {
  fireEvent.click(screen.getByRole("button", { name: "Start call" }));
  return screen.getByRole("dialog");
}

describe("screen pop gate", () => {
  it("disables start for an outbound record outside 10:00–19:00 IST", () => {
    render(
      <CallExperience
        personasEnabled
        now={new Date("2026-12-11T13:30:00.000Z")}
      />,
    );
    pickCaller("Privacy-minded");
    const dialog = openDialog();
    expect(dialog).toHaveTextContent("Calling as: Privacy-minded");
    expect(
      within(dialog).getByRole("button", { name: "Start call" }),
    ).toBeDisabled();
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
    pickCaller("Privacy-minded");
    const dialog = openDialog();
    expect(
      within(dialog).getByRole("button", { name: "Start call" }),
    ).toBeEnabled();
  });

  it("stacks caller types right-aligned with the longest on top", () => {
    render(<CallExperience personasEnabled />);
    fireEvent.click(screen.getByRole("button", { name: /Change caller type/ }));
    const labels = within(screen.getByRole("group", { name: "Caller type" }))
      .getAllByRole("button")
      .map((button) => button.textContent ?? "");
    // The group is column-reverse, so DOM order runs shortest first.
    const lengths = labels.map((label) => label.length);
    expect(lengths).toEqual([...lengths].sort((a, b) => a - b));
    for (const label of labels)
      expect(label.split(" ").length).toBeLessThanOrEqual(3);
    expect(labels).not.toContain("");
  });

  it("hides the caller picker when demo personas are off", () => {
    render(<CallExperience personasEnabled={false} />);
    expect(
      screen.queryByRole("button", { name: /Change caller type/ }),
    ).not.toBeInTheDocument();
    const dialog = openDialog();
    const start = within(dialog).getByRole("button", { name: "Start call" });
    expect(start).toBeDisabled();
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(start).toBeEnabled();
  });
});
