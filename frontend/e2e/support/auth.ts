import { expect, type Page } from "@playwright/test";

import { TEST_PASSWORD } from "./constants";

export async function registerViaUi(
  page: Page,
  name: string,
  email: string,
  password = TEST_PASSWORD,
): Promise<void> {
  await page.goto("/register");
  await page.getByLabel("Full name").fill(name);
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByLabel("Confirm password").fill(password);
  await page.getByRole("button", { name: "Create account" }).click();
  await expect(page).toHaveURL(/\/login$/);
  await expect(page.getByRole("status")).toContainText("Account created");
}

export async function dismissDemoNotice(page: Page): Promise<void> {
  const dismiss = page.getByRole("button", {
    name: "Dismiss demo information",
  });
  if (await dismiss.isVisible()) {
    await dismiss.click();
  }
}

export async function loginViaUi(
  page: Page,
  email: string,
  password = TEST_PASSWORD,
  options: { from?: string } = {},
): Promise<void> {
  const loginPath = options.from
    ? `/login?from=${encodeURIComponent(options.from)}`
    : "/login";
  await page.goto(loginPath);
  await page.getByLabel("Email address").fill(email);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Log in", exact: true }).click();
  await expect(page).not.toHaveURL(/\/login/);
  await dismissDemoNotice(page);
}
