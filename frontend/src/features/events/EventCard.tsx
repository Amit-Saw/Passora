import { CalendarDays, MapPin } from "lucide-react";
import { Link } from "react-router-dom";

import { formatCurrency, formatEventDate } from "../../lib/formatters";
import type { EventRecord } from "./events-api";
import { EventImage } from "./EventImage";

type EventCardProps = {
  event: EventRecord;
};

export function EventCard({ event }: EventCardProps) {
  const soldOut = event.available_seats === 0;

  return (
    <article className="flex h-full flex-col overflow-hidden rounded-xl border border-border bg-surface shadow-sm">
      <EventImage event={event} />
      <div className="flex flex-1 flex-col p-5">
        <div className="flex items-center justify-between gap-3">
          <span className="text-xs font-semibold uppercase tracking-wider text-primary">
            {event.category}
          </span>
          {event.is_demo ? (
            <span className="text-xs font-semibold text-muted-foreground">
              Demo event
            </span>
          ) : null}
          {soldOut ? (
            <span className="rounded-full bg-danger-subtle px-2.5 py-1 text-xs font-semibold text-danger">
              Sold out
            </span>
          ) : null}
        </div>
        <h2 className="mt-3 text-lg font-semibold">{event.name}</h2>
        {event.description ? (
          <p className="mt-2 line-clamp-3 text-sm text-muted-foreground">
            {event.description}
          </p>
        ) : null}
        <dl className="mt-4 space-y-3 text-sm text-muted-foreground">
          <div className="flex items-start gap-2">
            <CalendarDays aria-hidden="true" className="mt-0.5" size={16} />
            <dt className="sr-only">Date and time</dt>
            <dd>{formatEventDate(event.starts_at)}</dd>
          </div>
          <div className="flex items-start gap-2">
            <MapPin aria-hidden="true" className="mt-0.5" size={16} />
            <dt className="sr-only">Venue</dt>
            <dd>{event.venue}</dd>
          </div>
        </dl>
        <div className="mt-6 flex items-end justify-between gap-4">
          <div>
            <p className="text-lg font-semibold">
              {formatCurrency(event.ticket_price)}
            </p>
            <p className="mt-1 text-xs text-muted-foreground">
              {soldOut
                ? "No seats available"
                : `${event.available_seats} seats available`}
            </p>
          </div>
          <Link
            to={`/events/${event.id}`}
            className="inline-flex min-h-11 items-center justify-center rounded-lg border border-input-border px-4 text-sm font-semibold text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
          >
            View Event
          </Link>
        </div>
      </div>
    </article>
  );
}
