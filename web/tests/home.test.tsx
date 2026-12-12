import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "../app/(call)/page";
import PrivacyPage from "../app/privacy/page";
import DashboardPage from "../app/dashboard/page";

describe("pages", () => {
  it("renders the call page", () => {
    render(<HomePage />);

    expect(screen.getByRole("heading", { name: "Dhwani" })).toBeInTheDocument();
    expect(
      screen.getByText(
        /Concept prototype built for HDFC Bank — not a live HDFC service/,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/This call is recorded for quality and training/),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Privacy" })).toHaveAttribute(
      "href",
      "/privacy",
    );
    expect(screen.getByRole("button", { name: "Start call" })).toBeDisabled();
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(screen.getByRole("button", { name: "Start call" })).toBeEnabled();
  });

  it("renders the privacy notice", () => {
    render(<PrivacyPage />);

    expect(
      screen.getByRole("heading", { name: "Privacy" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: "Back to the call" }),
    ).toHaveAttribute("href", "/");
  });

  it("renders the dashboard placeholder", () => {
    render(<DashboardPage />);

    expect(
      screen.getByRole("heading", { name: "Dashboard" }),
    ).toBeInTheDocument();
  });
});
