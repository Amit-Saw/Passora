import { Github } from "lucide-react";
import { Link } from "react-router-dom";

import { useAuth } from "../../features/auth/useAuth";
import { Container } from "../ui/Container";

export function Footer() {
  const { session } = useAuth();

  return (
    <footer className="mt-auto border-t border-border bg-surface">
      <Container>
        <div className="grid gap-10 py-12 sm:grid-cols-2 lg:grid-cols-4">
          <div className="lg:col-span-2">
            <p className="text-lg font-bold">Passora</p>
            <p className="mt-3 max-w-sm text-sm leading-relaxed text-muted-foreground">
              Discover experiences. Make them yours. Concerts, conferences,
              sports and theatre in one place.
            </p>
          </div>
          <nav aria-label="Footer navigation">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Explore
            </h2>
            <ul className="mt-4 space-y-3 text-sm">
              <li>
                <Link className="hover:text-primary" to="/events">
                  Event discovery
                </Link>
              </li>
              {session ? (
                <li>
                  <Link className="hover:text-primary" to="/my-bookings">
                    Reservation history
                  </Link>
                </li>
              ) : null}
              <li>
                <a
                  className="inline-flex items-center gap-2 hover:text-primary"
                  href="https://github.com/Amit-Saw/Passora"
                  rel="noreferrer"
                  target="_blank"
                >
                  <Github aria-hidden="true" size={15} />
                  GitHub
                </a>
              </li>
            </ul>
          </nav>
          <div>
            <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Demo catalogue
            </h2>
            <p className="mt-4 text-sm leading-relaxed text-muted-foreground">
              Events, venues, and tickets are fictional; photographs are
              illustrative. Image attribution is shown on each event page.
            </p>
          </div>
        </div>
        <div className="flex flex-col gap-2 border-t border-border py-6 text-xs text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>© 2026 Passora. All rights reserved.</p>
          <p>Built with React, FastAPI, and PostgreSQL.</p>
        </div>
      </Container>
    </footer>
  );
}
