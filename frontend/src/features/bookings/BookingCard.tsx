import { CalendarDays, MapPin, Ticket } from "lucide-react";
import { useState } from "react";

import { Button } from "../../components/ui/Button";
import { formatCurrency, formatEventDate } from "../../lib/formatters";
import type { BookingRecord } from "./bookings-api";

type BookingCardProps = {
  booking: BookingRecord;
  onCancel: (booking: BookingRecord) => void;
};

export function BookingCard({ booking, onCancel }: BookingCardProps) {
  const [mountedAt] = useState(() => Date.now());
  const canCancel =
    booking.status === "CONFIRMED" &&
    new Date(booking.event.starts_at).getTime() > mountedAt;

  return (
    <article className="rounded-2xl border border-border bg-surface p-5 shadow-sm transition-colors hover:border-primary/40 sm:p-6">
      <div className="flex flex-col gap-5 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-primary">
            {booking.event.category}
          </p>
          <h2 className="mt-2 text-lg font-semibold">{booking.event.name}</h2>
          <dl className="mt-4 space-y-2 text-sm text-muted-foreground">
            <div className="flex items-start gap-2">
              <CalendarDays aria-hidden="true" className="mt-0.5" size={16} />
              <dt className="sr-only">Date and time</dt>
              <dd>{formatEventDate(booking.event.starts_at)}</dd>
            </div>
            <div className="flex items-start gap-2">
              <MapPin aria-hidden="true" className="mt-0.5" size={16} />
              <dt className="sr-only">Venue</dt>
              <dd>{booking.event.venue}</dd>
            </div>
            <div className="flex items-start gap-2">
              <Ticket aria-hidden="true" className="mt-0.5" size={16} />
              <dt className="sr-only">Tickets</dt>
              <dd>
                {booking.ticket_count}{" "}
                {booking.ticket_count === 1 ? "ticket" : "tickets"}
              </dd>
            </div>
          </dl>
        </div>
        <div className="sm:text-right">
          <p className="text-xs text-muted-foreground">Historical total</p>
          <p className="mt-1 text-2xl font-semibold tracking-tight">
            {formatCurrency(booking.total_price)}
          </p>
          <p
            className={`mt-2 inline-flex rounded-full px-2.5 py-1 text-[11px] font-semibold ${
              booking.status === "CONFIRMED"
                ? "bg-success-subtle text-success"
                : "bg-muted text-muted-foreground"
            }`}
          >
            {booking.status}
          </p>
        </div>
      </div>
      <div className="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-border pt-4">
        <p className="text-xs text-muted-foreground">
          Booking reference: {booking.id}
        </p>
        {canCancel ? (
          <Button
            type="button"
            variant="outline"
            onClick={() => onCancel(booking)}
          >
            Cancel booking
          </Button>
        ) : null}
      </div>
    </article>
  );
}
