import { expect, test } from "@playwright/test";

import {
  findEventByCode,
  getEvent,
  loginUser,
  registerUser,
} from "./support/api";
import { loginViaUi } from "./support/auth";
import {
  CONFLICT_EVENT_CODE,
  CONFLICT_EVENT_NAME,
  uniqueEmail,
} from "./support/constants";

test("E2E-04 competing reservations produce one booking and clear feedback", async ({
  browser,
  request,
}) => {
  const firstEmail = uniqueEmail("conflict-a");
  const secondEmail = uniqueEmail("conflict-b");
  await registerUser(request, firstEmail);
  await registerUser(request, secondEmail);

  const firstAuth = await loginUser(request, firstEmail);
  const event = await findEventByCode(
    request,
    firstAuth.access_token,
    CONFLICT_EVENT_CODE,
  );

  const firstContext = await browser.newContext();
  const secondContext = await browser.newContext();
  try {
    const firstPage = await firstContext.newPage();
    const secondPage = await secondContext.newPage();
    await loginViaUi(firstPage, firstEmail);
    await loginViaUi(secondPage, secondEmail);

    for (const page of [firstPage, secondPage]) {
      await page.getByLabel("Search events").fill(CONFLICT_EVENT_NAME);
      await page.getByRole("button", { name: "Search", exact: true }).click();
      await page
        .getByRole("article")
        .filter({ hasText: CONFLICT_EVENT_NAME })
        .getByRole("link", { name: "View Event" })
        .click();
    }
    await expect(
      firstPage.getByRole("heading", { name: CONFLICT_EVENT_NAME, level: 1 }),
    ).toBeVisible();
    await expect(
      secondPage.getByRole("heading", { name: CONFLICT_EVENT_NAME, level: 1 }),
    ).toBeVisible();
    await expect(firstPage.getByText("1 seat available")).toBeVisible();
    await expect(secondPage.getByText("1 seat available")).toBeVisible();

    await firstPage.getByRole("button", { name: "Reserve Tickets" }).click();
    await expect(firstPage.getByText("Booking confirmed")).toBeVisible();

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

    await firstPage.getByRole("link", { name: "View My Bookings" }).click();
    await expect(
      firstPage.getByRole("heading", { name: CONFLICT_EVENT_NAME }),
    ).toBeVisible();
    await secondPage
      .getByRole("link", { name: "My Bookings", exact: true })
      .click();
    await expect(secondPage.getByText("No upcoming bookings")).toBeVisible();
  } finally {
    await firstContext.close();
    await secondContext.close();
  }
});
