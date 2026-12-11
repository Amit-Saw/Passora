import { Container } from "../ui/Container";

export function Footer() {
  return (
    <footer className="border-t border-border bg-surface">
      <Container>
        <div className="flex flex-col gap-2 py-8 text-sm text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>Passora</p>
          <p>Discover experiences. Make them yours.</p>
        </div>
      </Container>
    </footer>
  );
}
