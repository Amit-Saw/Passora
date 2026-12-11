import { z } from "zod";

import { apiClient } from "../../lib/api-client";

export const eventCategories = [
  "CONCERT",
  "CONFERENCE",
  "SPORTS",
  "THEATRE",
] as const;

export type EventCategory = (typeof eventCategories)[number];

export const eventSchema = z.object({
  id: z.string(),
  event_code: z.string(),
  name: z.string(),
  venue: z.string(),
  category: z.enum(eventCategories),
  starts_at: z.string(),
  ticket_price: z.string(),
  total_capacity: z.number().int().nonnegative(),
  available_seats: z.number().int().nonnegative(),
  created_at: z.string(),
  description: z.string().nullable().optional(),
  image_url: z.string().nullable().optional(),
  banner_url: z.string().nullable().optional(),
  image_alt: z.string().nullable().optional(),
  image_source: z.string().nullable().optional(),
  image_source_url: z.string().nullable().optional(),
  image_credit: z.string().nullable().optional(),
  is_demo: z.boolean().optional(),
});

export type EventRecord = z.infer<typeof eventSchema>;

export type EventFilters = {
  name?: string;
  venue?: string;
  category?: EventCategory;
  date_from?: string;
  date_to?: string;
  min_price?: string;
  max_price?: string;
};

const eventListSchema = z.array(eventSchema);

function toQueryString(filters: EventFilters): string {
  const parameters = new URLSearchParams();

  Object.entries(filters).forEach(([key, value]) => {
    if (value) {
      parameters.set(key, value);
    }
  });

  const query = parameters.toString();
  return query ? `?${query}` : "";
}

export async function listEvents(filters: EventFilters = {}) {
  const hasFilters = Object.values(filters).some(Boolean);
  const path = hasFilters
    ? `/api/events/search${toQueryString(filters)}`
    : "/api/events";
  const response = await apiClient.get<unknown>(path);
  return eventListSchema.parse(response);
}

export async function getEvent(eventId: string) {
  const response = await apiClient.get<unknown>(`/api/events/${eventId}`);
  return eventSchema.parse(response);
}

export type EventCreateInput = {
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  starts_at: string;
  ticket_price: string;
  available_seats: number;
  description?: string | null;
  image_url?: string | null;
  banner_url?: string | null;
  image_alt?: string | null;
  image_source?: string | null;
  image_source_url?: string | null;
  image_credit?: string | null;
  is_demo?: boolean;
};

export type EventUpdateInput = Omit<EventCreateInput, "available_seats"> & {
  total_capacity: number;
};

export async function listAdminEvents() {
  const response = await apiClient.get<unknown>("/api/admin/events");
  return eventListSchema.parse(response);
}

export async function createEvent(input: EventCreateInput) {
  const response = await apiClient.post<unknown>("/api/events", input);
  return eventSchema.parse(response);
}

export async function updateEvent(eventId: string, input: EventUpdateInput) {
  const response = await apiClient.put<unknown>(
    `/api/events/${eventId}`,
    input,
  );
  return eventSchema.parse(response);
}

export async function addSeats(eventId: string, seats: number) {
  const response = await apiClient.post<unknown>(
    `/api/events/${eventId}/add-seats`,
    { seats },
  );
  return eventSchema.parse(response);
}

export async function archiveEvent(eventId: string) {
  await apiClient.delete(`/api/events/${eventId}`);
}
