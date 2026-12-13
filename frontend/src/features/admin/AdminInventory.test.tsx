import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { App } from "../../app/App";
import { setAccessToken } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";

const event = {
  id: "550e8400-e29b-41d4-a716-446655440010",
  event_code: "MUSIC-001",
  name: "Winter Music Festival",
  venue: "City Convention Centre",
  category: "CONCERT",
  starts_at: "2027-01-20T13:30:00Z",
  ticket_price: "499.99",
  total_capacity: 100,
  available_seats: 80,
  created_at: "2026-12-11T06:00:00Z",
};

const admin = {
  id: "550e8400-e29b-41d4-a716-446655440001",
  name: "Admin",
  email: "admin@example.com",
  role: "ADMIN",
  created_at: "2026-12-11T06:00:00Z",
};

const server = setupServer(
  http.get("http://localhost:8000/api/admin/events", () =>
    HttpResponse.json([event]),
  ),
  http.get("http://localhost:8000/api/admin/metrics", () =>
    HttpResponse.json({
      active_events: 1,
      upcoming_events: 1,
      sold_out_events: 0,
      confirmed_bookings: 0,
      cancelled_bookings: 0,
      confirmed_tickets: 0,
      upcoming_available_seats: 100,
      confirmed_booking_value: "0.00",
    }),
  ),
);

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => {
  server.resetHandlers();
  queryClient.clear();
  setAccessToken(null);
});
afterAll(() => server.close());

async function authenticateAsAdmin() {
  server.use(
    http.post("http://localhost:8000/api/auth/login", () =>
      HttpResponse.json({
        access_token: "admin-token",
        token_type: "bearer",
        expires_in: 1800,
        user: admin,
      }),
    ),
  );
  window.history.pushState({}, "", "/login");
  render(<App />);

  const userEventInstance = userEvent.setup();
  await userEventInstance.type(
    screen.getByLabelText(/email address/i),
    admin.email,
  );
  await userEventInstance.type(
    screen.getByLabelText(/^password$/i),
    "valid-password-15",
  );
  await userEventInstance.click(
    screen.getByRole("button", { name: /log in/i }),
  );
  await screen.findByRole("heading", { name: /manage events/i });
}

describe("administrative inventory and archival", () => {
  it("validates a positive integer before adding seats", async () => {
    let submitted = false;
    server.use(
      http.post(
        `http://localhost:8000/api/events/${event.id}/add-seats`,
        () => {
          submitted = true;
          return HttpResponse.json(event);
        },
      ),
    );
    await authenticateAsAdmin();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /add seats/i }));
    await userEvent
      .setup()
      .type(screen.getByLabelText(/additional seats/i), "0");
    const dialog = screen.getByRole("dialog", { name: /add seats/i });
    await userEvent
      .setup()
      .click(within(dialog).getByRole("button", { name: /^add seats$/i }));

    expect(
      screen.getByText(/additional seats must be a positive integer/i),
    ).toBeInTheDocument();
    expect(submitted).toBe(false);
  });

  it("adds seats and refreshes inventory", async () => {
    let inventory = event;
    let submittedSeats: number | undefined;
    server.use(
      http.post(
        `http://localhost:8000/api/events/${event.id}/add-seats`,
        async ({ request }) => {
          const body = (await request.json()) as { seats: number };
          submittedSeats = body.seats;
          inventory = {
            ...event,
            total_capacity: event.total_capacity + body.seats,
            available_seats: event.available_seats + body.seats,
          };
          return HttpResponse.json(inventory);
        },
      ),
      http.get("http://localhost:8000/api/admin/events", () =>
        HttpResponse.json([inventory]),
      ),
    );
    await authenticateAsAdmin();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /add seats/i }));
    await userEvent
      .setup()
      .type(screen.getByLabelText(/additional seats/i), "10");
    const dialog = screen.getByRole("dialog", { name: /add seats/i });
    await userEvent
      .setup()
      .click(within(dialog).getByRole("button", { name: /^add seats$/i }));

    await waitFor(() => expect(submittedSeats).toBe(10));
    expect(await screen.findByText(/90 available/i)).toBeInTheDocument();
    expect(screen.getByText(/110/)).toBeInTheDocument();
  });

  it("requires confirmation before archiving an event", async () => {
    await authenticateAsAdmin();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /delete/i }));

    expect(
      screen.getByRole("dialog", { name: /delete event/i }),
    ).toBeInTheDocument();
    expect(
      within(screen.getByRole("dialog", { name: /delete event/i })).getByText(
        event.name,
      ),
    ).toBeInTheDocument();
    expect(
      screen.getByText(/historical booking records are preserved/i),
    ).toBeInTheDocument();
  });

  it("archives an event and removes it from management", async () => {
    let archived = false;
    let events = [event];
    server.use(
      http.delete(`http://localhost:8000/api/events/${event.id}`, () => {
        archived = true;
        events = [];
        return new HttpResponse(null, { status: 204 });
      }),
      http.get("http://localhost:8000/api/admin/events", () =>
        HttpResponse.json(events),
      ),
    );
    await authenticateAsAdmin();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /delete/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^delete event$/i }));

    await waitFor(() => expect(archived).toBe(true));
    expect(
      await screen.findByText(/no events are available for management/i),
    ).toBeInTheDocument();
  });

  it("preserves the event when archival fails", async () => {
    server.use(
      http.delete(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(
          {
            error: {
              code: "EVENT_HAS_CONFIRMED_BOOKINGS",
              message: "Events with confirmed bookings cannot be deleted.",
              details: null,
            },
          },
          { status: 409 },
        ),
      ),
    );
    await authenticateAsAdmin();

    await userEvent
      .setup()
      .click(await screen.findByRole("button", { name: /delete/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^delete event$/i }));

    expect(
      await screen.findByText(
        /events with confirmed bookings cannot be deleted/i,
      ),
    ).toBeInTheDocument();
    expect(
      within(screen.getByRole("dialog", { name: /delete event/i })).getByText(
        event.name,
      ),
    ).toBeInTheDocument();
  });
});
