import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, CalendarDays, MapPin, Minus, Plus } from "lucide-react";
import { useMemo, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { Input } from "../../components/ui/Input";
import { ApiError } from "../../lib/api-client";
import {
  formatCents,
  formatCurrency,
  formatEventDate,
  toCents,
} from "../../lib/formatters";
import { useAuth } from "../auth/useAuth";
import { getEvent, getPublicEvent } from "../events/events-api";
import { EventImage } from "../events/EventImage";
import { createBooking, createIdempotencyKey } from "./bookings-api";

type InventoryConflictDetails = {
  error?: {
    details?: {
      available_seats?: unknown;
    };
  };
};

export function EventDetailsPage() {
  const { eventId } = useParams<{ eventId: string }>();
  const { isAuthenticated } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [quantity, setQuantity] = useState(1);
  const [operationError, setOperationError] = useState<string | null>(null);
  // One key per booking intent: stable across retries, renewed when the
  // selected quantity changes or after a successful booking.
  const idempotencyKey = useMemo(
    () => createIdempotencyKey(),
    [eventId, quantity],
  );
  const [mountedAt] = useState(() => Date.now());
  const query = useQuery({
    queryKey: ["events", eventId, isAuthenticated],
    queryFn: () =>
      isAuthenticated ? getEvent(eventId ?? "") : getPublicEvent(eventId ?? ""),
    enabled: Boolean(eventId),
  });

  const event = query.data;
  const soldOut = event?.available_seats === 0;
  const started = event
    ? new Date(event.starts_at).getTime() <= mountedAt
    : false;
  const quantityInvalid =
    !Number.isInteger(quantity) ||
    quantity < 1 ||
    (event ? quantity > event.available_seats : false);
  const quantityError =
    quantity < 1
      ? "Ticket quantity must be at least 1."
      : event && quantity > event.available_seats
        ? `Only ${event.available_seats} tickets are available.`
        : null;
  const estimatedCents = event
    ? toCents(event.ticket_price) * BigInt(quantity)
    : 0n;

  const mutation = useMutation({
    mutationFn: () => createBooking(eventId ?? "", quantity, idempotencyKey),
    onSuccess(booking) {
      navigate(`/bookings/confirmation/${booking.id}`, {
        replace: true,
        state: { booking },
      });
    },
    onError(error) {
      if (error instanceof ApiError && error.code === "INSUFFICIENT_SEATS") {
        const details = error.details as InventoryConflictDetails;
        const available = details.error?.details?.available_seats;
        setOperationError(error.message);
        if (typeof available === "number") {
          setQuantity(Math.min(quantity, Math.max(1, available)));
        }
        void queryClient.invalidateQueries({ queryKey: ["events", eventId] });
        return;
      }

      setOperationError(
        error instanceof ApiError
          ? error.message
          : "Unable to reserve tickets. Try again.",
      );
    },
  });

  if (query.isPending) {
    return (
      <Container>
        <div
          className="grid gap-8 py-12 lg:grid-cols-[minmax(0,1fr)_23rem]"
          role="status"
        >
          <span className="sr-only">Loading event details</span>
          <div className="aspect-video animate-pulse rounded-2xl bg-skeleton" />
          <div className="h-72 animate-pulse rounded-2xl bg-skeleton" />
        </div>
      </Container>
    );
  }

  if (query.isError || !event) {
    return (
      <Container>
        <div className="py-16">
          <div className="rounded-2xl border border-border bg-surface p-10 text-center">
            <h1 className="text-3xl font-semibold">Event unavailable</h1>
            <p className="mt-3 text-muted-foreground">
              This event could not be retrieved.
            </p>
          </div>
        </div>
      </Container>
    );
  }

  return (
    <Container>
      <div className="py-8 sm:py-12">
        <Link
          to="/events"
          className="inline-flex items-center gap-2 text-sm font-medium text-muted-foreground transition-colors hover:text-primary"
        >
          <ArrowLeft aria-hidden="true" size={16} />
          Back to events
        </Link>
        <div className="mt-6 grid gap-8 lg:grid-cols-[minmax(0,1fr)_23rem] lg:gap-10">
          <div>
            <div className="overflow-hidden rounded-2xl border border-border">
              <EventImage event={event} banner />
            </div>
            {event.image_source_url?.startsWith(
              "https://www.pexels.com/photo/",
            ) ? (
              <p className="mt-2 text-xs text-muted-foreground">
                Illustrative stock photo, not the advertised event.{" "}
                <a
                  href={event.image_source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="underline underline-offset-2 hover:text-primary"
                >
                  {event.image_credit || event.image_source || "Photo source"}
                </a>
              </p>
            ) : null}
            <div className="mt-8 flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-primary-subtle px-3 py-1 text-xs font-semibold uppercase tracking-wider text-primary">
                {event.category}
              </span>
              {event.is_demo ? (
                <span className="rounded-full border border-border px-3 py-1 text-xs font-semibold text-secondary-foreground">
                  Demo event
                </span>
              ) : null}
            </div>
            <h1 className="mt-4 text-3xl font-semibold tracking-tight sm:text-4xl">
              {event.name}
            </h1>
            <p className="mt-3 text-sm text-muted-foreground">
              Event code: {event.event_code}
            </p>
            {event.description ? (
              <p className="mt-5 max-w-3xl whitespace-pre-line leading-relaxed text-muted-foreground">
                {event.description}
              </p>
            ) : null}
            <dl className="mt-8 grid gap-4 sm:grid-cols-2">
              <div className="rounded-2xl border border-border bg-surface p-5">
                <dt className="flex items-center gap-2 text-sm font-medium">
                  <CalendarDays aria-hidden="true" size={18} />
                  Date and time
                </dt>
                <dd className="mt-2 text-sm text-muted-foreground">
                  {formatEventDate(event.starts_at)}
                </dd>
              </div>
              <div className="rounded-2xl border border-border bg-surface p-5">
                <dt className="flex items-center gap-2 text-sm font-medium">
                  <MapPin aria-hidden="true" size={18} />
                  Venue
                </dt>
                <dd className="mt-2 text-sm text-muted-foreground">
                  {event.venue}
                </dd>
              </div>
            </dl>
          </div>

          <aside className="h-fit rounded-2xl border border-border bg-surface-elevated p-6 shadow-sm lg:sticky lg:top-24">
            <p className="text-sm text-muted-foreground">Ticket price</p>
            <p className="mt-1 text-3xl font-semibold tracking-tight">
              {formatCurrency(event.ticket_price)}
            </p>
            <p className="mt-3 text-sm text-muted-foreground">
              {soldOut
                ? "Sold out"
                : `${event.available_seats} ${
                    event.available_seats === 1 ? "seat" : "seats"
                  } available`}
            </p>
            {started ? (
              <p className="mt-3 text-sm font-medium text-danger">
                This event has started.
              </p>
            ) : null}

            <div className="mt-6">
              <label htmlFor="ticket-quantity" className="text-sm font-medium">
                Ticket quantity
              </label>
              <div className="mt-2 flex items-center gap-3">
                <button
                  type="button"
                  className="inline-flex size-12 items-center justify-center rounded-xl border border-input-border bg-surface transition-colors hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring disabled:cursor-not-allowed disabled:bg-disabled disabled:text-disabled-foreground"
                  aria-label="Decrease tickets"
                  disabled={quantity <= 1}
                  onClick={() =>
                    setQuantity((current) => Math.max(1, current - 1))
                  }
                >
                  <Minus aria-hidden="true" size={18} />
                </button>
                <Input
                  id="ticket-quantity"
                  type="number"
                  min="1"
                  max={event.available_seats}
                  className="w-20 text-center"
                  value={quantity}
                  onChange={(changeEvent) =>
                    setQuantity(Number(changeEvent.target.value))
                  }
                  aria-invalid={Boolean(quantityError)}
                />
                <button
                  type="button"
                  className="inline-flex size-12 items-center justify-center rounded-xl border border-input-border bg-surface transition-colors hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring disabled:cursor-not-allowed disabled:bg-disabled disabled:text-disabled-foreground"
                  aria-label="Increase tickets"
                  disabled={quantity >= event.available_seats}
                  onClick={() =>
                    setQuantity((current) =>
                      Math.min(event.available_seats, current + 1),
                    )
                  }
                >
                  <Plus aria-hidden="true" size={18} />
                </button>
              </div>
              {quantityError ? (
                <p
                  className="mt-2 text-sm font-medium text-danger"
                  role="alert"
                >
                  {quantityError}
                </p>
              ) : null}
            </div>

            <div className="mt-6 border-t border-border pt-5">
              <p className="text-sm text-muted-foreground">Estimated total</p>
              <p className="mt-1 text-2xl font-semibold tracking-tight">
                {formatCents(estimatedCents)}
              </p>
            </div>

            {operationError ? (
              <p
                className="mt-5 rounded-xl bg-danger-subtle p-4 text-sm text-danger"
                role="alert"
              >
                {operationError}
              </p>
            ) : null}

            <Button
              type="button"
              className="mt-6 w-full"
              disabled={
                soldOut || started || quantityInvalid || mutation.isPending
              }
              onClick={() => {
                setOperationError(null);
                if (!isAuthenticated) {
                  navigate(
                    `/login?from=${encodeURIComponent(location.pathname)}`,
                  );
                  return;
                }
                mutation.mutate();
              }}
            >
              {mutation.isPending ? "Reserving…" : "Reserve Tickets"}
            </Button>
          </aside>
        </div>
      </div>
    </Container>
  );
}
