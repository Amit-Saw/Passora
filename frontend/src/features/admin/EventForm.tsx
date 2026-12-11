import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { useForm, useWatch } from "react-hook-form";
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
  description: z.string().max(5000),
  image_url: z
    .string()
    .max(500)
    .refine(
      (value) =>
        !value || /^https:\/\/images\.pexels\.com\/photos\//.test(value),
      "Use an approved Pexels image URL.",
    ),
  banner_url: z
    .string()
    .max(500)
    .refine(
      (value) =>
        !value || /^https:\/\/images\.pexels\.com\/photos\//.test(value),
      "Use an approved Pexels banner URL.",
    ),
  image_alt: z.string().max(300),
  image_source: z.string().max(100),
  image_source_url: z
    .string()
    .max(500)
    .refine(
      (value) => !value || /^https:\/\/www\.pexels\.com\/photo\//.test(value),
      "Use a Pexels photo source page.",
    ),
  image_credit: z.string().max(200),
  is_demo: z.boolean(),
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
  description: string | null;
  image_url: string | null;
  banner_url: string | null;
  image_alt: string | null;
  image_source: string | null;
  image_source_url: string | null;
  image_credit: string | null;
  is_demo: boolean;
};

type EventFormProps = {
  event?: EventRecord;
  isPending: boolean;
  operationError: string | null;
  onSubmit: (values: EventFormValues) => void;
  onCancel: () => void;
};

function AdminImagePreview({ url }: { url: string }) {
  const [failed, setFailed] = useState(false);
  const safe = /^https:\/\/images\.pexels\.com\/photos\//.test(url);
  if (!safe || failed) {
    return null;
  }
  return (
    <div className="mt-5 overflow-hidden rounded-xl border border-border bg-muted">
      <img
        src={url}
        alt="Event card preview"
        className="aspect-video w-full object-cover"
        onError={() => setFailed(true)}
      />
    </div>
  );
}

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
    control,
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
      description: event?.description ?? "",
      image_url: event?.image_url ?? "",
      banner_url: event?.banner_url ?? "",
      image_alt: event?.image_alt ?? "",
      image_source: event?.image_source ?? "",
      image_source_url: event?.image_source_url ?? "",
      image_credit: event?.image_credit ?? "",
      is_demo: event?.is_demo ?? false,
    },
  });
  const imageUrl = useWatch({ control, name: "image_url" });

  function submit(values: FormValues) {
    const common = {
      event_code: values.event_code,
      name: values.name,
      venue: values.venue,
      category: values.category,
      starts_at: localDateTimeToUtc(values.date, values.time),
      ticket_price: values.ticket_price,
      description: values.description || null,
      image_url: values.image_url || null,
      banner_url: values.banner_url || null,
      image_alt: values.image_alt || null,
      image_source: values.image_source || null,
      image_source_url: values.image_source_url || null,
      image_credit: values.image_credit || null,
      is_demo: values.is_demo,
    };

    if (event) {
      onSubmit({ ...common, total_capacity: values.inventory });
      return;
    }
    onSubmit({ ...common, available_seats: values.inventory });
  }

  return (
    <form className="space-y-8" onSubmit={handleSubmit(submit)} noValidate>
      <section className="rounded-2xl border border-border bg-surface p-6 sm:p-8">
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
              className="min-h-12 w-full rounded-xl border border-input-border bg-input px-4 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-focus-ring/25"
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

      <section className="rounded-2xl border border-border bg-surface p-6 sm:p-8">
        <h2 className="text-lg font-semibold">Presentation</h2>
        <div className="mt-5 grid gap-5 md:grid-cols-2">
          <div className="md:col-span-2">
            <FormField
              label="Description"
              htmlFor="event-description"
              error={errors.description?.message}
            >
              <textarea
                id="event-description"
                rows={5}
                maxLength={5000}
                className="w-full rounded-xl border border-input-border bg-input p-4 text-sm outline-none transition-colors focus:border-primary focus:ring-2 focus:ring-focus-ring/25"
                {...register("description")}
              />
            </FormField>
          </div>
          <FormField
            label="Card image URL"
            htmlFor="event-image-url"
            error={errors.image_url?.message}
          >
            <Input id="event-image-url" {...register("image_url")} />
          </FormField>
          <FormField
            label="Banner URL"
            htmlFor="event-banner-url"
            error={errors.banner_url?.message}
          >
            <Input id="event-banner-url" {...register("banner_url")} />
          </FormField>
          <FormField
            label="Image alt text"
            htmlFor="event-image-alt"
            error={errors.image_alt?.message}
          >
            <Input id="event-image-alt" {...register("image_alt")} />
          </FormField>
          <FormField
            label="Image source"
            htmlFor="event-image-source"
            error={errors.image_source?.message}
          >
            <Input id="event-image-source" {...register("image_source")} />
          </FormField>
          <FormField
            label="Image source URL"
            htmlFor="event-source-url"
            error={errors.image_source_url?.message}
          >
            <Input id="event-source-url" {...register("image_source_url")} />
          </FormField>
          <FormField
            label="Image credit"
            htmlFor="event-credit"
            error={errors.image_credit?.message}
          >
            <Input id="event-credit" {...register("image_credit")} />
          </FormField>
        </div>
        <AdminImagePreview key={imageUrl} url={imageUrl} />
        <label className="mt-5 flex items-center gap-2 text-sm">
          <input type="checkbox" {...register("is_demo")} /> Demo event
          (fictional)
        </label>
      </section>

      <section className="rounded-2xl border border-border bg-surface p-6 sm:p-8">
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

      <section className="rounded-2xl border border-border bg-surface p-6 sm:p-8">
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
          className="rounded-xl bg-danger-subtle p-4 text-sm text-danger"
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
