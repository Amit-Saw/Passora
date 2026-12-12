import { CheckCircle2 } from "lucide-react";
import { Link, useLocation } from "react-router-dom";

import { Container } from "../../components/ui/Container";
import { formatCents, formatEventDate, toCents } from "../../lib/formatters";
import { bookingSchema, type BookingRecord } from "./bookings-api";

function getBooking(value: unknown): BookingRecord | null {
  if (!value || typeof value !== "object" || !("booking" in value)) {
    return null;
  }

  const result = bookingSchema.safeParse(value.booking);
  return result.success ? result.data : null;
}

export function BookingConfirmationPage() {
  const location = useLocation();
  const booking = getBooking(location.state);

  if (!booking) {
    return (
      <Container>
        <div className="py-16 text-center">
          <h1 className="text-3xl font-semibold">Booking unavailable</h1>
          <p className="mt-3 text-muted-foreground">
            This confirmation is no longer available in this browser session.
          </p>
          <Link
            to="/my-bookings"
            className="mt-6 inline-flex min-h-11 items-center justify-center rounded-lg bg-primary px-5 text-sm font-semibold text-white"
          >
            View My Bookings
          </Link>
        </div>
      </Container>
    );
  }

  return (
    <Container>
      <div className="mx-auto max-w-2xl py-12 sm:py-20">
        <div className="rounded-3xl border border-border bg-surface p-8 text-center shadow-sm sm:p-10">
          <span className="mx-auto inline-flex size-16 items-center justify-center rounded-full bg-success-subtle">
            <CheckCircle2
              aria-hidden="true"
              className="text-success"
              size={36}
            />
          </span>
          <p className="mt-5 text-sm font-semibold uppercase tracking-wider text-success">
            Booking confirmed
          </p>
          <h1 className="mt-3 text-3xl font-semibold">{booking.event.name}</h1>
          <p className="mt-3 text-muted-foreground">
            Booking reference: {booking.id}
          </p>
          <dl className="mt-8 grid gap-4 text-left sm:grid-cols-2">
            <div className="rounded-xl bg-muted p-4">
              <dt className="text-sm text-muted-foreground">Date and venue</dt>
              <dd className="mt-1 font-medium">
                {formatEventDate(booking.event.starts_at)}
                <br />
                {booking.event.venue}
              </dd>
            </div>
            <div className="rounded-xl bg-muted p-4">
              <dt className="text-sm text-muted-foreground">Tickets</dt>
              <dd className="mt-1 font-medium">{booking.ticket_count}</dd>
            </div>
            <div className="rounded-xl bg-muted p-4">
              <dt className="text-sm text-muted-foreground">Confirmed price</dt>
              <dd className="mt-1 font-medium">
                {formatCents(toCents(booking.unit_price))}
              </dd>
            </div>
            <div className="rounded-xl bg-muted p-4">
              <dt className="text-sm text-muted-foreground">Total</dt>
              <dd className="mt-1 font-medium">
                {formatCents(toCents(booking.total_price))}
              </dd>
            </div>
          </dl>
          <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:justify-center">
            <Link
              to="/my-bookings"
              className="inline-flex min-h-11 items-center justify-center rounded-xl bg-primary px-5 text-sm font-semibold text-primary-foreground"
            >
              View My Bookings
            </Link>
            <Link
              to="/events"
              className="inline-flex min-h-11 items-center justify-center rounded-xl border border-input-border px-5 text-sm font-semibold hover:bg-muted"
            >
              Explore More Events
            </Link>
          </div>
        </div>
      </div>
    </Container>
  );
}
