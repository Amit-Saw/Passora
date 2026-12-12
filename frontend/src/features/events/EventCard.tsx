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
    <article className="group flex h-full flex-col overflow-hidden rounded-2xl border border-border bg-surface transition-all duration-200 hover:-translate-y-0.5 hover:border-primary/50 hover:shadow-lg">
      <div className="relative">
        <EventImage event={event} />
        <div className="pointer-events-none absolute inset-x-0 top-0 flex items-start justify-between gap-2 p-3">
          <span className="rounded-full bg-background/80 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-primary backdrop-blur">
            {event.category}
          </span>
          <span className="flex flex-wrap justify-end gap-1.5">
            {event.is_demo ? (
              <span className="rounded-full bg-background/80 px-2.5 py-1 text-[11px] font-semibold text-secondary-foreground backdrop-blur">
                Demo event
              </span>
            ) : null}
            {soldOut ? (
              <span className="rounded-full bg-danger-subtle/90 px-2.5 py-1 text-[11px] font-semibold text-danger backdrop-blur">
                Sold out
              </span>
            ) : null}
          </span>
        </div>
      </div>

      <div className="flex flex-1 flex-col p-5 sm:p-6">
        <h2 className="text-lg font-semibold leading-snug sm:text-xl">
          {event.name}
        </h2>
        {event.description ? (
          <p className="mt-2 line-clamp-3 text-sm leading-6 text-muted-foreground">
            {event.description}
          </p>
        ) : null}

        <dl className="mt-4 space-y-2.5 text-sm text-muted-foreground">
          <div className="flex items-start gap-2">
            <CalendarDays
              aria-hidden="true"
              className="mt-0.5 shrink-0"
              size={16}
            />
            <dt className="sr-only">Date and time</dt>
            <dd>{formatEventDate(event.starts_at)}</dd>
          </div>
          <div className="flex items-start gap-2">
            <MapPin aria-hidden="true" className="mt-0.5 shrink-0" size={16} />
            <dt className="sr-only">Venue</dt>
            <dd>{event.venue}</dd>
          </div>
        </dl>

        <div className="mt-auto flex items-end justify-between gap-4 pt-6">
          <div>
            <p className="text-lg font-semibold text-foreground">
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
            className="inline-flex min-h-11 items-center justify-center rounded-xl border border-input-border px-4 text-sm font-semibold text-foreground transition-colors hover:border-primary hover:bg-primary-subtle hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
          >
            View Event
          </Link>
        </div>
      </div>
    </article>
  );
}
