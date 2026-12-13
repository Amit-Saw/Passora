import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { App } from "../../app/App";
import { setAccessToken } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";

const server = setupServer(
  http.get("http://localhost:8000/api/public/events", () =>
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

const soldOutEvent = {
  ...event,
  id: "550e8400-e29b-41d4-a716-446655440011",
  event_code: "SPORT-001",
  name: "City Championship",
  category: "SPORTS",
  available_seats: 0,
};

async function authenticate() {
  server.use(
    http.post("http://localhost:8000/api/auth/login", () =>
      HttpResponse.json({
        access_token: "customer-token",
        token_type: "bearer",
        expires_in: 1800,
        user,
      }),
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
  await screen.findByRole("searchbox", { name: /search events/i });
}

describe("event discovery", () => {
  it("renders event API data with exact pricing and availability", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([event]),
      ),
    );
    await authenticate();

    expect(
      await screen.findByRole("heading", { name: event.name }),
    ).toBeInTheDocument();
    expect(screen.getByText(event.venue)).toBeInTheDocument();
    expect(screen.getByText(/₹499\.99/)).toBeInTheDocument();
    expect(screen.getByText(/80 seats available/i)).toBeInTheDocument();
  });

  it("submits event-name search parameters", async () => {
    let requestedName: string | null = null;
    server.use(
      http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
      http.get("http://localhost:8000/api/events/search", ({ request }) => {
        requestedName = new URL(request.url).searchParams.get("name");
        return HttpResponse.json([event]);
      }),
    );
    await authenticate();

    const userEventInstance = userEvent.setup();
    await userEventInstance.type(
      screen.getByRole("searchbox", { name: /search events/i }),
      "Winter",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /^search$/i }),
    );

    await waitFor(() => expect(requestedName).toBe("Winter"));
    expect(window.location.search).toContain("name=Winter");
  });

  it("updates results for category filters", async () => {
    let requestedCategory: string | null = null;
    server.use(
      http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
      http.get("http://localhost:8000/api/events/search", ({ request }) => {
        requestedCategory = new URL(request.url).searchParams.get("category");
        return HttpResponse.json(
          requestedCategory === "CONCERT" ? [event] : [],
        );
      }),
    );
    await authenticate();

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^concert$/i }));

    await waitFor(() => expect(requestedCategory).toBe("CONCERT"));
    expect(window.location.search).toContain("category=CONCERT");
  });

  it("rejects inverted advanced price ranges", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([event]),
      ),
    );
    await authenticate();

    const userEventInstance = userEvent.setup();
    await userEventInstance.click(
      screen.getByRole("button", { name: /advanced filters/i }),
    );
    await userEventInstance.type(
      screen.getByLabelText(/minimum price/i),
      "600",
    );
    await userEventInstance.type(
      screen.getByLabelText(/maximum price/i),
      "500",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /apply filters/i }),
    );

    expect(
      await screen.findByText(/minimum price cannot exceed maximum price/i),
    ).toBeInTheDocument();
  });

  it("clears active filters and restores discovery", async () => {
    let requestedCategory: string | null = null;
    server.use(
      http.get("http://localhost:8000/api/events", () => {
        requestedCategory = null;
        return HttpResponse.json([]);
      }),
      http.get("http://localhost:8000/api/events/search", ({ request }) => {
        requestedCategory = new URL(request.url).searchParams.get("category");
        return HttpResponse.json(
          requestedCategory === "CONCERT" ? [event] : [],
        );
      }),
    );
    await authenticate();

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^concert$/i }));
    await waitFor(() => expect(requestedCategory).toBe("CONCERT"));
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /clear filters/i }));

    await waitFor(() => expect(requestedCategory).toBeNull());
    expect(window.location.search).toBe("");
  });

  it("shows a layout-preserving loading state", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", async () => {
        await new Promise((resolve) => setTimeout(resolve, 100));
        return HttpResponse.json([event]);
      }),
    );
    await authenticate();

    expect(screen.getByRole("status")).toHaveTextContent(/loading events/i);
    expect(
      await screen.findByRole("heading", { name: event.name }),
    ).toBeInTheDocument();
  });

  it("distinguishes no upcoming events from filtered empty results", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
    );
    await authenticate();

    expect(await screen.findByText(/no upcoming events/i)).toBeInTheDocument();
  });

  it("offers retry after a retrieval failure", async () => {
    let attempts = 0;
    server.use(
      http.get("http://localhost:8000/api/events", () => {
        attempts += 1;
        return attempts === 1
          ? HttpResponse.json(
              {
                error: {
                  code: "SERVICE_UNAVAILABLE",
                  message: "Try again",
                  details: null,
                },
              },
              { status: 503 },
            )
          : HttpResponse.json([event]);
      }),
    );
    await authenticate();

    expect(
      await screen.findByText(/unable to retrieve events/i),
    ).toBeInTheDocument();
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /retry/i }));
    expect(
      await screen.findByRole("heading", { name: event.name }),
    ).toBeInTheDocument();
  });

  it("keeps sold-out events accessible through their details link", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([soldOutEvent]),
      ),
    );
    await authenticate();

    expect(await screen.findByText(/sold out/i)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /view event/i })).toHaveAttribute(
      "href",
      `/events/${soldOutEvent.id}`,
    );
  });

  it("labels fictional events, shows descriptive imagery, and falls back after image failure", async () => {
    const demo = {
      ...soldOutEvent,
      is_demo: true,
      description: "<script>Fictional programme</script>",
      image_url: "https://images.pexels.com/photos/518389/pexels-photo.jpeg",
      image_alt: "Illustrative performers",
    };
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([demo]),
      ),
    );
    await authenticate();

    expect(await screen.findByText("Demo event")).toBeInTheDocument();
    expect(
      screen.getByText(/events, venues, and tickets are fictional/i),
    ).toBeInTheDocument();
    expect(screen.getByText(demo.description)).toBeInTheDocument();
    const image = screen.getByRole("img", { name: demo.image_alt });
    expect(image).toHaveAttribute("loading", "lazy");
    image.dispatchEvent(new Event("error"));
    await waitFor(() =>
      expect(
        screen.queryByRole("img", { name: demo.image_alt }),
      ).not.toBeInTheDocument(),
    );
  });

  it("does not load untrusted image URLs from event data", async () => {
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([
          { ...event, image_url: "https://example.invalid/photo.jpg" },
        ]),
      ),
    );
    await authenticate();
    expect(
      await screen.findByRole("heading", { name: event.name }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("img")).not.toBeInTheDocument();
  });

  it("loads an authenticated short-lived private event image URL", async () => {
    const signedUrl = `https://br-example.storage.c-9.us-east-2.aws.neon.tech/uploads/events/${event.id}/image.png?X-Amz-Signature=abc`;
    let authorized = false;
    server.use(
      http.get("http://localhost:8000/api/events", () =>
        HttpResponse.json([
          { ...event, has_uploaded_image: true, image_alt: "Stage lights" },
        ]),
      ),
      http.get(
        `http://localhost:8000/api/events/${event.id}/image-url`,
        ({ request }) => {
          authorized =
            request.headers.get("Authorization") === "Bearer customer-token";
          return HttpResponse.json({ url: signedUrl });
        },
      ),
    );
    await authenticate();

    expect(
      await screen.findByRole("img", { name: "Stage lights" }),
    ).toHaveAttribute("src", signedUrl);
    expect(authorized).toBe(true);
  });

  it("lets guests browse public discovery without authentication", async () => {
    server.use(
      http.get("http://localhost:8000/api/public/events", () =>
        HttpResponse.json([event]),
      ),
    );
    window.history.pushState({}, "", "/events");
    render(<App />);

    expect(await screen.findByText(event.name)).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /log in/i })).toBeInTheDocument();
  });

  it("paginates discovery with 12 events per page and resets on filter changes", async () => {
    const pageRequests: string[] = [];
    const firstPage = Array.from({ length: 12 }, (_, index) => ({
      ...event,
      id: `550e8400-e29b-41d4-a716-44665544${1000 + index}`,
      event_code: `PAGE-${index}`,
      name: `Paged Event ${index}`,
    }));
    server.use(
      http.get("http://localhost:8000/api/events", ({ request }) => {
        const url = new URL(request.url);
        pageRequests.push(url.search);
        const page = Number(url.searchParams.get("page") ?? "1");
        return HttpResponse.json(
          page === 1 ? firstPage : [{ ...event, name: "Second Page Event" }],
          {
            headers: {
              "X-Total-Count": "60",
              "X-Total-Pages": "5",
              "X-Page": String(page),
              "X-Page-Size": "12",
            },
          },
        );
      }),
      http.get("http://localhost:8000/api/events/search", () =>
        HttpResponse.json([], {
          headers: {
            "X-Total-Count": "0",
            "X-Total-Pages": "0",
            "X-Page": "1",
            "X-Page-Size": "12",
          },
        }),
      ),
    );
    await authenticate();

    expect(
      await screen.findByText(/showing 1\s*[–-]\s*12 of 60 events/i),
    ).toBeInTheDocument();
    expect(pageRequests[0]).toContain("page=1");
    expect(pageRequests[0]).toContain("page_size=12");

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /next/i }));
    expect(await screen.findByText("Second Page Event")).toBeInTheDocument();
    expect(pageRequests.at(-1)).toContain("page=2");

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /page 3/i }));
    await waitFor(() => expect(pageRequests.at(-1)).toContain("page=3"));

    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: /^concert$/i }));
    await waitFor(() =>
      expect(
        new URLSearchParams(window.location.search).get("page"),
      ).toBeNull(),
    );
  });
});
