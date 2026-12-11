import { Menu, Ticket } from "lucide-react";
import { useState } from "react";
import { Link, NavLink } from "react-router-dom";

import { Container } from "../ui/Container";

const navigation = [
  { label: "Explore Events", to: "/events" },
  { label: "Log In", to: "/login" },
  { label: "Sign Up", to: "/register" },
];

export function Header() {
  const [menuOpen, setMenuOpen] = useState(false);

  return (
    <header className="border-b border-border bg-surface">
      <Container>
        <div className="flex min-h-16 items-center justify-between gap-6">
          <Link
            to="/"
            className="inline-flex items-center gap-2 text-lg font-bold text-foreground"
          >
            <span className="inline-flex size-9 items-center justify-center rounded-lg bg-primary text-white">
              <Ticket aria-hidden="true" size={20} />
            </span>
            Passora
          </Link>

          <button
            type="button"
            className="inline-flex size-11 items-center justify-center rounded-lg text-foreground hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary md:hidden"
            aria-label={menuOpen ? "Close navigation" : "Open navigation"}
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen((open) => !open)}
          >
            <Menu aria-hidden="true" />
          </button>

          <nav
            aria-label="Primary navigation"
            className={`${menuOpen ? "flex" : "hidden"} absolute inset-x-0 top-16 z-20 flex-col border-b border-border bg-surface p-4 shadow-lg md:static md:flex md:flex-row md:items-center md:border-0 md:p-0 md:shadow-none`}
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
          </nav>
        </div>
      </Container>
    </header>
  );
}
