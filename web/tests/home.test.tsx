import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import HomePage from "../app/(call)/page";
import DashboardPage from "../app/dashboard/page";

describe("pages", () => {
  it("renders the home page", () => {
    render(<HomePage />);

    expect(screen.getByRole("heading", { name: "Dhwani" })).toBeInTheDocument();
    expect(
      screen.getByText(/not a live HDFC Bank service/i),
    ).toBeInTheDocument();
  });

  it("renders the dashboard placeholder", () => {
    render(<DashboardPage />);

    expect(
      screen.getByRole("heading", { name: "Dashboard" }),
    ).toBeInTheDocument();
  });
});
