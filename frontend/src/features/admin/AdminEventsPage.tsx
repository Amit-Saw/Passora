import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { Dialog } from "../../components/ui/Dialog";
import { FormField } from "../../components/ui/FormField";
import { Input } from "../../components/ui/Input";
import { ApiError } from "../../lib/api-client";
import { formatCurrency, formatEventDate } from "../../lib/formatters";
import {
  addSeats,
  archiveEvent,
  getAdminMetrics,
  listAdminEvents,
  type EventRecord,
} from "../events/events-api";

export function AdminEventsPage() {
  const queryClient = useQueryClient();
  const [selectedEvent, setSelectedEvent] = useState<EventRecord | null>(null);
  const [dialogMode, setDialogMode] = useState<"ADD_SEATS" | "DELETE" | null>(
    null,
  );
  const [additionalSeats, setAdditionalSeats] = useState("");
  const [operationError, setOperationError] = useState<string | null>(null);
  const query = useQuery({
    queryKey: ["admin-events"],
    queryFn: listAdminEvents,
  });
  const metrics = useQuery({
    queryKey: ["admin-metrics"],
    queryFn: getAdminMetrics,
  });

  const addSeatsMutation = useMutation({
    mutationFn: ({ eventId, seats }: { eventId: string; seats: number }) =>
      addSeats(eventId, seats),
    onSuccess: async () => {
      setDialogMode(null);
      setSelectedEvent(null);
      setAdditionalSeats("");
      setOperationError(null);
      await queryClient.invalidateQueries({ queryKey: ["admin-events"] });
    },
    onError(error) {
      setOperationError(
        error instanceof ApiError
          ? error.message
          : "Unable to add seats. Try again.",
      );
    },
  });

  const archiveMutation = useMutation({
    mutationFn: archiveEvent,
    onSuccess: async () => {
      setDialogMode(null);
      setSelectedEvent(null);
      setOperationError(null);
      await queryClient.invalidateQueries({ queryKey: ["admin-events"] });
    },
    onError(error) {
      setOperationError(
        error instanceof ApiError
          ? error.message
          : "Unable to delete this event. Try again.",
      );
    },
  });

  function openDialog(event: EventRecord, mode: "ADD_SEATS" | "DELETE") {
    setSelectedEvent(event);
    setDialogMode(mode);
    setAdditionalSeats("");
    setOperationError(null);
  }

  function closeDialog() {
    if (addSeatsMutation.isPending || archiveMutation.isPending) {
      return;
    }
    setDialogMode(null);
    setSelectedEvent(null);
    setAdditionalSeats("");
    setOperationError(null);
  }

  const seats = Number(additionalSeats);
  const seatsInvalid =
    additionalSeats === "" ||
    !Number.isInteger(seats) ||
    seats <= 0 ||
    seats > 1_000_000;

  return (
    <Container>
      <div className="py-10">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">
              Manage events
            </h1>
            <p className="mt-2 text-muted-foreground">
              Create, update, and manage your event catalogue.
            </p>
          </div>
          <Link
            to="/admin/events/new"
            className="inline-flex min-h-11 items-center justify-center gap-2 rounded-xl bg-primary px-5 text-sm font-semibold text-primary-foreground transition-colors hover:bg-primary-hover"
          >
            <Plus aria-hidden="true" size={18} />
            Create Event
          </Link>
        </div>

        {metrics.isSuccess ? (
          <dl
            aria-label="Administrative overview"
            className="mt-8 grid grid-cols-2 gap-3 sm:grid-cols-4"
          >
            {(
              [
                ["Active events", metrics.data.active_events],
                ["Upcoming events", metrics.data.upcoming_events],
                ["Sold-out events", metrics.data.sold_out_events],
                ["Available seats", metrics.data.upcoming_available_seats],
                ["Confirmed bookings", metrics.data.confirmed_bookings],
                ["Cancelled bookings", metrics.data.cancelled_bookings],
                ["Tickets booked", metrics.data.confirmed_tickets],
                [
                  "Booking value",
                  formatCurrency(metrics.data.confirmed_booking_value),
                ],
              ] as Array<[string, string | number]>
            ).map(([label, value]) => (
              <div
                key={label}
                className="rounded-xl border border-border bg-surface p-4"
              >
                <dt className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
                  {label}
                </dt>
                <dd className="mt-1 text-xl font-semibold">{value}</dd>
              </div>
            ))}
          </dl>
        ) : null}

        {query.isPending ? (
          <p className="mt-8" role="status">
            Loading events
          </p>
        ) : null}
        {query.isError ? (
          <div className="mt-8 rounded-xl border border-danger bg-danger-subtle p-6">
            <p>Unable to retrieve events.</p>
            <Button
              type="button"
              variant="outline"
              className="mt-4"
              onClick={() => query.refetch()}
            >
              Retry
            </Button>
          </div>
        ) : null}
        {query.isSuccess && query.data.length === 0 ? (
          <p className="mt-8 rounded-xl border border-border bg-surface p-8 text-center">
            No events are available for management.
          </p>
        ) : null}
        {query.isSuccess && query.data.length > 0 ? (
          <div className="mt-8 overflow-x-auto rounded-2xl border border-border bg-surface">
            <table className="min-w-full divide-y divide-border text-left text-sm">
              <thead className="bg-muted/70">
                <tr>
                  <th className="px-5 py-4 font-semibold">Event</th>
                  <th className="px-5 py-4 font-semibold">Category</th>
                  <th className="px-5 py-4 font-semibold">Date</th>
                  <th className="px-5 py-4 text-right font-semibold">Price</th>
                  <th className="px-5 py-4 text-right font-semibold">
                    Capacity
                  </th>
                  <th className="px-5 py-4 text-right font-semibold">
                    Available
                  </th>
                  <th className="px-5 py-4 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {query.data.map((event) => (
                  <tr
                    key={event.id}
                    className="transition-colors hover:bg-muted/40"
                  >
                    <td className="px-5 py-4">
                      <h2 className="font-semibold">{event.name}</h2>
                      <p className="mt-1 text-xs text-muted-foreground">
                        {event.event_code}
                      </p>
                    </td>
                    <td className="px-5 py-4">
                      <span className="rounded-full bg-primary-subtle px-2.5 py-1 text-[11px] font-semibold text-primary">
                        {event.category}
                      </span>
                    </td>
                    <td className="px-5 py-4 text-muted-foreground">
                      {formatEventDate(event.starts_at)}
                    </td>
                    <td className="px-5 py-4 text-right">
                      {formatCurrency(event.ticket_price)}
                    </td>
                    <td className="px-5 py-4 text-right">
                      {event.total_capacity}
                    </td>
                    <td className="px-5 py-4 text-right">
                      {event.available_seats} available
                    </td>
                    <td className="px-5 py-4">
                      <div className="flex flex-wrap gap-3">
                        <Link
                          to={`/admin/events/${event.id}/edit`}
                          className="font-semibold text-primary hover:underline"
                        >
                          Edit
                        </Link>
                        <button
                          type="button"
                          className="font-semibold text-primary hover:underline"
                          onClick={() => openDialog(event, "ADD_SEATS")}
                        >
                          Add Seats
                        </button>
                        <button
                          type="button"
                          className="font-semibold text-danger hover:underline"
                          onClick={() => openDialog(event, "DELETE")}
                        >
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
      </div>

      {selectedEvent && dialogMode === "ADD_SEATS" ? (
        <Dialog
          title="Add seats"
          description={`Increase inventory for ${selectedEvent.name}.`}
          onClose={closeDialog}
        >
          <dl className="grid grid-cols-2 gap-3 rounded-xl bg-muted p-4 text-sm">
            <div>
              <dt className="text-muted-foreground">Current capacity</dt>
              <dd className="mt-1 font-semibold">
                {selectedEvent.total_capacity}
              </dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Current available</dt>
              <dd className="mt-1 font-semibold">
                {selectedEvent.available_seats}
              </dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Projected capacity</dt>
              <dd className="mt-1 font-semibold">
                {selectedEvent.total_capacity + (seatsInvalid ? 0 : seats)}
              </dd>
            </div>
            <div>
              <dt className="text-muted-foreground">Projected available</dt>
              <dd className="mt-1 font-semibold">
                {selectedEvent.available_seats + (seatsInvalid ? 0 : seats)}
              </dd>
            </div>
          </dl>
          <div className="mt-5">
            <FormField
              label="Additional seats"
              htmlFor="additional-seats"
              error={
                additionalSeats !== "" && seatsInvalid
                  ? "Additional seats must be a positive integer."
                  : undefined
              }
            >
              <Input
                id="additional-seats"
                type="number"
                min="1"
                max="1000000"
                value={additionalSeats}
                onChange={(event) => setAdditionalSeats(event.target.value)}
              />
            </FormField>
          </div>
          {operationError ? (
            <p className="mt-4 text-sm text-danger" role="alert">
              {operationError}
            </p>
          ) : null}
          <div className="mt-6 flex justify-end gap-3">
            <Button type="button" variant="ghost" onClick={closeDialog}>
              Cancel
            </Button>
            <Button
              type="button"
              disabled={seatsInvalid || addSeatsMutation.isPending}
              onClick={() =>
                addSeatsMutation.mutate({
                  eventId: selectedEvent.id,
                  seats,
                })
              }
            >
              {addSeatsMutation.isPending ? "Adding…" : "Add Seats"}
            </Button>
          </div>
        </Dialog>
      ) : null}

      {selectedEvent && dialogMode === "DELETE" ? (
        <Dialog
          title="Delete event"
          description="The event will be removed from normal discovery. Historical booking records are preserved."
          onClose={closeDialog}
        >
          <div className="rounded-xl bg-muted p-4">
            <p className="font-semibold">{selectedEvent.name}</p>
            <p className="mt-1 text-sm text-muted-foreground">
              {selectedEvent.event_code}
            </p>
          </div>
          {operationError ? (
            <p className="mt-4 text-sm text-danger" role="alert">
              {operationError}
            </p>
          ) : null}
          <div className="mt-6 flex justify-end gap-3">
            <Button type="button" variant="ghost" onClick={closeDialog}>
              Keep Event
            </Button>
            <Button
              type="button"
              variant="outline"
              className="border-danger text-danger hover:bg-danger-subtle"
              disabled={archiveMutation.isPending}
              onClick={() => archiveMutation.mutate(selectedEvent.id)}
            >
              {archiveMutation.isPending ? "Deleting…" : "Delete Event"}
            </Button>
          </div>
        </Dialog>
      ) : null}
    </Container>
  );
}
