import { http, HttpResponse } from "msw";
import { setupServer } from "msw/node";
import { afterAll, afterEach, beforeAll, describe, expect, it } from "vitest";

import { apiClient } from "./api-client";

const server = setupServer();

beforeAll(() => server.listen({ onUnhandledRequest: "error" }));
afterEach(() => server.resetHandlers());
afterAll(() => server.close());

describe("apiClient", () => {
  it("returns parsed JSON for successful responses", async () => {
    server.use(
      http.get("http://localhost:8000/api/test", () =>
        HttpResponse.json({ status: "ok" }),
      ),
    );

    await expect(
      apiClient.get<{ status: string }>("/api/test"),
    ).resolves.toEqual({
      status: "ok",
    });
  });

  it("returns undefined for successful no-content responses", async () => {
    server.use(
      http.delete(
        "http://localhost:8000/api/test",
        () => new HttpResponse(null, { status: 204 }),
      ),
    );

    await expect(apiClient.delete("/api/test")).resolves.toBeUndefined();
  });

  it("maps API errors to a typed error without exposing raw details", async () => {
    server.use(
      http.get("http://localhost:8000/api/test", () =>
        HttpResponse.json(
          {
            error: {
              code: "NOT_FOUND",
              message: "Resource unavailable",
              details: null,
            },
          },
          { status: 404 },
        ),
      ),
    );

    await expect(apiClient.get("/api/test")).rejects.toMatchObject({
      status: 404,
      code: "NOT_FOUND",
      message: "Resource unavailable",
    });
  });

  it("maps network failures to a recoverable connectivity error", async () => {
    server.use(
      http.get("http://localhost:8000/api/test", () => HttpResponse.error()),
    );

    await expect(apiClient.get("/api/test")).rejects.toMatchObject({
      status: 0,
      code: "NETWORK_ERROR",
    });
  });
});
