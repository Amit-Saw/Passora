import { LogOut, Menu, Ticket, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../../features/auth/useAuth";
import { ThemeToggle } from "../../features/theme/ThemeToggle";
import { Container } from "../ui/Container";
import { DemoNotice } from "./DemoNotice";

const focusableSelector =
  'a[href], button:not(:disabled), input:not(:disabled), select:not(:disabled), textarea:not(:disabled), [tabindex]:not([tabindex="-1"])';

export function Header() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const { session, clearSession } = useAuth();
  const navigate = useNavigate();
  const menuButtonRef = useRef<HTMLButtonElement>(null);
  const drawerRef = useRef<HTMLDivElement>(null);
  const accountRef = useRef<HTMLDivElement>(null);
  const navigation = session
    ? [
        { label: "Explore Events", to: "/events" },
        { label: "My Bookings", to: "/my-bookings" },
        ...(session.user.role === "ADMIN"
          ? [{ label: "Admin", to: "/admin/events" }]
          : []),
      ]
    : [
        { label: "Explore Events", to: "/events" },
        { label: "Log In", to: "/login" },
        { label: "Sign Up", to: "/register" },
      ];

  useEffect(() => {
    if (!accountOpen) {
      return;
    }
    function handlePointerDown(event: MouseEvent) {
      if (!accountRef.current?.contains(event.target as Node)) {
        setAccountOpen(false);
      }
    }
    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setAccountOpen(false);
      }
    }
    document.addEventListener("mousedown", handlePointerDown);
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("mousedown", handlePointerDown);
      document.removeEventListener("keydown", handleKeyDown);
    };
  }, [accountOpen]);

  useEffect(() => {
    if (!menuOpen) {
      return;
    }
    const drawer = drawerRef.current;
    const trigger = menuButtonRef.current;
    const focusables = () =>
      Array.from(
        drawer?.querySelectorAll<HTMLElement>(focusableSelector) ?? [],
      );
    focusables()[0]?.focus();
    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        event.preventDefault();
        setMenuOpen(false);
        return;
      }
      if (event.key !== "Tab") {
        return;
      }
      const items = focusables();
      if (items.length === 0) {
        return;
      }
      const first = items[0];
      const last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }

    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      document.body.style.overflow = previousOverflow;
      trigger?.focus();
    };
  }, [menuOpen]);

  function logout() {
    clearSession();
    setAccountOpen(false);
    setMenuOpen(false);
    navigate("/", { replace: true });
  }

  return (
    <header className="sticky top-0 z-40 border-b border-border bg-surface/90 backdrop-blur">
      <Container>
        <div className="flex min-h-18 items-center justify-between gap-6">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-lg font-bold text-foreground"
          >
            <span className="inline-flex size-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
              <Ticket aria-hidden="true" size={20} />
            </span>
            Passora
          </Link>

          <div className="flex items-center gap-1 md:order-3">
            <ThemeToggle />
            <DemoNotice />
            <button
              ref={menuButtonRef}
              type="button"
              className="inline-flex size-11 items-center justify-center rounded-lg text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring md:hidden"
              aria-label={menuOpen ? "Close navigation" : "Open navigation"}
              aria-expanded={menuOpen}
              aria-controls="mobile-navigation"
              onClick={() => setMenuOpen((open) => !open)}
            >
              <Menu aria-hidden="true" />
            </button>
          </div>

          <nav
            aria-label="Primary navigation"
            className="hidden items-center gap-1 md:order-2 md:flex"
          >
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-lg px-4 py-2.5 text-sm font-medium transition-colors hover:bg-muted ${
                    isActive
                      ? "bg-primary-subtle text-primary"
                      : "text-secondary-foreground"
                  }`
                }
              >
                {item.label}
              </NavLink>
            ))}
            {session ? (
              <div ref={accountRef} className="relative ml-1">
                <button
                  type="button"
                  className="min-h-11 rounded-lg px-4 text-sm font-medium text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
                  aria-expanded={accountOpen}
                  aria-haspopup="menu"
                  onClick={() => setAccountOpen((open) => !open)}
                >
                  {session.user.name}
                </button>
                {accountOpen ? (
                  <div
                    aria-label="Account"
                    className="absolute right-0 top-12 w-60 rounded-xl border border-border bg-surface-elevated p-2 shadow-lg"
                  >
                    <p className="px-3 py-2 text-xs text-muted-foreground">
                      {session.user.email}
                    </p>
                    <button
                      type="button"
                      className="flex min-h-11 w-full items-center gap-2 rounded-lg px-3 text-left text-sm font-medium text-danger hover:bg-danger-subtle"
                      onClick={logout}
                    >
                      <LogOut aria-hidden="true" size={16} />
                      Log out
                    </button>
                  </div>
                ) : null}
              </div>
            ) : null}
          </nav>
        </div>
      </Container>

      {menuOpen ? (
        <div className="fixed inset-0 z-50 md:hidden">
          <div
            className="absolute inset-0 bg-overlay"
            aria-hidden="true"
            onClick={() => setMenuOpen(false)}
          />
          <div
            id="mobile-navigation"
            ref={drawerRef}
            role="dialog"
            aria-modal="true"
            aria-label="Navigation menu"
            className="absolute inset-y-0 right-0 flex w-[min(20rem,85vw)] flex-col overflow-y-auto border-l border-border bg-surface p-5 shadow-2xl"
          >
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-2 text-lg font-bold">
                <span className="inline-flex size-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                  <Ticket aria-hidden="true" size={20} />
                </span>
                Passora
              </span>
              <button
                type="button"
                className="inline-flex size-11 items-center justify-center rounded-lg text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring"
                aria-label="Close navigation"
                onClick={() => setMenuOpen(false)}
              >
                <X aria-hidden="true" />
              </button>
            </div>

            <nav
              aria-label="Mobile navigation"
              className="mt-8 flex flex-col gap-1"
            >
              {navigation.map((item) => (
                <NavLink
                  key={item.to}
                  to={item.to}
                  onClick={() => setMenuOpen(false)}
                  className={({ isActive }) =>
                    `flex min-h-12 items-center rounded-xl px-4 text-base font-medium transition-colors ${
                      isActive
                        ? "bg-primary-subtle text-primary"
                        : "text-secondary-foreground hover:bg-muted"
                    }`
                  }
                >
                  {item.label}
                </NavLink>
              ))}
            </nav>

            {session ? (
              <div className="mt-auto border-t border-border pt-5">
                <p className="text-sm font-semibold">{session.user.name}</p>
                <p className="mt-0.5 text-xs text-muted-foreground">
                  {session.user.email}
                </p>
                <button
                  type="button"
                  className="mt-3 flex min-h-11 w-full items-center gap-2 rounded-xl px-3 text-left text-sm font-medium text-danger hover:bg-danger-subtle"
                  onClick={logout}
                >
                  <LogOut aria-hidden="true" size={16} />
                  Log out
                </button>
              </div>
            ) : null}
          </div>
        </div>
      ) : null}
    </header>
  );
}
