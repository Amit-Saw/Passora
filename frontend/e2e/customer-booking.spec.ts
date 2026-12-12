import { expect, test } from "@playwright/test";

import { findEventByCode, getEvent, loginUser } from "./support/api";
import { loginViaUi, registerViaUi } from "./support/auth";
import {
  CUSTOMER_EVENT_CODE,
  CUSTOMER_EVENT_NAME,
  uniqueEmail,
} from "./support/constants";

test("E2E-01 customer reserves tickets, views the booking and cancels it", async ({
  page,
  request,
}) => {
  const email = uniqueEmail("customer");
  await registerViaUi(page, "E2E Customer", email);
  await loginViaUi(page, email);
  await expect(page).toHaveURL(/\/events$/);
  await expect(
    page.getByRole("heading", { name: "Explore events" }),
  ).toBeVisible();

  await page.getByLabel("Search events").fill(CUSTOMER_EVENT_NAME);
  await page.getByRole("button", { name: "Search", exact: true }).click();
  await expect(page).toHaveURL(/name=/);
  await expect(
    page.getByRole("heading", { name: CUSTOMER_EVENT_NAME }),
  ).toBeVisible();

  await page.getByRole("link", { name: "View Event" }).click();
  await expect(
    page.getByRole("heading", { name: CUSTOMER_EVENT_NAME, level: 1 }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Increase tickets" }).click();
  await expect(page.getByLabel("Ticket quantity")).toHaveValue("2");
  await page.getByRole("button", { name: "Reserve Tickets" }).click();

  await expect(page.getByText("Booking confirmed")).toBeVisible();
  await expect(
    page.getByRole("heading", { name: CUSTOMER_EVENT_NAME }),
  ).toBeVisible();

  const auth = await loginUser(request, email);
  const event = await findEventByCode(
    request,
    auth.access_token,
    CUSTOMER_EVENT_CODE,
  );
  expect(event.available_seats).toBe(3);

  await page.getByRole("link", { name: "View My Bookings" }).click();
  await expect(
    page.getByRole("heading", { name: "My bookings" }),
  ).toBeVisible();
  await expect(
    page.getByRole("heading", { name: CUSTOMER_EVENT_NAME }),
  ).toBeVisible();
  await expect(page.getByText("CONFIRMED").first()).toBeVisible();

  await page.getByRole("button", { name: "Cancel booking" }).click();
  await expect(
    page.getByRole("dialog", { name: "Cancel booking" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Confirm cancellation" }).click();

  await page.getByRole("tab", { name: "Cancelled" }).click();
  await expect(page.getByText("CANCELLED").first()).toBeVisible();

  const restored = await getEvent(request, auth.access_token, event.id);
  expect(restored.available_seats).toBe(5);
});
