import {
  ArrowRight,
  CalendarDays,
  Drama,
  Music,
  Presentation,
  Search,
  Sparkles,
  TicketCheck,
  Trophy,
} from "lucide-react";
import { Link } from "react-router-dom";

import { Container } from "../components/ui/Container";
import { HeroAtmosphereCanvas } from "../features/landing/HeroAtmosphereCanvas";
import { useTheme } from "../features/theme/useTheme";

const categories = [
  {
    name: "Concerts",
    description: "Feel every beat.",
    to: "/events?category=CONCERT",
    icon: Music,
    gradient: "from-violet-500/25 via-fuchsia-500/10 to-transparent",
  },
  {
    name: "Conferences",
    description: "Connect with new ideas.",
    to: "/events?category=CONFERENCE",
    icon: Presentation,
    gradient: "from-sky-500/25 via-cyan-500/10 to-transparent",
  },
  {
    name: "Sports",
    description: "Experience the energy.",
    to: "/events?category=SPORTS",
    icon: Trophy,
    gradient: "from-emerald-500/25 via-lime-500/10 to-transparent",
  },
  {
    name: "Theatre",
    description: "Stories come alive.",
    to: "/events?category=THEATRE",
    icon: Drama,
    gradient: "from-amber-500/25 via-orange-500/10 to-transparent",
  },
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
  const { resolvedTheme } = useTheme();
  const isDark = resolvedTheme === "dark";

  return (
    <>
      <section
        className={`relative isolate overflow-hidden border-b border-border ${
          isDark ? "bg-[#090A10] text-[#F4F4F5]" : "bg-[#FAF9FF] text-slate-900"
        }`}
      >
        <HeroAtmosphereCanvas theme={resolvedTheme} />
        <div
          aria-hidden="true"
          className={`absolute inset-0 ${
            isDark
              ? "bg-gradient-to-r from-[#090A10]/75 via-[#090A10]/35 to-transparent"
              : "bg-gradient-to-r from-[#FAF9FF]/80 via-[#FAF9FF]/40 to-transparent"
          }`}
        />
        <div
          aria-hidden="true"
          className={`absolute inset-0 ${
            isDark
              ? "bg-[radial-gradient(ellipse_at_top,rgba(167,139,250,0.16),transparent_60%)]"
              : "bg-[radial-gradient(ellipse_at_top,rgba(139,92,246,0.14),transparent_60%)]"
          }`}
        />
        <Container className="relative">
          <div className="grid gap-14 py-20 lg:grid-cols-[minmax(0,1fr)_24rem] lg:items-center lg:py-28">
            <div className="max-w-3xl">
              <p
                className={`text-xs font-semibold uppercase tracking-[0.28em] ${
                  isDark ? "text-[#C4B5FD]" : "text-violet-700"
                }`}
              >
                Discover what&apos;s next
              </p>
              <h1 className="mt-5 text-4xl font-bold leading-[1.05] tracking-tight sm:text-5xl lg:text-6xl">
                Your next great experience starts here.
              </h1>
              <p
                className={`mt-6 max-w-2xl text-base leading-relaxed sm:text-lg ${
                  isDark ? "text-[#B3B6C4]" : "text-slate-600"
                }`}
              >
                Explore unforgettable concerts, inspiring conferences, thrilling
                sports, and captivating performances - all in one place.
              </p>
              <div className="mt-9 flex flex-col gap-3 sm:flex-row">
                <Link
                  to="/events"
                  className={`inline-flex min-h-12 items-center justify-center gap-2 rounded-xl px-6 text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 ${
                    isDark
                      ? "bg-[#A78BFA] text-[#140A2B] hover:bg-[#C4B5FD] focus-visible:ring-[#C4B5FD] focus-visible:ring-offset-[#090A10]"
                      : "bg-violet-700 text-white hover:bg-violet-800 focus-visible:ring-violet-700 focus-visible:ring-offset-[#FAF9FF]"
                  }`}
                >
                  Explore Events
                  <ArrowRight aria-hidden="true" size={18} />
                </Link>
                <a
                  href="#how-it-works"
                  className={`inline-flex min-h-12 items-center justify-center rounded-xl border px-6 text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 ${
                    isDark
                      ? "border-white/20 text-white hover:bg-white/10 focus-visible:ring-[#C4B5FD]"
                      : "border-slate-300 text-slate-900 hover:bg-slate-100 focus-visible:ring-violet-700"
                  }`}
                >
                  How It Works
                </a>
              </div>
            </div>

            <div
              aria-hidden="true"
              className="relative mx-auto hidden w-full max-w-sm lg:block"
            >
              <div
                className={`absolute -inset-6 rounded-[2rem] blur-2xl ${
                  isDark ? "bg-[#A78BFA]/10" : "bg-violet-400/20"
                }`}
              />
              <div
                className={`relative overflow-hidden rounded-3xl border p-7 shadow-2xl backdrop-blur ${
                  isDark
                    ? "border-white/10 bg-white/5"
                    : "border-violet-200 bg-white/75 shadow-violet-200/40"
                }`}
              >
                <div
                  className={`flex items-center justify-between text-[11px] uppercase tracking-[0.2em] ${
                    isDark ? "text-white/60" : "text-violet-700/80"
                  }`}
                >
                  <span>Passora presents</span>
                  <TicketCheck size={18} />
                </div>
                <p className="mt-12 text-3xl font-semibold leading-tight">
                  A season of
                  <br />
                  unforgettable
                  <br />
                  moments.
                </p>
                <div
                  className={`mt-10 flex flex-wrap gap-2 text-[11px] font-medium uppercase tracking-wider ${
                    isDark ? "text-white/70" : "text-violet-800/80"
                  }`}
                >
                  {["Concerts", "Conferences", "Sports", "Theatre"].map(
                    (label) => (
                      <span
                        key={label}
                        className={`rounded-full border px-3 py-1 ${
                          isDark
                            ? "border-white/15"
                            : "border-violet-200 bg-white/60"
                        }`}
                      >
                        {label}
                      </span>
                    ),
                  )}
                </div>
              </div>
            </div>
          </div>
        </Container>
      </section>

      <section className="py-16 lg:py-24">
        <Container>
          <div className="max-w-xl">
            <h2 className="text-2xl font-semibold sm:text-3xl">
              Find your kind of experience
            </h2>
            <p className="mt-3 text-muted-foreground">
              From live performances to inspiring conversations, discover what
              moves you.
            </p>
          </div>
          <div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {categories.map(
              ({ name, description, to, icon: Icon, gradient }) => (
                <Link
                  key={name}
                  to={to}
                  className={`group relative flex min-h-56 flex-col justify-between overflow-hidden rounded-2xl border border-border bg-gradient-to-br ${gradient} p-6 transition-all duration-200 hover:-translate-y-1 hover:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-focus-ring`}
                >
                  <Icon aria-hidden="true" className="text-primary" size={28} />
                  <div>
                    <p className="text-lg font-semibold">{name}</p>
                    <p className="mt-1 text-sm text-muted-foreground">
                      {description}
                    </p>
                    <span className="mt-4 inline-flex items-center gap-2 text-sm font-medium text-primary">
                      Browse
                      <ArrowRight
                        aria-hidden="true"
                        className="transition-transform group-hover:translate-x-1"
                        size={16}
                      />
                    </span>
                  </div>
                </Link>
              ),
            )}
          </div>
        </Container>
      </section>

      <section
        id="how-it-works"
        className="scroll-mt-24 border-y border-border bg-surface py-16 lg:py-24"
      >
        <Container>
          <div className="flex items-center gap-3">
            <Sparkles aria-hidden="true" className="text-primary" size={20} />
            <h2 className="text-2xl font-semibold sm:text-3xl">
              How Passora works
            </h2>
          </div>
          <div className="mt-10 grid gap-6 lg:grid-cols-3">
            {steps.map((step, index) => {
              const Icon = step.icon;
              return (
                <article
                  key={step.title}
                  className="rounded-2xl border border-border bg-background p-6"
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
