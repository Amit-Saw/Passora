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
  has_uploaded_image: z.boolean().optional(),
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

function collectionPath(base: string, filters: EventFilters): string {
  const hasFilters = Object.values(filters).some(Boolean);
  return hasFilters ? `${base}/search${toQueryString(filters)}` : base;
}

export async function listEvents(filters: EventFilters = {}) {
  const response = await apiClient.get<unknown>(
    collectionPath("/api/events", filters),
  );
  return eventListSchema.parse(response);
}

export async function getEvent(eventId: string) {
  const response = await apiClient.get<unknown>(`/api/events/${eventId}`);
  return eventSchema.parse(response);
}

export async function listPublicEvents(filters: EventFilters = {}) {
  const response = await apiClient.get<unknown>(
    collectionPath("/api/public/events", filters),
  );
  return eventListSchema.parse(response);
}

export async function getPublicEvent(eventId: string) {
  const response = await apiClient.get<unknown>(
    `/api/public/events/${eventId}`,
  );
  return eventSchema.parse(response);
}

export type EventPage = {
  items: EventRecord[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
};

function pagedPath(
  base: string,
  filters: EventFilters,
  page: number,
  pageSize: number,
): string {
  const parameters = new URLSearchParams();
  Object.entries(filters).forEach(([key, value]) => {
    if (value) {
      parameters.set(key, value);
    }
  });
  parameters.set("page", String(page));
  parameters.set("page_size", String(pageSize));
  const hasFilters = Object.values(filters).some(Boolean);
  return `${base}${hasFilters ? "/search" : ""}?${parameters.toString()}`;
}

async function fetchEventPage(
  path: string,
  page: number,
  pageSize: number,
): Promise<EventPage> {
  const { data, headers } = await apiClient.getWithMetadata<unknown>(path);
  const items = eventListSchema.parse(data);
  const total = Number(headers.get("X-Total-Count") ?? items.length);
  const totalPages = Number(
    headers.get("X-Total-Pages") ?? Math.max(1, Math.ceil(total / pageSize)),
  );
  return {
    items,
    total,
    page: Number(headers.get("X-Page") ?? page),
    pageSize: Number(headers.get("X-Page-Size") ?? pageSize),
    totalPages,
  };
}

export function listEventsPage(
  filters: EventFilters,
  page: number,
  pageSize: number,
): Promise<EventPage> {
  return fetchEventPage(
    pagedPath("/api/events", filters, page, pageSize),
    page,
    pageSize,
  );
}

export function listPublicEventsPage(
  filters: EventFilters,
  page: number,
  pageSize: number,
): Promise<EventPage> {
  return fetchEventPage(
    pagedPath("/api/public/events", filters, page, pageSize),
    page,
    pageSize,
  );
}

export async function getEventImageUrl(eventId: string): Promise<string> {
  const response = await apiClient.get<unknown>(
    `/api/events/${eventId}/image-url`,
  );
  return z.object({ url: z.string().url() }).parse(response).url;
}

export async function uploadEventImage(
  eventId: string,
  file: File,
  alt: string,
) {
  const content = await new Promise<ArrayBuffer>((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result as ArrayBuffer);
    reader.onerror = () =>
      reject(new Error("Unable to read the selected image."));
    reader.readAsArrayBuffer(file);
  });
  const response = await apiClient.putBinary<unknown>(
    `/api/events/${eventId}/image`,
    content,
    { "Content-Type": file.type, "X-Image-Alt": alt },
  );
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

export const adminMetricsSchema = z.object({
  active_events: z.number(),
  upcoming_events: z.number(),
  sold_out_events: z.number(),
  confirmed_bookings: z.number(),
  cancelled_bookings: z.number(),
  confirmed_tickets: z.number(),
  upcoming_available_seats: z.number(),
  confirmed_booking_value: z.string(),
});

export type AdminMetrics = z.infer<typeof adminMetricsSchema>;

export async function getAdminMetrics() {
  const response = await apiClient.get<unknown>("/api/admin/metrics");
  return adminMetricsSchema.parse(response);
}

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
