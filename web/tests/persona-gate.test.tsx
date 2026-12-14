import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { CallExperience } from "../components/call/call-experience";

function pickCaller(type: string) {
  fireEvent.click(screen.getByRole("button", { name: /Change caller type/ }));
  fireEvent.click(screen.getByRole("button", { name: type }));
}

function openDialog() {
  fireEvent.click(screen.getByRole("button", { name: "Start call" }));
  return screen.getByRole("dialog");
}

describe("screen pop gate", () => {
  it("lets an outbound record start a call at any hour", () => {
    render(<CallExperience personasEnabled />);
    pickCaller("Privacy-minded");
    const dialog = openDialog();
    expect(dialog).toHaveTextContent("Calling as: Privacy-minded");
    expect(
      within(dialog).getByRole("button", { name: "Start call" }),
    ).toBeEnabled();
    expect(screen.queryByText(/10:00 and 19:00/)).not.toBeInTheDocument();
    expect(screen.getByText(/For the tester/)).toBeInTheDocument();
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
