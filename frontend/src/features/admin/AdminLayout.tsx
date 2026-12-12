import { CalendarPlus, ExternalLink, List, LogOut } from "lucide-react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/useAuth";

const linkClass = ({ isActive }: { isActive: boolean }) =>
  `flex min-h-11 items-center gap-3 whitespace-nowrap rounded-xl px-4 text-sm font-medium transition-colors ${
    isActive
      ? "bg-primary-subtle text-primary"
      : "text-secondary-foreground hover:bg-muted"
  }`;

export function AdminLayout() {
  const { clearSession } = useAuth();
  const navigate = useNavigate();

  function logout() {
    clearSession();
    navigate("/", { replace: true });
  }

  return (
    <div className="mx-auto flex w-full max-w-[90rem] flex-1 flex-col lg:flex-row">
      <aside className="border-b border-border bg-surface lg:w-64 lg:shrink-0 lg:border-b-0 lg:border-r">
        <div className="p-4 sm:p-6 lg:sticky lg:top-18">
          <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Management
          </p>
          <nav
            aria-label="Administration"
            className="mt-4 flex flex-wrap gap-2 lg:flex-col lg:flex-nowrap"
          >
            <NavLink to="/admin/events" className={linkClass}>
              <List aria-hidden="true" size={18} />
              Manage events
            </NavLink>
            <NavLink to="/admin/events/new" className={linkClass}>
              <CalendarPlus aria-hidden="true" size={18} />
              Create event
            </NavLink>
            <Link
              to="/events"
              className="flex min-h-11 items-center gap-3 whitespace-nowrap rounded-xl px-4 text-sm font-medium text-secondary-foreground transition-colors hover:bg-muted"
            >
              <ExternalLink aria-hidden="true" size={18} />
              View customer site
            </Link>
            <button
              type="button"
              className="flex min-h-11 items-center gap-3 whitespace-nowrap rounded-xl px-4 text-sm font-medium text-danger transition-colors hover:bg-danger-subtle"
              onClick={logout}
            >
              <LogOut aria-hidden="true" size={18} />
              Log out
            </button>
          </nav>
        </div>
      </aside>
      <main className="min-w-0 flex-1">
        <Outlet />
      </main>
    </div>
  );
}
