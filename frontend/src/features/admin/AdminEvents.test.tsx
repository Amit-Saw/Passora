import { render, screen, waitFor } from "@testing-library/react";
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

const metrics = {
  active_events: 1,
  upcoming_events: 1,
  sold_out_events: 0,
  confirmed_bookings: 2,
  cancelled_bookings: 1,
  confirmed_tickets: 3,
  upcoming_available_seats: 7,
  confirmed_booking_value: "1500.00",
};

const server = setupServer(
  http.get("http://localhost:8000/api/admin/events", () =>
    HttpResponse.json([event]),
  ),
  http.get("http://localhost:8000/api/admin/metrics", () =>
    HttpResponse.json(metrics),
  ),
);

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => {
  server.resetHandlers();
  queryClient.clear();
  setAccessToken(null);
});
afterAll(() => server.close());

const admin = {
  id: "550e8400-e29b-41d4-a716-446655440001",
  name: "Admin",
  email: "admin@example.com",
  role: "ADMIN",
  created_at: "2026-12-11T06:00:00Z",
};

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
  await waitFor(() => expect(window.location.pathname).toBe("/admin/events"));
  await screen.findByRole("heading", { name: /manage events/i });
}

describe("administrative event management", () => {
  it("allows the administration navigation to wrap on narrow screens", async () => {
    await authenticateAsAdmin();

    expect(
      screen.getByRole("navigation", { name: "Administration" }),
    ).toHaveClass("flex-wrap");
  });

  it("renders actual event records in the management table", async () => {
    server.use(
      http.get("http://localhost:8000/api/admin/events", () =>
        HttpResponse.json([event]),
      ),
    );
    await authenticateAsAdmin();

    expect(
      await screen.findByRole("heading", { name: event.name }),
    ).toBeInTheDocument();
    expect(screen.getByText(new RegExp(event.event_code))).toBeInTheDocument();
    expect(screen.getByText(/80 available/i)).toBeInTheDocument();
  });

  it("creates an event with the approved payload", async () => {
    let submittedPayload: Record<string, unknown> | undefined;
    server.use(
      http.post("http://localhost:8000/api/events", async ({ request }) => {
        submittedPayload = (await request.json()) as Record<string, unknown>;
        return HttpResponse.json(event, { status: 201 });
      }),
      http.get("http://localhost:8000/api/admin/events", () =>
        HttpResponse.json([event]),
      ),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(screen.getAllByRole("link", { name: /create event/i })[0]);

    const userEventInstance = userEvent.setup();
    await userEventInstance.type(
      screen.getByLabelText(/event code/i),
      event.event_code,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^event name$/i),
      event.name,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^venue$/i),
      event.venue,
    );
    await userEventInstance.selectOptions(
      screen.getByLabelText(/^category$/i),
      event.category,
    );
    await userEventInstance.type(
      screen.getByLabelText(/event date/i),
      "2027-01-20",
    );
    await userEventInstance.type(screen.getByLabelText(/event time/i), "13:30");
    await userEventInstance.type(
      screen.getByLabelText(/ticket price/i),
      "499.99",
    );
    await userEventInstance.type(
      screen.getByLabelText(/initial available seats/i),
      "100",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /create event/i }),
    );

    await waitFor(() => expect(window.location.pathname).toBe("/admin/events"));
    expect(submittedPayload).toMatchObject({
      event_code: event.event_code,
      name: event.name,
      venue: event.venue,
      category: event.category,
      ticket_price: "499.99",
      available_seats: 100,
    });
    expect(submittedPayload?.starts_at).toBe(
      new Date("2027-01-20T13:30").toISOString(),
    );
  });

  it("shows validation errors without submitting invalid event fields", async () => {
    let submitted = false;
    server.use(
      http.post("http://localhost:8000/api/events", () => {
        submitted = true;
        return HttpResponse.json(event, { status: 201 });
      }),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(screen.getAllByRole("link", { name: /create event/i })[0]);

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /create event/i }));

    expect(screen.getByText(/event code is required/i)).toBeInTheDocument();
    expect(screen.getByText(/event name is required/i)).toBeInTheDocument();
    expect(submitted).toBe(false);
  });

  it("loads current event data for editing", async () => {
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(event),
      ),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(await screen.findByRole("link", { name: /^edit$/i }));

    expect(await screen.findByDisplayValue(event.name)).toBeInTheDocument();
    expect(screen.getByDisplayValue(event.venue)).toBeInTheDocument();
    expect(screen.getByDisplayValue("499.99")).toBeInTheDocument();
    expect(screen.getByText(/20 allocated seats/i)).toBeInTheDocument();
  });

  it("uploads an event image only from the admin editor", async () => {
    let uploaded:
      | {
          authorized: boolean;
          contentType: string | null;
          alt: string | null;
          bytes: number[];
        }
      | undefined;
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(event),
      ),
      http.put(
        `http://localhost:8000/api/events/${event.id}/image`,
        async ({ request }) => {
          uploaded = {
            authorized:
              request.headers.get("Authorization") === "Bearer admin-token",
            contentType: request.headers.get("Content-Type"),
            alt: request.headers.get("X-Image-Alt"),
            bytes: [...new Uint8Array(await request.arrayBuffer())],
          };
          return HttpResponse.json({ ...event, has_uploaded_image: true });
        },
      ),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(await screen.findByRole("link", { name: /^edit$/i }));

    const file = new File(["image data"], "stage.png", { type: "image/png" });
    await userEvent
      .setup()
      .upload(screen.getByLabelText(/upload event image/i), file);
    await userEvent
      .setup()
      .type(screen.getByLabelText(/image description/i), "Stage lights");
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /upload image/i }));
    expect(
      screen.queryByText("Choose an image and describe it before uploading."),
    ).not.toBeInTheDocument();
    await waitFor(() =>
      expect(uploaded).toEqual({
        authorized: true,
        contentType: "image/png",
        alt: "Stage lights",
        bytes: [...new TextEncoder().encode("image data")],
      }),
    );
    expect(await screen.findByRole("status")).toHaveTextContent(
      /image uploaded/i,
    );
  });

  it("edits optional event presentation fields without losing inventory", async () => {
    let submittedPayload: Record<string, unknown> | undefined;
    const demo = {
      ...event,
      description: "Previous fictional description",
      image_url: "https://images.pexels.com/photos/518389/pexels-photo.jpeg",
      is_demo: true,
    };
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(demo),
      ),
      http.put(
        `http://localhost:8000/api/events/${event.id}`,
        async ({ request }) => {
          submittedPayload = (await request.json()) as Record<string, unknown>;
          return HttpResponse.json({ ...demo, ...submittedPayload });
        },
      ),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(await screen.findByRole("link", { name: /^edit$/i }));
    const description = await screen.findByLabelText(/^description$/i);
    await userEvent.setup().clear(description);
    await userEvent.setup().type(description, "Updated fictional description");
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /save changes/i }));
    await waitFor(() => expect(window.location.pathname).toBe("/admin/events"));
    expect(submittedPayload).toMatchObject({
      description: "Updated fictional description",
      image_url: demo.image_url,
      is_demo: true,
      total_capacity: 100,
    });
  });

  it("updates only approved editable fields", async () => {
    let submittedPayload: Record<string, unknown> | undefined;
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(event),
      ),
      http.put(
        `http://localhost:8000/api/events/${event.id}`,
        async ({ request }) => {
          submittedPayload = (await request.json()) as Record<string, unknown>;
          return HttpResponse.json({
            ...event,
            venue: "Main Convention Centre",
          });
        },
      ),
      http.get("http://localhost:8000/api/admin/events", () =>
        HttpResponse.json([event]),
      ),
    );
    await authenticateAsAdmin();
    await userEvent
      .setup()
      .click(await screen.findByRole("link", { name: /^edit$/i }));

    const venue = await screen.findByLabelText(/^venue$/i);
    await userEvent.setup().clear(venue);
    await userEvent.setup().type(venue, "Main Convention Centre");
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /save changes/i }));

    await waitFor(() => expect(window.location.pathname).toBe("/admin/events"));
    expect(submittedPayload).toMatchObject({
      event_code: event.event_code,
      name: event.name,
      venue: "Main Convention Centre",
      category: event.category,
      ticket_price: "499.99",
      total_capacity: 100,
    });
    expect(submittedPayload).not.toHaveProperty("available_seats");
  });

  it("shows capacity conflicts without losing form data", async () => {
    server.use(
      http.get(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(event),
      ),
      http.put(`http://localhost:8000/api/events/${event.id}`, () =>
        HttpResponse.json(
          {
            error: {
              code: "CAPACITY_BELOW_ALLOCATED_SEATS",
              message: "Capacity cannot be below allocated seats.",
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
      .click(await screen.findByRole("link", { name: /^edit$/i }));

    const capacity = await screen.findByLabelText(/total capacity/i);
    await userEvent.setup().clear(capacity);
    await userEvent.setup().type(capacity, "10");
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /save changes/i }));

    expect(
      await screen.findByText(/capacity cannot be below allocated seats/i),
    ).toBeInTheDocument();
    expect(capacity).toHaveValue(10);
  });

  it("renders the administrative overview from persisted metrics", async () => {
    await authenticateAsAdmin();

    const overview = await screen.findByLabelText(/administrative overview/i);
    expect(overview).toBeInTheDocument();
    expect(screen.getByText("Confirmed bookings")).toBeInTheDocument();
    expect(screen.getByText("₹1,500.00")).toBeInTheDocument();
  });
});
