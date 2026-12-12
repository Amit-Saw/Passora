import { expect, test } from "@playwright/test";

import { loginViaUi } from "./support/auth";
import {
  ADMIN_EMAIL,
  ADMIN_PASSWORD,
  uniqueEventCode,
} from "./support/constants";

test("E2E-02 administrator creates, updates, adjusts and archives an event", async ({
  page,
}) => {
  const eventCode = uniqueEventCode("E2E-ADM");
  const eventName = `E2E Admin Event ${eventCode}`;
  const updatedName = `${eventName} Updated`;

  await loginViaUi(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await expect(page).toHaveURL(/\/admin\/events$/);
  await page.getByRole("link", { name: "Create Event", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Create event" }),
  ).toBeVisible();

  await page.getByLabel("Event code").fill(eventCode);
  await page.getByLabel("Event name").fill(eventName);
  await page.getByLabel("Venue").fill("E2E Admin Venue");
  await page.getByLabel("Category").selectOption("CONFERENCE");
  await page.getByLabel("Event date").fill("2027-06-15");
  await page.getByLabel("Event time").fill("18:00");
  await page.getByLabel("Ticket price").fill("500");
  await page.getByLabel("Initial available seats").fill("50");
  await page
    .getByLabel("Description")
    .fill("Created by the Playwright admin journey.");
  await page.getByRole("button", { name: "Create event" }).click();

  await expect(page).toHaveURL(/\/admin\/events$/);
  const row = page.getByRole("row", { name: new RegExp(eventCode) });
  await expect(row).toBeVisible();
  await expect(row.getByText("50 available")).toBeVisible();

  await row.getByRole("link", { name: "Edit" }).click();
  await expect(page.getByRole("heading", { name: "Edit event" })).toBeVisible();
  await page.getByLabel("Event name").fill(updatedName);
  await page.getByLabel("Total capacity").fill("40");
  await page.getByRole("button", { name: "Save changes" }).click();
  await expect(page).toHaveURL(/\/admin\/events$/);

  const updatedRow = page.getByRole("row", { name: new RegExp(eventCode) });
  await expect(
    updatedRow.getByRole("heading", { name: updatedName }),
  ).toBeVisible();
  await expect(updatedRow.getByText("40 available")).toBeVisible();

  await updatedRow.getByRole("button", { name: "Add Seats" }).click();
  const seatsDialog = page.getByRole("dialog", { name: "Add seats" });
  await expect(seatsDialog).toBeVisible();
  await seatsDialog.getByLabel("Additional seats").fill("5");
  await seatsDialog.getByRole("button", { name: "Add Seats" }).click();
  await expect(seatsDialog).toBeHidden();
  await expect(
    page
      .getByRole("row", { name: new RegExp(eventCode) })
      .getByText("45 available"),
  ).toBeVisible();

  await page
    .getByRole("row", { name: new RegExp(eventCode) })
    .getByRole("button", { name: "Delete" })
    .click();
  const deleteDialog = page.getByRole("dialog", { name: "Delete event" });
  await expect(deleteDialog).toBeVisible();
  await deleteDialog.getByRole("button", { name: "Delete Event" }).click();
  await expect(deleteDialog).toBeHidden();
  await expect(
    page.getByRole("row", { name: new RegExp(eventCode) }),
  ).toHaveCount(0);

  await page.getByRole("link", { name: "View customer site" }).click();
  await expect(
    page.getByRole("heading", { name: "Explore events" }),
  ).toBeVisible();
  await page.getByLabel("Search events").fill(updatedName);
  await page.getByRole("button", { name: "Search", exact: true }).click();
  await expect(page.getByText("No events match your filters")).toBeVisible();
});
