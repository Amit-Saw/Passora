import { Ticket } from "lucide-react";
import { useState } from "react";

import type { EventRecord } from "./events-api";

type EventImageProps = {
  event: EventRecord;
  banner?: boolean;
};

export function EventImage({ event, banner = false }: EventImageProps) {
  const [failed, setFailed] = useState(false);
  const url =
    (banner ? event.banner_url || event.image_url : event.image_url) ?? "";
  const safeUrl = /^https:\/\/images\.pexels\.com\/photos\//.test(url);

  return (
    <div className="flex aspect-video w-full items-center justify-center overflow-hidden bg-gradient-to-br from-primary-subtle to-muted text-primary">
      {safeUrl && !failed ? (
        <img
          src={url}
          alt={event.image_alt || `Illustrative photo for ${event.name}`}
          className="h-full w-full object-cover transition-transform duration-300 group-hover:scale-[1.03]"
          loading="lazy"
          onError={() => setFailed(true)}
        />
      ) : (
        <Ticket aria-hidden="true" size={banner ? 64 : 40} />
      )}
    </div>
  );
}
