import type { PropsWithChildren, ReactNode } from "react";
import { Ticket } from "lucide-react";

import { Container } from "../../components/ui/Container";

type AuthLayoutProps = PropsWithChildren<{
  title: string;
  description: string;
  footer?: ReactNode;
}>;

export function AuthLayout({
  title,
  description,
  footer,
  children,
}: AuthLayoutProps) {
  return (
    <Container>
      <div className="grid gap-10 py-10 lg:grid-cols-2 lg:items-stretch lg:py-16">
        <aside className="relative hidden overflow-hidden rounded-3xl bg-[#090A10] p-10 text-[#F4F4F5] lg:flex lg:flex-col lg:justify-between">
          <div
            aria-hidden="true"
            className="absolute -left-20 top-10 size-72 rounded-full bg-[#6D28D9]/40 blur-3xl"
          />
          <div
            aria-hidden="true"
            className="absolute -bottom-10 -right-10 size-80 rounded-full bg-[#2563EB]/20 blur-3xl"
          />
          <div className="relative">
            <span className="inline-flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.28em] text-[#C4B5FD]">
              <Ticket aria-hidden="true" size={16} />
              Passora
            </span>
            <h2 className="mt-10 max-w-sm text-3xl font-semibold leading-tight">
              Discover moments worth remembering.
            </h2>
            <p className="mt-4 max-w-sm text-sm leading-6 text-[#B3B6C4]">
              Concerts, conferences, sports and theatre, with clear booking and
              simple reservation management.
            </p>
          </div>
          <p className="relative text-xs text-white/50">
            Discover experiences. Make them yours.
          </p>
        </aside>
        <div className="mx-auto flex w-full max-w-md flex-col justify-center lg:max-w-none lg:px-8">
          <div className="rounded-3xl border border-border bg-surface p-6 shadow-sm sm:p-8">
            <h1 className="text-3xl font-semibold tracking-tight">{title}</h1>
            <p className="mt-3 text-muted-foreground">{description}</p>
            {children}
          </div>
          {footer}
        </div>
      </div>
    </Container>
  );
}
