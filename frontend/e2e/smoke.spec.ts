import { test, expect } from "@playwright/test";

test("login and major routes render", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Username").fill("admin");
  await page.getByLabel("Password").fill("Admin!2345");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page.getByText("The Evergreen Nursery").first()).toBeVisible();
  await page.getByRole("button", { name: "Purchases" }).click();
  await expect(page.getByText("Purchasing").first()).toBeVisible();
  await page.goBack();
  await expect(page.getByText("Live business overview").first()).toBeVisible();
});
