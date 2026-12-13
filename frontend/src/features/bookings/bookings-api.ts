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

export function createIdempotencyKey(): string {
  if (
    typeof crypto !== "undefined" &&
    typeof crypto.randomUUID === "function"
  ) {
    return crypto.randomUUID();
  }
  return "10000000-1000-4000-8000-100000000000".replace(/[018]/g, (digit) =>
    (
      Number(digit) ^
      (Math.floor(Math.random() * 256) & (15 >> (Number(digit) / 4)))
    ).toString(16),
  );
}

export async function createBooking(
  eventId: string,
  tickets: number,
  idempotencyKey?: string,
) {
  const response = await apiClient.post<unknown>(
    `/api/events/${eventId}/book`,
    { tickets },
    idempotencyKey
      ? { headers: { "Idempotency-Key": idempotencyKey } }
      : undefined,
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
