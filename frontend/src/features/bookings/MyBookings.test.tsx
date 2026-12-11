import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { App } from "../../app/App";
import { setAccessToken } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";
import type { BookingRecord } from "./bookings-api";

const server = setupServer(
  http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
  http.get("http://localhost:8000/api/bookings/me", () =>
    HttpResponse.json([]),
  ),
);

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => {
  server.resetHandlers();
  queryClient.clear();
  setAccessToken(null);
});
afterAll(() => server.close());

const user = {
  id: "550e8400-e29b-41d4-a716-446655440000",
  name: "Amit",
  email: "amit@example.com",
  role: "USER",
  created_at: "2026-12-11T06:00:00Z",
};

const upcoming: BookingRecord = {
  id: "550e8400-e29b-41d4-a716-446655440020",
  user_id: user.id,
  event_id: "550e8400-e29b-41d4-a716-446655440010",
  ticket_count: 2,
  unit_price: "499.99",
  total_price: "999.98",
  status: "CONFIRMED",
  booked_at: "2026-12-11T06:15:00Z",
  cancelled_at: null,
  event: {
    id: "550e8400-e29b-41d4-a716-446655440010",
    event_code: "MUSIC-001",
    name: "Winter Music Festival",
    venue: "City Convention Centre",
    category: "CONCERT",
    starts_at: "2027-01-20T13:30:00Z",
  },
};

const past: BookingRecord = {
  ...upcoming,
  id: "550e8400-e29b-41d4-a716-446655440021",
  event: {
    ...upcoming.event,
    id: "550e8400-e29b-41d4-a716-446655440011",
    event_code: "THEATRE-001",
    name: "Past Theatre Night",
    starts_at: "2020-01-20T13:30:00Z",
  },
};

const cancelled: BookingRecord = {
  ...upcoming,
  id: "550e8400-e29b-41d4-a716-446655440022",
  status: "CANCELLED",
  cancelled_at: "2026-12-11T07:00:00Z",
  event: {
    ...upcoming.event,
    id: "550e8400-e29b-41d4-a716-446655440012",
    event_code: "SPORT-001",
    name: "Cancelled City Match",
  },
};

async function authenticateAndOpenBookings(
  bookings: BookingRecord[] = [upcoming],
) {
  server.use(
    http.post("http://localhost:8000/api/auth/login", () =>
      HttpResponse.json({
        access_token: "customer-token",
        token_type: "bearer",
        expires_in: 1800,
        user,
      }),
    ),
    http.get("http://localhost:8000/api/bookings/me", () =>
      HttpResponse.json(bookings),
    ),
  );
  window.history.pushState({}, "", "/login");
  render(<App />);

  const userEventInstance = userEvent.setup();
  await userEventInstance.type(
    screen.getByLabelText(/email address/i),
    user.email,
  );
  await userEventInstance.type(
    screen.getByLabelText(/^password$/i),
    "valid-password-15",
  );
  await userEventInstance.click(
    screen.getByRole("button", { name: /log in/i }),
  );
  await waitFor(() => expect(window.location.pathname).toBe("/events"));
  window.history.pushState({}, "", "/my-bookings");
  window.dispatchEvent(new PopStateEvent("popstate"));
  await screen.findByRole("heading", { name: /my bookings/i });
}

describe("personal booking history", () => {
  it("renders historical prices and upcoming booking details", async () => {
    await authenticateAndOpenBookings();

    expect(await screen.findByText(upcoming.event.name)).toBeInTheDocument();
    expect(await screen.findByText(/₹999\.98/)).toBeInTheDocument();
    expect(await screen.findByText(/2 tickets/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /cancel booking/i }),
    ).toBeInTheDocument();
  });

  it("places confirmed bookings into upcoming and past tabs", async () => {
    await authenticateAndOpenBookings([upcoming, past]);

    await userEvent.setup().click(screen.getByRole("tab", { name: /past/i }));
    expect(screen.getByText(past.event.name)).toBeInTheDocument();
    expect(screen.queryByText(upcoming.event.name)).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /cancel booking/i }),
    ).not.toBeInTheDocument();
  });

  it("shows cancelled bookings without cancellation actions", async () => {
    await authenticateAndOpenBookings([cancelled]);

    await userEvent
      .setup()
      .click(screen.getByRole("tab", { name: /cancelled/i }));
    expect(screen.getByText(cancelled.event.name)).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: /cancel booking/i }),
    ).not.toBeInTheDocument();
  });

  it("requires confirmation before cancellation", async () => {
    await authenticateAndOpenBookings();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /cancel booking/i }));

    expect(
      screen.getByRole("dialog", { name: /cancel booking/i }),
    ).toBeInTheDocument();
    expect(screen.getAllByText(upcoming.event.name)).toHaveLength(2);
  });

  it("cancels and refreshes booking history", async () => {
    let cancelledRequest = false;
    server.use(
      http.post(
        `http://localhost:8000/api/bookings/${upcoming.id}/cancel`,
        () => {
          cancelledRequest = true;
          return HttpResponse.json({
            ...upcoming,
            status: "CANCELLED",
            cancelled_at: "2026-12-11T07:00:00Z",
          });
        },
      ),
      http.get("http://localhost:8000/api/bookings/me", () =>
        HttpResponse.json([
          {
            ...upcoming,
            status: "CANCELLED",
            cancelled_at: "2026-12-11T07:00:00Z",
          },
        ]),
      ),
    );
    await authenticateAndOpenBookings();
    server.use(
      http.get("http://localhost:8000/api/bookings/me", () =>
        HttpResponse.json([
          {
            ...upcoming,
            status: "CANCELLED",
            cancelled_at: "2026-12-11T07:00:00Z",
          },
        ]),
      ),
    );

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /cancel booking/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^confirm cancellation$/i }));

    await waitFor(() => expect(cancelledRequest).toBe(true));
    await userEvent
      .setup()
      .click(screen.getByRole("tab", { name: /cancelled/i }));
    expect(screen.getByText(upcoming.event.name)).toBeInTheDocument();
  });

  it("preserves displayed state when cancellation fails", async () => {
    server.use(
      http.post(
        `http://localhost:8000/api/bookings/${upcoming.id}/cancel`,
        () =>
          HttpResponse.json(
            {
              error: {
                code: "EVENT_ALREADY_STARTED",
                message: "This booking can no longer be cancelled.",
                details: null,
              },
            },
            { status: 409 },
          ),
      ),
    );
    await authenticateAndOpenBookings();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /cancel booking/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^confirm cancellation$/i }));

    expect(
      await screen.findByText(/booking can no longer be cancelled/i),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /cancel booking/i }),
    ).toBeInTheDocument();
  });

  it("shows an empty state when no bookings exist", async () => {
    await authenticateAndOpenBookings([]);

    expect(
      await screen.findByText(/no upcoming bookings/i),
    ).toBeInTheDocument();
  });
});
