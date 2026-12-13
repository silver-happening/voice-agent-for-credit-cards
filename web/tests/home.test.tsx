import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
}));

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
    fireEvent.click(screen.getByRole("button", { name: "Menu" }));
    expect(screen.getByRole("link", { name: "Analytics" })).toHaveAttribute(
      "href",
      "/dashboard",
    );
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

  it("renders the analytics page", () => {
    render(<DashboardPage />);

    expect(
      screen.getByRole("heading", { name: "Analytics" }),
    ).toBeInTheDocument();
    expect(screen.getByText(/how long the replies took/)).toBeInTheDocument();
  });
});
