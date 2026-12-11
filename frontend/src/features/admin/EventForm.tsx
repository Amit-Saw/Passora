import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button } from "../../components/ui/Button";
import { FormField } from "../../components/ui/FormField";
import { Input } from "../../components/ui/Input";
import {
  eventCategories,
  type EventCategory,
  type EventRecord,
} from "../events/events-api";

const formSchema = z.object({
  event_code: z.string().trim().min(1, "Event code is required").max(32),
  name: z.string().trim().min(1, "Event name is required").max(150),
  venue: z.string().trim().min(1, "Venue is required").max(200),
  category: z.enum(eventCategories),
  date: z.string().min(1, "Event date is required"),
  time: z.string().min(1, "Event time is required"),
  ticket_price: z
    .string()
    .min(1, "Ticket price is required")
    .refine((value) => Number.isFinite(Number(value)) && Number(value) >= 0, {
      message: "Ticket price must be non-negative.",
    }),
  inventory: z.coerce
    .number()
    .int("Inventory must be a whole number.")
    .min(0, "Inventory cannot be negative.")
    .max(1_000_000),
});

type FormInput = z.input<typeof formSchema>;
type FormValues = z.output<typeof formSchema>;

export type EventFormValues = {
  event_code: string;
  name: string;
  venue: string;
  category: EventCategory;
  starts_at: string;
  ticket_price: string;
  available_seats?: number;
  total_capacity?: number;
};

type EventFormProps = {
  event?: EventRecord;
  isPending: boolean;
  operationError: string | null;
  onSubmit: (values: EventFormValues) => void;
  onCancel: () => void;
};

function toLocalParts(value: string): { date: string; time: string } {
  const date = new Date(value);
  const localDate = [
    date.getFullYear(),
    String(date.getMonth() + 1).padStart(2, "0"),
    String(date.getDate()).padStart(2, "0"),
  ].join("-");
  const localTime = [
    String(date.getHours()).padStart(2, "0"),
    String(date.getMinutes()).padStart(2, "0"),
  ].join(":");
  return { date: localDate, time: localTime };
}

function localDateTimeToUtc(date: string, time: string): string {
  return new Date(`${date}T${time}`).toISOString();
}

export function EventForm({
  event,
  isPending,
  operationError,
  onSubmit,
  onCancel,
}: EventFormProps) {
  const parts = event ? toLocalParts(event.starts_at) : null;
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<FormInput, unknown, FormValues>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      event_code: event?.event_code ?? "",
      name: event?.name ?? "",
      venue: event?.venue ?? "",
      category: event?.category ?? "CONCERT",
      date: parts?.date ?? "",
      time: parts?.time ?? "",
      ticket_price: event?.ticket_price ?? "",
      inventory: event?.total_capacity ?? 0,
    },
  });

  function submit(values: FormValues) {
    const common = {
      event_code: values.event_code,
      name: values.name,
      venue: values.venue,
      category: values.category,
      starts_at: localDateTimeToUtc(values.date, values.time),
      ticket_price: values.ticket_price,
    };

    if (event) {
      onSubmit({ ...common, total_capacity: values.inventory });
      return;
    }
    onSubmit({ ...common, available_seats: values.inventory });
  }

  return (
    <form className="space-y-8" onSubmit={handleSubmit(submit)} noValidate>
      <section className="rounded-xl border border-border bg-surface p-6">
        <h2 className="text-lg font-semibold">Event information</h2>
        <div className="mt-5 grid gap-5 md:grid-cols-2">
          <FormField
            label="Event code"
            htmlFor="event-code"
            error={errors.event_code?.message}
          >
            <Input id="event-code" {...register("event_code")} />
          </FormField>
          <FormField
            label="Event name"
            htmlFor="event-name"
            error={errors.name?.message}
          >
            <Input id="event-name" {...register("name")} />
          </FormField>
          <FormField
            label="Venue"
            htmlFor="event-venue"
            error={errors.venue?.message}
          >
            <Input id="event-venue" {...register("venue")} />
          </FormField>
          <FormField
            label="Category"
            htmlFor="event-category"
            error={errors.category?.message}
          >
            <select
              id="event-category"
              className="min-h-11 w-full rounded-lg border border-input-border bg-surface px-3 text-sm"
              {...register("category")}
            >
              {eventCategories.map((category) => (
                <option key={category} value={category}>
                  {category}
                </option>
              ))}
            </select>
          </FormField>
        </div>
      </section>

      <section className="rounded-xl border border-border bg-surface p-6">
        <h2 className="text-lg font-semibold">Scheduling</h2>
        <p className="mt-2 text-sm text-muted-foreground">
          Times are interpreted in your local timezone.
        </p>
        <div className="mt-5 grid gap-5 md:grid-cols-2">
          <FormField
            label="Event date"
            htmlFor="event-date"
            error={errors.date?.message}
          >
            <Input id="event-date" type="date" {...register("date")} />
          </FormField>
          <FormField
            label="Event time"
            htmlFor="event-time"
            error={errors.time?.message}
          >
            <Input id="event-time" type="time" {...register("time")} />
          </FormField>
        </div>
      </section>

      <section className="rounded-xl border border-border bg-surface p-6">
        <h2 className="text-lg font-semibold">Pricing and inventory</h2>
        <div className="mt-5 grid gap-5 md:grid-cols-2">
          <FormField
            label="Ticket price"
            htmlFor="ticket-price"
            error={errors.ticket_price?.message}
          >
            <Input
              id="ticket-price"
              type="number"
              min="0"
              step="0.01"
              {...register("ticket_price")}
            />
          </FormField>
          <FormField
            label={event ? "Total capacity" : "Initial available seats"}
            htmlFor="event-inventory"
            error={errors.inventory?.message}
          >
            <Input
              id="event-inventory"
              type="number"
              min="0"
              max="1000000"
              {...register("inventory")}
            />
          </FormField>
        </div>
        {event ? (
          <p className="mt-4 text-sm text-muted-foreground">
            {event.total_capacity - event.available_seats} allocated seats.
            Capacity increases use the Add Seats action.
          </p>
        ) : null}
      </section>

      {operationError ? (
        <p
          className="rounded-lg bg-danger-subtle p-4 text-sm text-danger"
          role="alert"
        >
          {operationError}
        </p>
      ) : null}
      <div className="flex justify-end gap-3">
        <Button type="button" variant="ghost" onClick={onCancel}>
          Cancel
        </Button>
        <Button type="submit" disabled={isPending}>
          {isPending
            ? event
              ? "Saving…"
              : "Creating…"
            : event
              ? "Save changes"
              : "Create event"}
        </Button>
      </div>
    </form>
  );
}
