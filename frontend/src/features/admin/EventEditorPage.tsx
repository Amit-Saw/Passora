import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import { Container } from "../../components/ui/Container";
import { ApiError } from "../../lib/api-client";
import {
  createEvent,
  getEvent,
  updateEvent,
  type EventCreateInput,
  type EventUpdateInput,
} from "../events/events-api";
import { EventForm, type EventFormValues } from "./EventForm";
import { EventImageUpload } from "./EventImageUpload";

export function EventEditorPage() {
  const { eventId } = useParams<{ eventId: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [operationError, setOperationError] = useState<string | null>(null);
  const eventQuery = useQuery({
    queryKey: ["events", eventId],
    queryFn: () => getEvent(eventId ?? ""),
    enabled: Boolean(eventId),
  });

  const mutation = useMutation({
    mutationFn: (values: EventFormValues) =>
      eventId
        ? updateEvent(eventId, values as EventUpdateInput)
        : createEvent(values as EventCreateInput),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["admin-events"] });
      navigate("/admin/events", { replace: true });
    },
    onError(error) {
      setOperationError(
        error instanceof ApiError
          ? error.message
          : "Unable to save the event. Try again.",
      );
    },
  });

  if (eventId && eventQuery.isPending) {
    return (
      <Container>
        <p className="py-16" role="status">
          Loading event
        </p>
      </Container>
    );
  }

  if (eventId && (eventQuery.isError || !eventQuery.data)) {
    return (
      <Container>
        <div className="py-16">
          <h1 className="text-3xl font-semibold">Event unavailable</h1>
          <p className="mt-3 text-muted-foreground">
            This event could not be retrieved.
          </p>
        </div>
      </Container>
    );
  }

  return (
    <Container>
      <div className="py-10">
        <h1 className="text-3xl font-semibold">
          {eventId ? "Edit event" : "Create event"}
        </h1>
        <p className="mt-2 text-muted-foreground">
          {eventId
            ? "Update event metadata and approved capacity."
            : "Create an upcoming event with initial inventory."}
        </p>
        <div className="mt-8 max-w-4xl">
          <EventForm
            event={eventQuery.data}
            isPending={mutation.isPending}
            operationError={operationError}
            onSubmit={(values) => {
              setOperationError(null);
              mutation.mutate(values);
            }}
            onCancel={() => navigate("/admin/events")}
          />
          {eventId && <EventImageUpload eventId={eventId} />}
        </div>
      </div>
    </Container>
  );
}
