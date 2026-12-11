import { ArrowRight, CalendarDays, Search, TicketCheck } from "lucide-react";
import { Link } from "react-router-dom";

import { Container } from "../components/ui/Container";

const categories = [
  { name: "Concerts", to: "/events?category=Concert" },
  { name: "Conferences", to: "/events?category=Conference" },
  { name: "Sports", to: "/events?category=Sports" },
  { name: "Theatre", to: "/events?category=Theatre" },
];

const steps = [
  {
    title: "Find your experience",
    description: "Explore upcoming events and narrow the list to what matters.",
    icon: Search,
  },
  {
    title: "Choose your tickets",
    description:
      "Review event details, availability, and the final ticket total.",
    icon: TicketCheck,
  },
  {
    title: "Keep it all organized",
    description: "Manage confirmed and cancelled reservations from one place.",
    icon: CalendarDays,
  },
];

export function LandingPage() {
  return (
    <>
      <section className="border-b border-border bg-surface">
        <Container>
          <div className="grid gap-10 py-16 lg:grid-cols-[minmax(0,1fr)_22rem] lg:items-center lg:py-24">
            <div className="max-w-3xl">
              <p className="mb-4 text-sm font-semibold uppercase tracking-[0.18em] text-primary">
                Event discovery, simplified
              </p>
              <h1 className="text-4xl font-bold tracking-tight sm:text-5xl lg:text-6xl">
                Your next great experience starts here.
              </h1>
              <p className="mt-6 max-w-2xl text-lg leading-8 text-muted-foreground">
                Discover upcoming events and reserve tickets with a clear,
                reliable booking experience.
              </p>
              <div className="mt-8 flex flex-col gap-3 sm:flex-row">
                <Link
                  to="/events"
                  className="inline-flex min-h-11 items-center justify-center gap-2 rounded-lg bg-primary px-5 text-sm font-semibold text-white transition-colors hover:bg-primary-hover focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2"
                >
                  Explore Events
                  <ArrowRight aria-hidden="true" size={18} />
                </Link>
              </div>
            </div>

            <div className="rounded-2xl border border-border bg-primary-subtle p-8">
              <TicketCheck
                aria-hidden="true"
                className="text-primary"
                size={40}
              />
              <p className="mt-6 text-xl font-semibold">
                One place for discovery and reservations.
              </p>
              <p className="mt-3 text-sm leading-6 text-muted-foreground">
                Passora keeps event details, ticket availability, and booking
                status easy to understand.
              </p>
            </div>
          </div>
        </Container>
      </section>

      <section className="py-16 lg:py-20">
        <Container>
          <div className="max-w-xl">
            <h2 className="text-2xl font-semibold sm:text-3xl">
              Explore by category
            </h2>
            <p className="mt-3 text-muted-foreground">
              Start with the kind of experience you are looking for.
            </p>
          </div>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {categories.map((category) => (
              <Link
                key={category.name}
                to={category.to}
                className="group rounded-xl border border-border bg-surface p-6 transition-colors hover:border-primary hover:bg-primary-subtle focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary"
              >
                <span className="text-lg font-semibold">{category.name}</span>
                <span className="mt-4 flex items-center gap-2 text-sm font-medium text-primary">
                  Browse
                  <ArrowRight
                    aria-hidden="true"
                    className="transition-transform group-hover:translate-x-1"
                    size={16}
                  />
                </span>
              </Link>
            ))}
          </div>
        </Container>
      </section>

      <section className="border-y border-border bg-surface py-16 lg:py-20">
        <Container>
          <h2 className="text-2xl font-semibold sm:text-3xl">
            How Passora works
          </h2>
          <div className="mt-8 grid gap-6 lg:grid-cols-3">
            {steps.map((step, index) => {
              const Icon = step.icon;
              return (
                <article
                  key={step.title}
                  className="rounded-xl border border-border p-6"
                >
                  <div className="flex items-center justify-between">
                    <Icon aria-hidden="true" className="text-primary" />
                    <span className="text-sm font-semibold text-muted-foreground">
                      0{index + 1}
                    </span>
                  </div>
                  <h3 className="mt-6 text-lg font-semibold">{step.title}</h3>
                  <p className="mt-2 text-sm leading-6 text-muted-foreground">
                    {step.description}
                  </p>
                </article>
              );
            })}
          </div>
        </Container>
      </section>
    </>
  );
}
