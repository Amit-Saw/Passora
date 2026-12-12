import { expect, test } from "@playwright/test";

import { registerUser } from "./support/api";
import { loginViaUi } from "./support/auth";
import { uniqueEmail } from "./support/constants";

test("E2E-05 session expiry resets authentication and logout protects pages", async ({
  page,
  request,
}) => {
  const email = uniqueEmail("session");
  await registerUser(request, email);

  await page.clock.install();
  await loginViaUi(page, email);
  await page.getByRole("link", { name: "My Bookings" }).click();
  await expect(
    page.getByRole("heading", { name: "My bookings" }),
  ).toBeVisible();

  await page.clock.fastForward(31 * 60 * 1000);
  await expect(page).toHaveURL(/\/login\?from=/);
  await expect(
    page.getByRole("button", { name: "Log in", exact: true }),
  ).toBeVisible();

  await loginViaUi(page, email);
  await page.getByRole("button", { name: "E2E Customer" }).click();
  await page.getByRole("button", { name: "Log out" }).click();
  await expect(page.getByRole("link", { name: "Log In" })).toBeVisible();

  await page.goto("/my-bookings");
  await expect(page).toHaveURL(/\/login\?from=/);
});
