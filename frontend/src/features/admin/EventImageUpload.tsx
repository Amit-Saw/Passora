import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";

import { ApiError } from "../../lib/api-client";
import { uploadEventImage } from "../events/events-api";

export function EventImageUpload({ eventId }: { eventId: string }) {
  const [file, setFile] = useState<File | null>(null);
  const [alt, setAlt] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const queryClient = useQueryClient();
  const upload = useMutation({
    mutationFn: () => uploadEventImage(eventId, file as File, alt.trim()),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["events", eventId] });
      await queryClient.invalidateQueries({ queryKey: ["admin-events"] });
      await queryClient.invalidateQueries({
        queryKey: ["event-image-url", eventId],
      });
      setMessage("Image uploaded.");
    },
    onError(error) {
      setMessage(
        error instanceof ApiError
          ? error.message
          : "Unable to upload the image. Try again.",
      );
    },
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file || !alt.trim()) {
      setMessage("Choose an image and describe it before uploading.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setMessage("The image must be 5 MB or smaller.");
      return;
    }
    setMessage(null);
    upload.mutate();
  }

  return (
    <section className="mt-8 rounded-xl border border-border p-5">
      <h2 className="text-xl font-semibold">Private event image</h2>
      <p className="mt-2 text-sm text-muted-foreground">
        Choose a JPEG, PNG or WebP image up to 5 MB. An uploaded image replaces
        the displayed event photo; private access is granted with short-lived
        links.
      </p>
      <form className="mt-4 flex flex-col gap-4" onSubmit={submit}>
        <label htmlFor="event-image-file">Upload event image</label>
        <input
          id="event-image-file"
          type="file"
          accept="image/jpeg,image/png,image/webp"
          onChange={(event) => setFile(event.target.files?.[0] ?? null)}
        />
        <label htmlFor="event-image-description">Image description</label>
        <input
          id="event-image-description"
          type="text"
          maxLength={300}
          value={alt}
          onChange={(event) => setAlt(event.target.value)}
          className="rounded-lg border border-border bg-surface px-3 py-2 text-foreground"
        />
        <button
          type="submit"
          disabled={upload.isPending}
          className="w-fit rounded-lg bg-primary px-4 py-2 text-primary-foreground disabled:opacity-50"
        >
          {upload.isPending ? "Uploading…" : "Upload image"}
        </button>
      </form>
      {message && (
        <p role="status" className="mt-3">
          {message}
        </p>
      )}
    </section>
  );
}
