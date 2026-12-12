import { Ticket } from "lucide-react";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";

import { getEventImageUrl, type EventRecord } from "./events-api";

type EventImageProps = {
  event: EventRecord;
  banner?: boolean;
};

export function EventImage({ event, banner = false }: EventImageProps) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);
  const uploadedImage = useQuery({
    queryKey: ["event-image-url", event.id],
    queryFn: () => getEventImageUrl(event.id),
    enabled: event.has_uploaded_image === true,
    retry: false,
    staleTime: 10 * 60 * 1000,
  });
  const candidate = uploadedImage.data;
  let trustedUpload = false;
  if (candidate) {
    try {
      const parsed = new URL(candidate);
      trustedUpload =
        parsed.protocol === "https:" &&
        parsed.hostname.endsWith(".neon.tech") &&
        parsed.hostname.includes(".storage.") &&
        parsed.pathname.startsWith(`/uploads/events/${event.id}/`);
    } catch {
      trustedUpload = false;
    }
  }
  const url =
    (trustedUpload && candidate) ||
    (banner ? event.banner_url || event.image_url : event.image_url) ||
    "";
  const safeUrl =
    trustedUpload || /^https:\/\/images\.pexels\.com\/photos\//.test(url);
  const failed = failedUrl === url;

  return (
    <div className="flex aspect-video w-full items-center justify-center overflow-hidden bg-gradient-to-br from-primary-subtle to-muted text-primary">
      {safeUrl && !failed ? (
        <img
          src={url}
          alt={event.image_alt || `Illustrative photo for ${event.name}`}
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
          loading="lazy"
          onError={() => setFailedUrl(url)}
        />
      ) : (
        <Ticket aria-hidden="true" size={banner ? 64 : 40} />
      )}
    </div>
  );
}
