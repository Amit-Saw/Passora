import { Link } from "react-router-dom";

import { Container } from "../components/ui/Container";

export function NotFoundPage() {
  return (
    <Container>
      <div className="py-20 text-center sm:py-28">
        <p className="text-sm font-semibold text-primary">404</p>
        <h1 className="mt-3 text-3xl font-semibold">Page not found</h1>
        <p className="mt-4 text-muted-foreground">
          The page you requested does not exist.
        </p>
        <Link
          to="/"
          className="mt-8 inline-flex min-h-11 items-center justify-center rounded-lg bg-primary px-5 text-sm font-semibold text-white hover:bg-primary-hover"
        >
          Return home
        </Link>
      </div>
    </Container>
  );
}
