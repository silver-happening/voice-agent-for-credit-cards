import { expect, test } from "@playwright/test";

test("fake microphone reaches speaking and shows captions", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page).toHaveTitle("Dhwani — credit card assistant (demo)");
  await expect(page.getByLabel("Screen pop")).toBeVisible();
  await expect(page.getByRole("button", { name: "Start call" })).toBeDisabled();
  await page.getByLabel("Mobile number").fill("9876543210");
  await page.getByRole("button", { name: "Start call" }).click();
  await expect(page.locator("p[role=status]")).toHaveText(/Speaking/);
  await expect(page.getByText("Hello Dhwani")).toBeVisible();
  await expect(page.getByText("Namaste, I am Dhwani.")).toBeVisible();
});
