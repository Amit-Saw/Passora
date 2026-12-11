import { Menu, Ticket } from "lucide-react";
import { useState } from "react";
import { Link, NavLink, useNavigate } from "react-router-dom";

import { useAuth } from "../../features/auth/useAuth";
import { ThemeToggle } from "../../features/theme/ThemeToggle";
import { Container } from "../ui/Container";

export function Header() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [accountOpen, setAccountOpen] = useState(false);
  const { session, clearSession } = useAuth();
  const navigate = useNavigate();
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

          <div className="flex items-center gap-2 md:order-3">
            <ThemeToggle />
            <button
              type="button"
              className="inline-flex size-11 items-center justify-center rounded-lg text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring md:hidden"
              aria-label={menuOpen ? "Close navigation" : "Open navigation"}
              aria-expanded={menuOpen}
              onClick={() => setMenuOpen((open) => !open)}
            >
              <Menu aria-hidden="true" />
            </button>
          </div>

          <nav
            aria-label="Primary navigation"
            className={`${menuOpen ? "flex" : "hidden"} absolute inset-x-0 top-18 z-20 flex-col border-b border-border bg-surface p-4 shadow-lg md:static md:order-2 md:flex md:flex-row md:items-center md:border-0 md:p-0 md:shadow-none`}
          >
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `rounded-lg px-4 py-3 text-sm font-medium transition-colors hover:bg-muted ${
                    isActive ? "text-primary" : "text-muted-foreground"
                  }`
                }
                onClick={() => setMenuOpen(false)}
              >
                {item.label}
              </NavLink>
            ))}
            {session ? (
              <div className="relative mt-2 border-t border-border pt-2 md:mt-0 md:border-0 md:pt-0">
                <button
                  type="button"
                  className="min-h-11 w-full rounded-lg px-4 text-left text-sm font-medium text-foreground hover:bg-muted md:w-auto"
                  aria-expanded={accountOpen}
                  onClick={() => setAccountOpen((open) => !open)}
                >
                  {session.user.name}
                </button>
                {accountOpen ? (
                  <div className="mt-1 rounded-lg border border-border bg-surface p-2 md:absolute md:right-0 md:top-12 md:w-56 md:shadow-lg">
                    <p className="px-3 py-2 text-xs text-muted-foreground">
                      {session.user.email}
                    </p>
                    <button
                      type="button"
                      className="min-h-11 w-full rounded-lg px-3 text-left text-sm font-medium text-danger hover:bg-danger-subtle"
                      onClick={logout}
                    >
                      Log out
                    </button>
                  </div>
                ) : null}
              </div>
            ) : null}
          </nav>
        </div>
      </Container>
    </header>
  );
}
