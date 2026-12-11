import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { formatCurrency, formatEventDate } from "../../lib/formatters";
import { listAdminEvents } from "../events/events-api";

export function AdminEventsPage() {
  const query = useQuery({
    queryKey: ["admin-events"],
    queryFn: listAdminEvents,
  });

  return (
    <Container>
      <div className="py-10">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-semibold">Manage events</h1>
            <p className="mt-2 text-muted-foreground">
              Review event details and inventory.
            </p>
          </div>
          <Link
            to="/admin/events/new"
            className="inline-flex min-h-11 items-center justify-center rounded-lg bg-primary px-5 text-sm font-semibold text-white"
          >
            Create Event
          </Link>
        </div>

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
          <div className="mt-8 overflow-x-auto rounded-xl border border-border bg-surface">
            <table className="min-w-full divide-y divide-border text-left text-sm">
              <thead className="bg-muted">
                <tr>
                  <th className="px-5 py-4 font-semibold">Event</th>
                  <th className="px-5 py-4 font-semibold">Date</th>
                  <th className="px-5 py-4 font-semibold">Price</th>
                  <th className="px-5 py-4 font-semibold">Capacity</th>
                  <th className="px-5 py-4 font-semibold">Available</th>
                  <th className="px-5 py-4 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {query.data.map((event) => (
                  <tr key={event.id}>
                    <td className="px-5 py-4">
                      <h2 className="font-semibold">{event.name}</h2>
                      <p className="mt-1 text-xs text-muted-foreground">
                        {event.event_code} · {event.category}
                      </p>
                    </td>
                    <td className="px-5 py-4">
                      {formatEventDate(event.starts_at)}
                    </td>
                    <td className="px-5 py-4">
                      {formatCurrency(event.ticket_price)}
                    </td>
                    <td className="px-5 py-4">{event.total_capacity}</td>
                    <td className="px-5 py-4">
                      {event.available_seats} available
                    </td>
                    <td className="px-5 py-4">
                      <Link
                        to={`/admin/events/${event.id}/edit`}
                        className="font-semibold text-primary"
                      >
                        Edit
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
      </div>
    </Container>
  );
}
