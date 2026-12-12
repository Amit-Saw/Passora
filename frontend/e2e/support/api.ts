import type { APIRequestContext } from "@playwright/test";

import { API_BASE_URL, TEST_PASSWORD } from "./constants";

export type AuthResult = {
  access_token: string;
  expires_in: number;
  user: { id: string; name: string; email: string; role: "USER" | "ADMIN" };
};

export type EventResult = {
  id: string;
  event_code: string;
  name: string;
  total_capacity: number;
  available_seats: number;
};

export async function registerUser(
  request: APIRequestContext,
  email: string,
  password = TEST_PASSWORD,
): Promise<void> {
  const response = await request.post(`${API_BASE_URL}/api/auth/register`, {
    data: { name: "E2E Customer", email, password },
  });
  if (!response.ok()) {
    throw new Error(
      `Registration failed (${response.status()}): ${await response.text()}`,
    );
  }
}

export async function loginUser(
  request: APIRequestContext,
  email: string,
  password = TEST_PASSWORD,
): Promise<AuthResult> {
  const response = await request.post(`${API_BASE_URL}/api/auth/login`, {
    data: { email, password },
  });
  if (!response.ok()) {
    throw new Error(`Login failed (${response.status()})`);
  }
  return (await response.json()) as AuthResult;
}

export async function listEvents(
  request: APIRequestContext,
  token: string,
): Promise<EventResult[]> {
  const response = await request.get(`${API_BASE_URL}/api/events`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok()) {
    throw new Error(`Event listing failed (${response.status()})`);
  }
  return (await response.json()) as EventResult[];
}

export async function getEvent(
  request: APIRequestContext,
  token: string,
  eventId: string,
): Promise<EventResult> {
  const response = await request.get(`${API_BASE_URL}/api/events/${eventId}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (!response.ok()) {
    throw new Error(`Event lookup failed (${response.status()})`);
  }
  return (await response.json()) as EventResult;
}

export async function findEventByCode(
  request: APIRequestContext,
  token: string,
  eventCode: string,
): Promise<EventResult> {
  const events = await listEvents(request, token);
  const event = events.find((item) => item.event_code === eventCode);
  if (!event) {
    throw new Error(`Event ${eventCode} was not found.`);
  }
  return event;
}

export type CreateEventInput = {
  event_code: string;
  name: string;
  available_seats: number;
  ticket_price?: string;
  category?: "CONCERT" | "CONFERENCE" | "SPORTS" | "THEATRE";
};

export async function createEvent(
  request: APIRequestContext,
  adminToken: string,
  input: CreateEventInput,
): Promise<EventResult> {
  const response = await request.post(`${API_BASE_URL}/api/events`, {
    headers: { Authorization: `Bearer ${adminToken}` },
    data: {
      venue: "E2E Test Venue",
      category: "CONCERT",
      starts_at: new Date(Date.now() + 30 * 24 * 60 * 60 * 1000).toISOString(),
      ticket_price: "250.00",
      description: "Deterministic Playwright fixture event.",
      ...input,
    },
  });
  if (!response.ok()) {
    throw new Error(
      `Event creation failed (${response.status()}): ${await response.text()}`,
    );
  }
  return (await response.json()) as EventResult;
}
