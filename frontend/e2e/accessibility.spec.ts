import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

import { createEvent, loginUser, registerUser } from "./support/api";
import { loginViaUi } from "./support/auth";
import {
  ADMIN_EMAIL,
  ADMIN_PASSWORD,
  uniqueEmail,
  uniqueEventCode,
  uniqueEventName,
} from "./support/constants";

const WCAG_TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"];

async function expectNoSeriousViolations(page: Page, context: string) {
  const results = await new AxeBuilder({ page }).withTags(WCAG_TAGS).analyze();
  const serious = results.violations.filter(
    (violation) =>
      violation.impact === "serious" || violation.impact === "critical",
  );
  expect(
    serious.map((violation) => ({
      id: violation.id,
      impact: violation.impact,
      nodes: violation.nodes.map((node) => node.target.join(" ")),
    })),
    `${context} has serious or critical accessibility violations`,
  ).toEqual([]);
}

test("public pages have no serious automated accessibility violations", async ({
  page,
}) => {
  for (const path of ["/", "/login", "/register"]) {
    await page.goto(path);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expectNoSeriousViolations(page, path);
  }
});

test("customer pages and booking dialog have no serious accessibility violations", async ({
  page,
  request,
}) => {
  const admin = await loginUser(request, ADMIN_EMAIL, ADMIN_PASSWORD);
  const eventName = uniqueEventName("E2E Accessibility Event");
  await createEvent(request, admin.access_token, {
    event_code: uniqueEventCode("E2E-A11Y"),
    name: eventName,
    available_seats: 5,
  });

  const email = uniqueEmail("a11y");
  await registerUser(request, email);
  await loginViaUi(page, email);
  await expect(
    page.getByRole("heading", { name: "Explore events" }),
  ).toBeVisible();
  await expectNoSeriousViolations(page, "/events");

  await page.getByLabel("Search events").fill(eventName);
  await page.getByRole("button", { name: "Search", exact: true }).click();
  await page
    .getByRole("article")
    .filter({ hasText: eventName })
    .getByRole("link", { name: "View Event" })
    .click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  await expectNoSeriousViolations(page, "/events/:eventId");

  await page.getByRole("button", { name: "Reserve Tickets" }).click();
  await expect(page.getByText("Booking confirmed")).toBeVisible();
  await page.getByRole("link", { name: "View My Bookings" }).click();
  await expect(
    page.getByRole("heading", { name: "My bookings" }),
  ).toBeVisible();
  await expectNoSeriousViolations(page, "/my-bookings");

  await page.getByRole("button", { name: "Cancel booking" }).click();
  await expect(
    page.getByRole("dialog", { name: "Cancel booking" }),
  ).toBeVisible();
  await expectNoSeriousViolations(page, "cancel booking dialog");
  await page.getByRole("button", { name: "Keep booking" }).click();
});

test("administrator pages have no serious automated accessibility violations", async ({
  page,
}) => {
  await loginViaUi(page, ADMIN_EMAIL, ADMIN_PASSWORD);
  await expect(page).toHaveURL(/\/admin\/events$/);
  await expectNoSeriousViolations(page, "/admin/events");

  await page.getByRole("link", { name: "Create event", exact: true }).click();
  await expect(
    page.getByRole("heading", { name: "Create event" }),
  ).toBeVisible();
  await expectNoSeriousViolations(page, "/admin/events/new");
});
