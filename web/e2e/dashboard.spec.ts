import { expect, test } from "@playwright/test";

test("the menu opens the analytics page", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("button", { name: "Menu" }).click();
  await page.getByRole("link", { name: "Analytics" }).click();
  await expect(page.getByRole("heading", { name: "Analytics" })).toBeVisible();
  await expect(page.getByText(/how long the replies took/)).toBeVisible();
  await expect(
    page.getByText(
      "Call scores are not available right now. A call can still start.",
    ),
  ).toBeVisible();
});
