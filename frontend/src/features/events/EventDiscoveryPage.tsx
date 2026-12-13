import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { Search, SlidersHorizontal } from "lucide-react";
import { useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";

import { Button } from "../../components/ui/Button";
import { Container } from "../../components/ui/Container";
import { FormField } from "../../components/ui/FormField";
import { Input } from "../../components/ui/Input";
import { useAuth } from "../auth/useAuth";
import { ApiError } from "../../lib/api-client";
import { EventCard } from "./EventCard";
import {
  eventCategories,
  listEventsPage,
  listPublicEventsPage,
  type EventCategory,
  type EventFilters,
} from "./events-api";

export const EVENTS_PAGE_SIZE = 12;

function pageWindow(current: number, total: number): number[] {
  if (total <= 7) {
    return Array.from({ length: total }, (_, index) => index + 1);
  }
  const start = Math.max(1, Math.min(current - 2, total - 4));
  return Array.from({ length: 5 }, (_, index) => start + index);
}

const categoryLabels: Record<EventCategory, string> = {
  CONCERT: "Concert",
  CONFERENCE: "Conference",
  SPORTS: "Sports",
  THEATRE: "Theatre",
};

function filtersFromParams(parameters: URLSearchParams): EventFilters {
  const category = parameters.get("category");
  return {
    name: parameters.get("name") ?? undefined,
    venue: parameters.get("venue") ?? undefined,
    category:
      category && eventCategories.includes(category as EventCategory)
        ? (category as EventCategory)
        : undefined,
    date_from: parameters.get("date_from") ?? undefined,
    date_to: parameters.get("date_to") ?? undefined,
    min_price: parameters.get("min_price") ?? undefined,
    max_price: parameters.get("max_price") ?? undefined,
  };
}

function hasFilters(filters: EventFilters): boolean {
  return Object.values(filters).some(Boolean);
}

function localDateToUtc(value: string, endOfDay: boolean): string {
  const time = endOfDay ? "T23:59:59.999" : "T00:00:00.000";
  return new Date(`${value}${time}`).toISOString();
}

export function EventDiscoveryPage() {
  const { isAuthenticated } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const filters = useMemo(
    () => filtersFromParams(searchParams),
    [searchParams],
  );
  const [name, setName] = useState(filters.name ?? "");
  const [advancedOpen, setAdvancedOpen] = useState(false);
  const [venue, setVenue] = useState(filters.venue ?? "");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [minPrice, setMinPrice] = useState(filters.min_price ?? "");
  const [maxPrice, setMaxPrice] = useState(filters.max_price ?? "");
  const [filterError, setFilterError] = useState<string | null>(null);

  const requestedPage = Number(searchParams.get("page") ?? "1");
  const page =
    Number.isInteger(requestedPage) && requestedPage >= 1 ? requestedPage : 1;
  const query = useQuery({
    queryKey: ["events", filters, page, isAuthenticated],
    queryFn: () =>
      isAuthenticated
        ? listEventsPage(filters, page, EVENTS_PAGE_SIZE)
        : listPublicEventsPage(filters, page, EVENTS_PAGE_SIZE),
    retry: false,
    placeholderData: keepPreviousData,
  });

  function goToPage(next: number) {
    const parameters = new URLSearchParams(searchParams);
    if (next <= 1) {
      parameters.delete("page");
    } else {
      parameters.set("page", String(next));
    }
    setSearchParams(parameters);
  }

  function updateParams(next: EventFilters) {
    const parameters = new URLSearchParams();
    Object.entries(next).forEach(([key, value]) => {
      if (value) {
        parameters.set(key, value);
      }
    });
    setSearchParams(parameters);
  }

  function submitSearch(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    updateParams({ ...filters, name: name.trim() || undefined });
  }

  function selectCategory(category?: EventCategory) {
    updateParams({ ...filters, category });
  }

  function applyAdvancedFilters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const minimum = minPrice === "" ? null : Number(minPrice);
    const maximum = maxPrice === "" ? null : Number(maxPrice);

    if (minimum !== null && maximum !== null && minimum > maximum) {
      setFilterError("Minimum price cannot exceed maximum price.");
      return;
    }

    if (
      (dateFrom && dateTo && dateFrom > dateTo) ||
      (minimum !== null && minimum < 0) ||
      (maximum !== null && maximum < 0)
    ) {
      setFilterError("Use a valid date range and non-negative prices.");
      return;
    }

    setFilterError(null);
    updateParams({
      ...filters,
      venue: venue.trim() || undefined,
      date_from: dateFrom ? localDateToUtc(dateFrom, false) : undefined,
      date_to: dateTo ? localDateToUtc(dateTo, true) : undefined,
      min_price: minPrice || undefined,
      max_price: maxPrice || undefined,
    });
  }

  function clearFilters() {
    setName("");
    setVenue("");
    setDateFrom("");
    setDateTo("");
    setMinPrice("");
    setMaxPrice("");
    setFilterError(null);
    setSearchParams({});
  }

  return (
    <Container>
      <div className="py-10 sm:py-14">
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-[0.24em] text-primary">
            Upcoming experiences
          </p>
          <h1 className="mt-3 text-3xl font-semibold tracking-tight sm:text-4xl">
            Explore events
          </h1>
          <p className="mt-3 text-muted-foreground">
            Find the right event by name, category, venue, date, or ticket
            price.
          </p>
        </div>

        <form
          className="mt-8 flex flex-col gap-3 sm:flex-row"
          onSubmit={submitSearch}
          role="search"
        >
          <label className="sr-only" htmlFor="event-search">
            Search events
          </label>
          <div className="relative flex-1">
            <Search
              aria-hidden="true"
              className="absolute left-3 top-3 text-muted-foreground"
              size={20}
            />
            <Input
              id="event-search"
              type="search"
              className="pl-10"
              placeholder="Search by event name"
              value={name}
              onChange={(event) => setName(event.target.value)}
            />
          </div>
          <Button type="submit">Search</Button>
          <Button
            type="button"
            variant="outline"
            aria-expanded={advancedOpen}
            onClick={() => setAdvancedOpen((open) => !open)}
          >
            <SlidersHorizontal aria-hidden="true" className="mr-2" size={18} />
            Advanced filters
          </Button>
        </form>

        <div className="mt-5 flex gap-2 overflow-x-auto pb-2">
          <button
            type="button"
            aria-pressed={!filters.category}
            className={`min-h-11 shrink-0 rounded-full border px-4 text-sm font-semibold transition-colors ${
              !filters.category
                ? "border-primary/40 bg-primary-subtle text-primary"
                : "border-border bg-surface text-foreground hover:bg-muted"
            }`}
            onClick={() => selectCategory()}
          >
            All
          </button>
          {eventCategories.map((category) => (
            <button
              key={category}
              type="button"
              aria-pressed={filters.category === category}
              className={`min-h-11 shrink-0 rounded-full border px-4 text-sm font-semibold transition-colors ${
                filters.category === category
                  ? "border-primary/40 bg-primary-subtle text-primary"
                  : "border-border bg-surface text-foreground hover:bg-muted"
              }`}
              onClick={() => selectCategory(category)}
            >
              {categoryLabels[category]}
            </button>
          ))}
        </div>

        {advancedOpen ? (
          <form
            className="mt-6 rounded-2xl border border-border bg-surface p-5 shadow-sm sm:p-6"
            onSubmit={applyAdvancedFilters}
          >
            <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
              <FormField label="Venue" htmlFor="venue-filter">
                <Input
                  id="venue-filter"
                  value={venue}
                  onChange={(event) => setVenue(event.target.value)}
                />
              </FormField>
              <FormField label="Start date" htmlFor="date-from-filter">
                <Input
                  id="date-from-filter"
                  type="date"
                  value={dateFrom}
                  onChange={(event) => setDateFrom(event.target.value)}
                />
              </FormField>
              <FormField label="End date" htmlFor="date-to-filter">
                <Input
                  id="date-to-filter"
                  type="date"
                  value={dateTo}
                  onChange={(event) => setDateTo(event.target.value)}
                />
              </FormField>
              <FormField label="Minimum price" htmlFor="min-price-filter">
                <Input
                  id="min-price-filter"
                  type="number"
                  min="0"
                  step="0.01"
                  value={minPrice}
                  onChange={(event) => setMinPrice(event.target.value)}
                />
              </FormField>
              <FormField label="Maximum price" htmlFor="max-price-filter">
                <Input
                  id="max-price-filter"
                  type="number"
                  min="0"
                  step="0.01"
                  value={maxPrice}
                  onChange={(event) => setMaxPrice(event.target.value)}
                />
              </FormField>
            </div>
            {filterError ? (
              <p className="mt-4 text-sm text-danger" role="alert">
                {filterError}
              </p>
            ) : null}
            <div className="mt-5 flex flex-wrap gap-3">
              <Button type="submit">Apply filters</Button>
              {hasFilters(filters) ? (
                <Button type="button" variant="ghost" onClick={clearFilters}>
                  Clear filters
                </Button>
              ) : null}
            </div>
          </form>
        ) : null}

        {hasFilters(filters) ? (
          <div className="mt-6 flex items-center justify-between gap-4">
            <p className="text-sm text-muted-foreground">
              {query.data?.total ?? 0} matching events
            </p>
            <Button type="button" variant="ghost" onClick={clearFilters}>
              Clear filters
            </Button>
          </div>
        ) : null}

        <div className="mt-8">
          {query.isPending ? (
            <div
              className="grid gap-5 md:grid-cols-2 lg:grid-cols-3"
              role="status"
            >
              <span className="sr-only">Loading events</span>
              {[0, 1, 2, 3, 4, 5].map((item) => (
                <div
                  key={item}
                  className="h-[26rem] animate-pulse rounded-2xl border border-border bg-skeleton"
                />
              ))}
            </div>
          ) : null}

          {query.isError ? (
            <div className="rounded-2xl border border-danger bg-danger-subtle p-6">
              <h2 className="text-lg font-semibold">
                Unable to retrieve events
              </h2>
              <p className="mt-2 text-sm text-muted-foreground">
                {query.error instanceof ApiError
                  ? query.error.message
                  : "Please try again."}
              </p>
              <Button
                type="button"
                variant="outline"
                className="mt-5"
                onClick={() => query.refetch()}
              >
                Retry
              </Button>
            </div>
          ) : null}

          {query.isSuccess && query.data.items.length === 0 ? (
            <div className="rounded-2xl border border-border bg-surface p-10 text-center">
              <h2 className="text-lg font-semibold">
                {page > 1
                  ? "No events on this page"
                  : hasFilters(filters)
                    ? "No events match your filters"
                    : "No upcoming events"}
              </h2>
              <p className="mt-2 text-sm text-muted-foreground">
                {page > 1
                  ? "This page is past the end of the results."
                  : hasFilters(filters)
                    ? "Try removing a filter to broaden your search."
                    : "Check back later for new experiences."}
              </p>
              {page > 1 ? (
                <Button
                  type="button"
                  variant="outline"
                  className="mt-5"
                  onClick={() => goToPage(1)}
                >
                  Go to first page
                </Button>
              ) : hasFilters(filters) ? (
                <Button
                  type="button"
                  variant="outline"
                  className="mt-5"
                  onClick={clearFilters}
                >
                  Clear filters
                </Button>
              ) : null}
            </div>
          ) : null}

          {query.isSuccess && query.data.items.length > 0 ? (
            <>
              <p className="mb-4 text-sm text-muted-foreground" role="status">
                Showing{" "}
                {Math.min((page - 1) * EVENTS_PAGE_SIZE + 1, query.data.total)}
                &ndash;
                {Math.min(page * EVENTS_PAGE_SIZE, query.data.total)} of{" "}
                {query.data.total} events
              </p>
              <div className="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
                {query.data.items.map((item) => (
                  <EventCard key={item.id} event={item} />
                ))}
              </div>
              {query.data.totalPages > 1 ? (
                <nav
                  aria-label="Event pagination"
                  className="mt-10 flex flex-wrap items-center justify-center gap-2"
                >
                  <Button
                    type="button"
                    variant="outline"
                    disabled={page <= 1}
                    onClick={() => goToPage(page - 1)}
                  >
                    Previous
                  </Button>
                  {pageWindow(page, query.data.totalPages).map((number) => (
                    <button
                      key={number}
                      type="button"
                      aria-label={`Page ${number}`}
                      aria-current={number === page ? "page" : undefined}
                      className={`min-h-11 min-w-11 rounded-xl border px-3 text-sm font-semibold transition-colors ${
                        number === page
                          ? "border-primary/40 bg-primary-subtle text-primary"
                          : "border-border bg-surface text-foreground hover:bg-muted"
                      }`}
                      onClick={() => goToPage(number)}
                    >
                      {number}
                    </button>
                  ))}
                  <Button
                    type="button"
                    variant="outline"
                    disabled={page >= query.data.totalPages}
                    onClick={() => goToPage(page + 1)}
                  >
                    Next
                  </Button>
                </nav>
              ) : null}
            </>
          ) : null}
        </div>
      </div>
    </Container>
  );
}
