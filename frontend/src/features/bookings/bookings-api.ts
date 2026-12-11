import { z } from "zod";

import { apiClient } from "../../lib/api-client";

const bookingEventSchema = z.object({
  id: z.string(),
  event_code: z.string(),
  name: z.string(),
  venue: z.string(),
  category: z.string(),
  starts_at: z.string(),
});

export const bookingSchema = z.object({
  id: z.string(),
  user_id: z.string(),
  event_id: z.string(),
  ticket_count: z.number().int().positive(),
  unit_price: z.string(),
  total_price: z.string(),
  status: z.string(),
  booked_at: z.string(),
  cancelled_at: z.string().nullable(),
  event: bookingEventSchema,
});

export type BookingRecord = z.infer<typeof bookingSchema>;

export async function createBooking(eventId: string, tickets: number) {
  const response = await apiClient.post<unknown>(
    `/api/events/${eventId}/book`,
    { tickets },
  );
  return bookingSchema.parse(response);
}

export async function listBookings() {
  const response = await apiClient.get<unknown>("/api/bookings/me");
  return z.array(bookingSchema).parse(response);
}

export async function cancelBooking(bookingId: string) {
  const response = await apiClient.post<unknown>(
    `/api/bookings/${bookingId}/cancel`,
  );
  return bookingSchema.parse(response);
}
