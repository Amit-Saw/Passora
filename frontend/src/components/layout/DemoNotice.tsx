import { Info, X } from "lucide-react";
import { useEffect, useLayoutEffect, useRef, useState } from "react";

const dismissalKey = "passora-demo-notice-dismissed";

function firstVisit(): boolean {
  try {
    return window.localStorage.getItem(dismissalKey) !== "true";
  } catch {
    return true;
  }
}

export function DemoNotice() {
  const [open, setOpen] = useState(firstVisit);
  const [reopened, setReopened] = useState(false);
  const triggerRef = useRef<HTMLButtonElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);

  function dismiss() {
    setOpen(false);
    setReopened(false);
    try {
      window.localStorage.setItem(dismissalKey, "true");
    } catch {
      // Private browsing may disable storage; the notice remains dismissible.
    }
    if (document.activeElement === closeRef.current) {
      triggerRef.current?.focus();
    }
  }

  function reopen() {
    setOpen(true);
    setReopened(true);
  }

  useLayoutEffect(() => {
    if (open && reopened) {
      closeRef.current?.focus();
    }
  }, [open, reopened]);

  useEffect(() => {
    if (!open) {
      return;
    }
    function handleEscape(event: KeyboardEvent) {
      if (event.key === "Escape") {
        dismiss();
      }
    }
    document.addEventListener("keydown", handleEscape);
    return () => document.removeEventListener("keydown", handleEscape);
  }, [open]);

  return (
    <>
      <button
        ref={triggerRef}
        type="button"
        aria-label="Show demo information"
        aria-expanded={open}
        aria-controls="demo-information"
        className="inline-flex size-11 items-center justify-center rounded-lg text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
        onClick={reopen}
      >
        <Info aria-hidden="true" size={19} />
      </button>
      {open ? (
        <div
          id="demo-information"
          role="region"
          aria-label="Demo information"
          aria-live="polite"
          className="fixed right-4 top-20 z-50 w-[min(21rem,calc(100vw-2rem))] rounded-xl border border-input-border bg-surface-elevated p-4 pr-12 text-left text-sm text-foreground shadow-xl"
        >
          <p className="font-semibold">About this demo</p>
          <p className="mt-1 leading-relaxed text-secondary-foreground">
            Demo events, venues, and tickets are fictional. Imagery is
            illustrative; photo attribution appears on event pages.
          </p>
          <button
            ref={closeRef}
            type="button"
            aria-label="Dismiss demo information"
            className="absolute right-2 top-2 inline-flex size-9 items-center justify-center rounded-lg hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
            onClick={dismiss}
          >
            <X aria-hidden="true" size={18} />
          </button>
        </div>
      ) : null}
    </>
  );
}
