import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { App } from "../../app/App";
import { apiClient } from "../../lib/api-client";
import { queryClient } from "../../lib/query-client";

const server = setupServer(
  http.get("http://localhost:8000/api/events", () => HttpResponse.json([])),
  http.get("http://localhost:8000/api/public/events", () =>
    HttpResponse.json([]),
  ),
  http.get("http://localhost:8000/api/admin/metrics", () =>
    HttpResponse.json({
      active_events: 0,
      upcoming_events: 0,
      sold_out_events: 0,
      confirmed_bookings: 0,
      cancelled_bookings: 0,
      confirmed_tickets: 0,
      upcoming_available_seats: 0,
      confirmed_booking_value: "0.00",
    }),
  ),
  http.get("http://localhost:8000/api/admin/events", () =>
    HttpResponse.json([]),
  ),
);

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => {
  server.resetHandlers();
  queryClient.clear();
});
afterAll(() => server.close());

const user = {
  id: "550e8400-e29b-41d4-a716-446655440000",
  name: "Amit",
  email: "amit@example.com",
  role: "USER",
  created_at: "2026-12-11T06:00:00Z",
};

const admin = {
  ...user,
  id: "550e8400-e29b-41d4-a716-446655440001",
  role: "ADMIN",
};

function renderAt(path: string) {
  window.history.pushState({}, "", path);
  render(<App />);
}

describe("authentication interface", () => {
  it("shows required-field errors before login submission", async () => {
    const userEventInstance = userEvent.setup();
    renderAt("/login");

    await userEventInstance.click(
      screen.getByRole("button", { name: /log in/i }),
    );

    expect(screen.getByText(/email is required/i)).toBeInTheDocument();
    expect(screen.getByText(/password is required/i)).toBeInTheDocument();
  });

  it("authenticates a user and exposes customer navigation", async () => {
    const userEventInstance = userEvent.setup();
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
    renderAt("/login");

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
    expect(
      screen.getByRole("link", { name: /my bookings/i }),
    ).toBeInTheDocument();
  });

  it("shows generic invalid-credentials feedback", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/login", () =>
        HttpResponse.json(
          {
            error: {
              code: "INVALID_CREDENTIALS",
              message: "Invalid email or password",
              details: null,
            },
          },
          { status: 401 },
        ),
      ),
    );
    renderAt("/login");

    await userEventInstance.type(
      screen.getByLabelText(/email address/i),
      user.email,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^password$/i),
      "wrong-password-15",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /log in/i }),
    );

    expect(
      await screen.findByText(/invalid email or password/i),
    ).toBeInTheDocument();
    expect(window.location.pathname).toBe("/login");
    expect(window.location.search).toBe("");
  });

  it("shows server validation details beside the affected login field", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/login", () =>
        HttpResponse.json(
          {
            error: {
              code: "VALIDATION_ERROR",
              message: "Request validation failed.",
              details: {
                fields: [
                  {
                    field: "password",
                    message: "Password must be at least 15 characters.",
                  },
                ],
              },
            },
          },
          { status: 422 },
        ),
      ),
    );
    renderAt("/login");

    await userEventInstance.type(
      screen.getByLabelText(/email address/i),
      user.email,
    );
    await userEventInstance.type(screen.getByLabelText(/^password$/i), "short");
    await userEventInstance.click(
      screen.getByRole("button", { name: /log in/i }),
    );

    expect(
      await screen.findByText(/password must be at least 15 characters/i),
    ).toBeInTheDocument();
  });

  it("requires matching registration passwords", async () => {
    const userEventInstance = userEvent.setup();
    renderAt("/register");

    await userEventInstance.type(
      screen.getByLabelText(/full name/i),
      user.name,
    );
    await userEventInstance.type(
      screen.getByLabelText(/email address/i),
      user.email,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^password$/i),
      "valid-password-15",
    );
    await userEventInstance.type(
      screen.getByLabelText(/confirm password/i),
      "different-password",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /create account/i }),
    );

    expect(screen.getByText(/passwords do not match/i)).toBeInTheDocument();
  });

  it("registers a customer and redirects to login", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/register", () =>
        HttpResponse.json(user, { status: 201 }),
      ),
    );
    renderAt("/register");

    await userEventInstance.type(
      screen.getByLabelText(/full name/i),
      user.name,
    );
    await userEventInstance.type(
      screen.getByLabelText(/email address/i),
      user.email,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^password$/i),
      "valid-password-15",
    );
    await userEventInstance.type(
      screen.getByLabelText(/confirm password/i),
      "valid-password-15",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /create account/i }),
    );

    await waitFor(() => expect(window.location.pathname).toBe("/login"));
    expect(await screen.findByText(/account created/i)).toBeInTheDocument();
  });

  it("shows duplicate-email errors near the email field", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/register", () =>
        HttpResponse.json(
          {
            error: {
              code: "EMAIL_ALREADY_EXISTS",
              message: "An account already uses this email",
              details: null,
            },
          },
          { status: 409 },
        ),
      ),
    );
    renderAt("/register");

    await userEventInstance.type(
      screen.getByLabelText(/full name/i),
      user.name,
    );
    await userEventInstance.type(
      screen.getByLabelText(/email address/i),
      user.email,
    );
    await userEventInstance.type(
      screen.getByLabelText(/^password$/i),
      "valid-password-15",
    );
    await userEventInstance.type(
      screen.getByLabelText(/confirm password/i),
      "valid-password-15",
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /create account/i }),
    );

    expect(
      await screen.findByText(/account already uses this email/i),
    ).toBeInTheDocument();
  });

  it("redirects guests away from protected routes", async () => {
    renderAt("/my-bookings");

    await waitFor(() => expect(window.location.pathname).toBe("/login"));
    expect(window.location.search).toContain("from=");
  });

  it("redirects users away from administrative routes", async () => {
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
    renderAt("/login");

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

    window.history.pushState({}, "", "/admin/events");
    window.dispatchEvent(new PopStateEvent("popstate"));

    await waitFor(() => expect(window.location.pathname).toBe("/403"));
  });

  it("shows administrative navigation to administrators", async () => {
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
    renderAt("/login");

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
    expect(screen.getByRole("link", { name: /admin/i })).toBeInTheDocument();
  });

  it("logs out, clears sensitive cache, and prevents stale requests from restoring data", async () => {
    const userEventInstance = userEvent.setup();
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
    renderAt("/login");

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

    let resolveRequest: ((value: { secret: string }) => void) | undefined;
    const pendingRequest = new Promise<{ secret: string }>((resolve) => {
      resolveRequest = resolve;
    });
    const staleQuery = queryClient
      .fetchQuery({
        queryKey: ["private-data"],
        queryFn: () => pendingRequest,
      })
      .catch(() => undefined);
    queryClient.setQueryData(["private-cache"], { secret: "sensitive" });

    await userEventInstance.click(
      screen.getByRole("button", { name: user.name }),
    );
    await userEventInstance.click(
      screen.getByRole("button", { name: /log out/i }),
    );

    // Logout returns to the public landing page; discovery no longer requires
    // authentication, so the protected-route redirect does not apply.
    expect(window.location.pathname).toBe("/");
    expect(queryClient.getQueryData(["private-cache"])).toBeUndefined();

    resolveRequest?.({ secret: "stale" });
    await staleQuery;
    expect(queryClient.getQueryData(["private-data"])).toBeUndefined();
  });

  it("clears the session after token expiry", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/login", () =>
        HttpResponse.json({
          access_token: "short-lived-token",
          token_type: "bearer",
          expires_in: 0.05,
          user,
        }),
      ),
    );
    renderAt("/login");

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

    await waitFor(() => expect(window.location.pathname).toBe("/login"));
    expect(screen.getByRole("link", { name: /log in/i })).toBeInTheDocument();
  });

  it("clears the session and redirects when a protected request returns 401", async () => {
    const userEventInstance = userEvent.setup();
    server.use(
      http.post("http://localhost:8000/api/auth/login", () =>
        HttpResponse.json({
          access_token: "expired-token",
          token_type: "bearer",
          expires_in: 1800,
          user,
        }),
      ),
      http.get("http://localhost:8000/api/protected", () =>
        HttpResponse.json(
          {
            error: {
              code: "UNAUTHORIZED",
              message: "Authentication required",
              details: null,
            },
          },
          { status: 401 },
        ),
      ),
    );
    renderAt("/login");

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

    await expect(apiClient.get("/api/protected")).rejects.toMatchObject({
      status: 401,
    });
    await waitFor(() => expect(window.location.pathname).toBe("/login"));
  });
});
