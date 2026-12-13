import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { App } from "../../app/App";
import { setAccessToken } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";

const server = setupServer(
  http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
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

const event = {
  id: "550e8400-e29b-41d4-a716-446655440010",
  event_code: "MUSIC-001",
  name: "Winter Music Festival",
  venue: "City Convention Centre",
  category: "CONCERT",
  starts_at: "2027-01-20T13:30:00Z",
  ticket_price: "499.99",
  total_capacity: 100,
  available_seats: 2,
  created_at: "2026-12-11T06:00:00Z",
};

const booking = {
  id: "550e8400-e29b-41d4-a716-446655440020",
  user_id: user.id,
  event_id: event.id,
  ticket_count: 2,
  unit_price: "499.99",
  total_price: "999.98",
  status: "CONFIRMED",
  booked_at: "2026-12-11T06:15:00Z",
  cancelled_at: null,
  event: {
    id: event.id,
    event_code: event.event_code,
    name: event.name,
    venue: event.venue,
    category: event.category,
    starts_at: event.starts_at,
  },
};

async function authenticateAndOpenEvent(
  eventResponse: Record<string, unknown> = event,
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
    http.get(`http://localhost:8000/api/events/${event.id}`, () =>
      HttpResponse.json(eventResponse),
    ),
  );
  window.history.pushState(
    {},
    "",
    `/login?from=${encodeURIComponent(`/events/${event.id}`)}`,
  );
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
  await waitFor(() =>
    expect(window.location.pathname).toBe(`/events/${event.id}`),
  );
  await screen.findByRole("heading", { name: event.name });
}

describe("event details and reservation", () => {
  it("renders demo metadata and safe photo attribution on event details", async () => {
    await authenticateAndOpenEvent({
      ...event,
      is_demo: true,
      description: "<strong>Fictional show</strong>",
      banner_url: "https://images.pexels.com/photos/518389/pexels-photo.jpeg",
      image_alt: "Illustrative performance",
      image_source: "Pexels",
      image_source_url: "https://www.pexels.com/photo/518389/",
      image_credit: "Pexels contributor",
    });
    expect(screen.getByText("Demo event")).toBeInTheDocument();
    expect(
      screen.getByText("<strong>Fictional show</strong>"),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("img", { name: "Illustrative performance" }),
    ).toBeInTheDocument();
    expect(
      screen.getByRole("link", { name: /pexels contributor/i }),
    ).toHaveAttribute("href", "https://www.pexels.com/photo/518389/");
    expect(
      screen
        .getByText("<strong>Fictional show</strong>")
        .querySelector("strong"),
    ).toBeNull();
  });
  it("starts at one ticket and renders event details", async () => {
    await authenticateAndOpenEvent();

    expect(screen.getByText(new RegExp(event.event_code))).toBeInTheDocument();
    expect(screen.getByText(event.venue)).toBeInTheDocument();
    expect(screen.getByLabelText(/ticket quantity/i)).toHaveValue(1);
    expect(screen.getAllByText(/₹499\.99/)).toHaveLength(2);
  });

  it("does not allow quantity above current availability", async () => {
    await authenticateAndOpenEvent();

    const userEventInstance = userEvent.setup();
    const increase = screen.getByRole("button", { name: /increase tickets/i });
    await userEventInstance.click(increase);
    expect(screen.getByLabelText(/ticket quantity/i)).toHaveValue(2);
    expect(increase).toBeDisabled();
  });

  it("does not allow quantity below one", async () => {
    await authenticateAndOpenEvent();

    const decrease = screen.getByRole("button", { name: /decrease tickets/i });
    expect(decrease).toBeDisabled();
    await userEvent.setup().clear(screen.getByLabelText(/ticket quantity/i));
    await userEvent
      .setup()
      .type(screen.getByLabelText(/ticket quantity/i), "0");
    expect(
      screen.getByText(/ticket quantity must be at least 1/i),
    ).toBeInTheDocument();
  });

  it("calculates the exact estimated total without floating-point rounding", async () => {
    await authenticateAndOpenEvent();

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /increase tickets/i }));
    expect(screen.getByText("₹999.98")).toBeInTheDocument();
  });

  it("disables reservation for sold-out events", async () => {
    await authenticateAndOpenEvent({ ...event, available_seats: 0 });

    expect(screen.getByText(/sold out/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /reserve tickets/i }),
    ).toBeDisabled();
  });

  it("disables reservation when the event has started", async () => {
    await authenticateAndOpenEvent({
      ...event,
      starts_at: "2020-01-20T13:29:00Z",
    });

    expect(screen.getByText(/event has started/i)).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /reserve tickets/i }),
    ).toBeDisabled();
  });

  it("prevents duplicate submission while reservation is pending", async () => {
    let bookings = 0;
    server.use(
      http.post(
        `http://localhost:8000/api/events/${event.id}/book`,
        async () => {
          bookings += 1;
          await new Promise((resolve) => setTimeout(resolve, 100));
          return HttpResponse.json(booking, { status: 201 });
        },
      ),
    );
    await authenticateAndOpenEvent();

    const reserve = screen.getByRole("button", { name: /reserve tickets/i });
    await userEvent.setup().click(reserve);
    expect(reserve).toBeDisabled();
    expect(bookings).toBe(1);
  });

  it("shows confirmation from the successful persisted booking response", async () => {
    server.use(
      http.post(`http://localhost:8000/api/events/${event.id}/book`, () =>
        HttpResponse.json(booking, { status: 201 }),
      ),
    );
    await authenticateAndOpenEvent();

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /increase tickets/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /reserve tickets/i }));

    await waitFor(() =>
      expect(window.location.pathname).toBe(
        `/bookings/confirmation/${booking.id}`,
      ),
    );
    expect(await screen.findByText(/booking confirmed/i)).toBeInTheDocument();
    expect(screen.getByText(/₹999\.98/)).toBeInTheDocument();
  });

  it("refreshes availability after an inventory conflict", async () => {
    server.use(
      http.post(`http://localhost:8000/api/events/${event.id}/book`, () =>
        HttpResponse.json(
          {
            error: {
              code: "INSUFFICIENT_SEATS",
              message: "The requested number of tickets is unavailable.",
              details: {
                requested_tickets: 2,
                available_seats: 1,
              },
            },
          },
          { status: 409 },
        ),
      ),
    );
    await authenticateAndOpenEvent();
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json({ ...event, available_seats: 1 }),
      ),
    );

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /increase tickets/i }));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /reserve tickets/i }));

    expect(
      await screen.findByText(/requested number of tickets is unavailable/i),
    ).toBeInTheDocument();
    expect(await screen.findByText(/1 seat available/i)).toBeInTheDocument();
  });

  it("does not show false success after a network failure", async () => {
    server.use(
      http.post(`http://localhost:8000/api/events/${event.id}/book`, () =>
        HttpResponse.error(),
      ),
    );
    await authenticateAndOpenEvent();

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /reserve tickets/i }));

    expect(
      await screen.findByText(/unable to reach passora/i),
    ).toBeInTheDocument();
    expect(window.location.pathname).toBe(`/events/${event.id}`);
  });

  it("reuses one idempotency key when retrying the same booking intent", async () => {
    const keys: string[] = [];
    let fail = true;
    server.use(
      http.post(
        `http://localhost:8000/api/events/${event.id}/book`,
        ({ request }) => {
          keys.push(request.headers.get("Idempotency-Key") ?? "");
          if (fail) {
            fail = false;
            return HttpResponse.error();
          }
          return HttpResponse.json(booking, { status: 201 });
        },
      ),
    );
    await authenticateAndOpenEvent();
    const reserve = screen.getByRole("button", { name: /reserve tickets/i });

    await userEvent.setup().click(reserve);
    await screen.findByText(/unable to reach passora/i);
    await userEvent.setup().click(reserve);

    await waitFor(() => expect(keys).toHaveLength(2));
    expect(keys[0]).toMatch(/^[0-9a-f-]{36}$/);
    expect(keys[1]).toBe(keys[0]);
  });

  it("lets guests view public details and redirects booking intent to login", async () => {
    server.use(
      http.get(`http://localhost:8000/api/public/events/${event.id}`, () =>
        HttpResponse.json(event),
      ),
    );
    window.history.pushState({}, "", `/events/${event.id}`);
    render(<App />);

    await screen.findByRole("heading", { name: event.name });
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /reserve tickets/i }));

    await waitFor(() => expect(window.location.pathname).toBe("/login"));
    expect(window.location.search).toContain(
      `from=${encodeURIComponent(`/events/${event.id}`)}`,
    );
  });
});
