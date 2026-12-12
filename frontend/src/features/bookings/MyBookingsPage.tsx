import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { Link } from "react-router-dom";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { Dialog } from "../../components/ui/Dialog";
import { ApiError } from "../../lib/api-client";
import { BookingCard } from "./BookingCard";
import {
  cancelBooking,
  listBookings,
  type BookingRecord,
} from "./bookings-api";

type BookingTab = "UPCOMING" | "PAST" | "CANCELLED";

function classifyBooking(
  booking: BookingRecord,
  mountedAt: number,
): BookingTab {
  if (booking.status === "CANCELLED") {
    return "CANCELLED";
  }
  return new Date(booking.event.starts_at).getTime() > mountedAt
    ? "UPCOMING"
    : "PAST";
}

const tabs: Array<{ value: BookingTab; label: string }> = [
  { value: "UPCOMING", label: "Upcoming" },
  { value: "PAST", label: "Past" },
  { value: "CANCELLED", label: "Cancelled" },
];

export function MyBookingsPage() {
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<BookingTab>("UPCOMING");
  const [selectedBooking, setSelectedBooking] = useState<BookingRecord | null>(
    null,
  );
  const [operationError, setOperationError] = useState<string | null>(null);
  const [mountedAt] = useState(() => Date.now());
  const query = useQuery({
    queryKey: ["bookings", "me"],
    queryFn: listBookings,
  });

  const mutation = useMutation({
    mutationFn: cancelBooking,
    onSuccess: async () => {
      setSelectedBooking(null);
      setOperationError(null);
      await queryClient.invalidateQueries({ queryKey: ["bookings", "me"] });
    },
    onError(error) {
      setOperationError(
        error instanceof ApiError
          ? error.message
          : "Unable to cancel this booking. Try again.",
      );
    },
  });

  const filteredBookings =
    query.data?.filter(
      (booking) => classifyBooking(booking, mountedAt) === activeTab,
    ) ?? [];

  return (
    <Container>
      <div className="py-10 sm:py-14">
        <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
          My bookings
        </h1>
        <p className="mt-3 text-muted-foreground">
          Your upcoming experiences and reservation history.
        </p>

        <div
          className="mt-8 flex w-fit gap-1 rounded-2xl border border-border bg-muted p-1.5"
          role="tablist"
          aria-label="Booking lifecycle"
        >
          {tabs.map((tab) => (
            <button
              key={tab.value}
              type="button"
              role="tab"
              aria-selected={activeTab === tab.value}
              className={`min-h-11 rounded-xl px-4 text-sm font-semibold transition-colors ${
                activeTab === tab.value
                  ? "bg-surface text-foreground shadow-sm"
                  : "text-secondary-foreground hover:text-foreground"
              }`}
              onClick={() => setActiveTab(tab.value)}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <div className="mt-6">
          {query.isPending ? (
            <div role="status">
              <span className="sr-only">Loading bookings</span>
              <div className="h-44 animate-pulse rounded-2xl bg-skeleton" />
            </div>
          ) : null}
          {query.isError ? (
            <div className="rounded-2xl border border-danger bg-danger-subtle p-6">
              <h2 className="font-semibold">Unable to retrieve bookings</h2>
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
          {query.isSuccess && filteredBookings.length === 0 ? (
            <div className="rounded-2xl border border-border bg-surface p-10 text-center">
              <h2 className="text-lg font-semibold">
                No {activeTab.toLowerCase()} bookings
              </h2>
              <p className="mt-2 text-sm text-muted-foreground">
                Your reservations in this lifecycle will appear here.
              </p>
              <Link
                to="/events"
                className="mt-5 inline-flex min-h-11 items-center justify-center rounded-xl bg-primary px-5 text-sm font-semibold text-primary-foreground hover:bg-primary-hover"
              >
                Explore Events
              </Link>
            </div>
          ) : null}
          {query.isSuccess && filteredBookings.length > 0 ? (
            <div className="grid gap-4">
              {filteredBookings.map((booking) => (
                <BookingCard
                  key={booking.id}
                  booking={booking}
                  onCancel={(selected) => {
                    setOperationError(null);
                    setSelectedBooking(selected);
                  }}
                />
              ))}
            </div>
          ) : null}
        </div>
      </div>

      {selectedBooking ? (
        <Dialog
          title="Cancel booking"
          description="This reservation will be cancelled. This action does not represent a financial refund."
          onClose={() => {
            if (!mutation.isPending) {
              setSelectedBooking(null);
              setOperationError(null);
            }
          }}
        >
          <div className="rounded-lg bg-muted p-4">
            <p className="font-semibold">{selectedBooking.event.name}</p>
            <p className="mt-1 text-sm text-secondary-foreground">
              {selectedBooking.ticket_count}{" "}
              {selectedBooking.ticket_count === 1 ? "ticket" : "tickets"}
            </p>
          </div>
          {operationError ? (
            <p className="mt-4 text-sm text-danger" role="alert">
              {operationError}
            </p>
          ) : null}
          <div className="mt-6 flex justify-end gap-3">
            <Button
              type="button"
              variant="ghost"
              disabled={mutation.isPending}
              onClick={() => setSelectedBooking(null)}
            >
              Keep booking
            </Button>
            <Button
              type="button"
              variant="outline"
              disabled={mutation.isPending}
              onClick={() => mutation.mutate(selectedBooking.id)}
            >
              {mutation.isPending ? "Cancelling…" : "Confirm cancellation"}
            </Button>
          </div>
        </Dialog>
      ) : null}
    </Container>
  );
}
