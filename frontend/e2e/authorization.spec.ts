import { expect, test } from "@playwright/test";

import {
  API_BASE_URL,
  ADMIN_EMAIL,
  ADMIN_PASSWORD,
  uniqueEmail,
} from "./support/constants";
import { listEvents, loginUser, registerUser } from "./support/api";
import { loginViaUi } from "./support/auth";

test("E2E-03 a customer is denied administration without persistent mutation", async ({
  page,
  request,
}) => {
  const email = uniqueEmail("authz");
  await registerUser(request, email);
  await loginViaUi(page, email, undefined, { from: "/admin/events" });

  await expect(
    page.getByRole("heading", { name: "Access denied" }),
  ).toBeVisible();
  await expect(page.getByText("403")).toBeVisible();

  const customer = await loginUser(request, email);
  const admin = await loginUser(request, ADMIN_EMAIL, ADMIN_PASSWORD);
  const before = await listEvents(request, admin.access_token);

  const response = await request.post(`${API_BASE_URL}/api/events`, {
    headers: { Authorization: `Bearer ${customer.access_token}` },
    data: {
      event_code: "E2E-DENIED",
      name: "Denied event",
      venue: "Denied venue",
      category: "CONCERT",
      starts_at: "2027-07-01T12:00:00Z",
      ticket_price: "10.00",
      available_seats: 1,
    },
  });
  expect(response.status()).toBe(403);

  const after = await listEvents(request, admin.access_token);
  expect(after.map((event) => event.id)).toEqual(
    before.map((event) => event.id),
  );
});
