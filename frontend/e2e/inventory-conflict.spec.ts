import { expect, test } from "@playwright/test";

import { createEvent, getEvent, loginUser, registerUser } from "./support/api";
import { loginViaUi } from "./support/auth";
import {
  ADMIN_EMAIL,
  ADMIN_PASSWORD,
  uniqueEmail,
  uniqueEventCode,
  uniqueEventName,
} from "./support/constants";

test("E2E-04 competing reservations produce one booking and clear feedback", async ({
  browser,
  request,
}) => {
  const admin = await loginUser(request, ADMIN_EMAIL, ADMIN_PASSWORD);
  const eventName = uniqueEventName("E2E Conflict Event");
  const event = await createEvent(request, admin.access_token, {
    event_code: uniqueEventCode("E2E-CONF"),
    name: eventName,
    available_seats: 1,
    category: "THEATRE",
  });

  const firstEmail = uniqueEmail("conflict-a");
  const secondEmail = uniqueEmail("conflict-b");
  await registerUser(request, firstEmail);
  await registerUser(request, secondEmail);

  const firstAuth = await loginUser(request, firstEmail);

  const firstContext = await browser.newContext();
  const secondContext = await browser.newContext();
  try {
    const firstPage = await firstContext.newPage();
    const secondPage = await secondContext.newPage();
    await loginViaUi(firstPage, firstEmail);
    await loginViaUi(secondPage, secondEmail);

    for (const page of [firstPage, secondPage]) {
      await page.bringToFront();
      await page.getByLabel("Search events").fill(eventName);
      await page.getByRole("button", { name: "Search", exact: true }).click();
      await page
        .getByRole("article")
        .filter({ hasText: eventName })
        .getByRole("link", { name: "View Event" })
        .click();
    }
    await expect(
      firstPage.getByRole("heading", { name: eventName, level: 1 }),
    ).toBeVisible();
    await expect(
      secondPage.getByRole("heading", { name: eventName, level: 1 }),
    ).toBeVisible();
    await expect(firstPage.getByText("1 seat available")).toBeVisible();
    await expect(secondPage.getByText("1 seat available")).toBeVisible();

    await firstPage.bringToFront();
    await firstPage.getByRole("button", { name: "Reserve Tickets" }).click();
    await expect(firstPage.getByText("Booking confirmed")).toBeVisible();

    await secondPage.bringToFront();
    await secondPage.getByRole("button", { name: "Reserve Tickets" }).click();
    await expect(
      secondPage.getByText("The requested number of tickets is unavailable."),
    ).toBeVisible();

    const finalEvent = await getEvent(
      request,
      firstAuth.access_token,
      event.id,
    );
    expect(finalEvent.available_seats).toBe(0);

    await firstPage.bringToFront();
    await firstPage.getByRole("link", { name: "View My Bookings" }).click();
    await expect(
      firstPage.getByRole("heading", { name: eventName }),
    ).toBeVisible();
    await secondPage.bringToFront();
    await secondPage
      .getByRole("link", { name: "My Bookings", exact: true })
      .click();
    await expect(secondPage.getByText("No upcoming bookings")).toBeVisible();
  } finally {
    await firstContext.close();
    await secondContext.close();
  }
});
