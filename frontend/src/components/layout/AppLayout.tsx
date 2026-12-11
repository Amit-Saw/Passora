import { Outlet } from "react-router-dom";

import { Footer } from "./Footer";
import { Header } from "./Header";

export function AppLayout() {
  return (
    <div className="flex min-h-screen flex-col bg-background text-foreground">
      <Header />
      <p className="border-b border-border bg-primary-subtle px-4 py-2 text-center text-xs text-foreground">
        In the demo catalogue, events, venues, and tickets are fictional; photos
        are illustrative.
      </p>
      <main className="flex-1">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}
