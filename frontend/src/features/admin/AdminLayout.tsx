import { CalendarPlus, List, LogOut, ExternalLink } from "lucide-react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/useAuth";

export function AdminLayout() {
  const { clearSession } = useAuth();
  const navigate = useNavigate();

  function logout() {
    clearSession();
    navigate("/", { replace: true });
  }

  return (
    <div className="grid min-h-[calc(100vh-4rem)] lg:grid-cols-[16rem_1fr]">
      <aside className="border-b border-border bg-surface p-4 lg:border-b-0 lg:border-r lg:p-6">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
          Administration
        </p>
        <nav
          aria-label="Administration"
          className="mt-4 flex flex-wrap gap-2 lg:flex-col lg:flex-nowrap"
        >
          <NavLink
            to="/admin/events"
            className={({ isActive }) =>
              `flex min-h-11 items-center gap-3 rounded-lg px-4 text-sm font-medium ${
                isActive ? "bg-primary-subtle text-primary" : "hover:bg-muted"
              }`
            }
          >
            <List aria-hidden="true" size={18} />
            Manage events
          </NavLink>
          <NavLink
            to="/admin/events/new"
            className={({ isActive }) =>
              `flex min-h-11 items-center gap-3 rounded-lg px-4 text-sm font-medium ${
                isActive ? "bg-primary-subtle text-primary" : "hover:bg-muted"
              }`
            }
          >
            <CalendarPlus aria-hidden="true" size={18} />
            Create event
          </NavLink>
          <NavLink
            to="/events"
            className="flex min-h-11 items-center gap-3 rounded-lg px-4 text-sm font-medium hover:bg-muted"
          >
            <ExternalLink aria-hidden="true" size={18} />
            View customer site
          </NavLink>
          <button
            type="button"
            className="flex min-h-11 items-center gap-3 rounded-lg px-4 text-sm font-medium text-danger hover:bg-danger-subtle"
            onClick={logout}
          >
            <LogOut aria-hidden="true" size={18} />
            Log out
          </button>
        </nav>
      </aside>
      <main className="min-w-0">
        <Outlet />
      </main>
    </div>
  );
}
