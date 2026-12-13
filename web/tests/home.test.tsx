import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("next/navigation", () => ({
  useSearchParams: () => new URLSearchParams(),
  usePathname: () => "/",
}));

import HomePage from "../app/(call)/page";
import PrivacyPage from "../app/privacy/page";
import DashboardPage from "../app/dashboard/page";
import { AppShell } from "../components/shell/app-shell";
import { FAQS } from "../components/shell/faqs";

describe("pages", () => {
  it("renders the call page", () => {
    render(<HomePage />);

    expect(
      screen.getByRole("heading", { name: "Talk to Dhwani" }),
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Start call" }));
    const dialog = screen.getByRole("dialog");
    expect(dialog).toHaveTextContent(
      /Concept prototype built for HDFC Bank — not a live HDFC service/,
    );
    expect(dialog).toHaveTextContent(
      /This call is recorded for quality and training/,
    );
    expect(screen.getByRole("link", { name: "Privacy" })).toHaveAttribute(
      "href",
      "/privacy",
    );
    const submit = () =>
      within(dialog).getByRole("button", { name: "Start call" });
    expect(submit()).toBeDisabled();
    fireEvent.change(screen.getByLabelText("Mobile number"), {
      target: { value: "9876543210" },
    });
    expect(submit()).toBeEnabled();
    fireEvent.click(within(dialog).getByRole("button", { name: "Cancel" }));
    expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
  });

  it("shows the sidebar with the pages and FAQs inline", () => {
    render(
      <AppShell>
        <p>page</p>
      </AppShell>,
    );

    for (const [name, href] of [
      ["Analytics", "/dashboard"],
      ["Call logs", "/dashboard/calls"],
      ["Prompts", "/dashboard/prompts"],
    ]) {
      expect(screen.getByRole("link", { name })).toHaveAttribute("href", href);
    }
    fireEvent.click(screen.getByRole("button", { name: "FAQs" }));
    // The FAQs replace the menu inside the sidebar; no new page opens.
    expect(screen.queryByRole("link", { name: "Analytics" })).toBeNull();
    expect(screen.getByRole("region", { name: "FAQs" })).toBeInTheDocument();
    fireEvent.click(
      screen.getByRole("button", { name: /Is my call recorded/ }),
    );
    expect(
      screen.getByText(/Ask Dhwani to stop recording at any time/),
    ).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "All FAQs" }));
    fireEvent.click(screen.getByRole("button", { name: "Back" }));
    expect(screen.getByRole("link", { name: "Analytics" })).toBeInTheDocument();
  });

  it("has a searchable library of at least 20 FAQs", () => {
    expect(FAQS.length).toBeGreaterThanOrEqual(20);
    expect(new Set(FAQS.map((faq) => faq.id)).size).toBe(FAQS.length);
    render(
      <AppShell>
        <p>page</p>
      </AppShell>,
    );
    fireEvent.click(screen.getByRole("button", { name: "FAQs" }));
    fireEvent.change(screen.getByLabelText("Search FAQs"), {
      target: { value: "interest-free" },
    });
    expect(
      screen.getByRole("button", {
        name: /How long is the interest-free period/,
      }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /Is my call recorded/ }),
    ).toBeNull();
    fireEvent.change(screen.getByLabelText("Search FAQs"), {
      target: { value: "zzzz" },
    });
    expect(screen.getByText(/No FAQ matches that/)).toBeInTheDocument();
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
