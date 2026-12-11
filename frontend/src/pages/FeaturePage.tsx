import { Container } from "../components/ui/Container";

type FeaturePageProps = {
  title: string;
  description: string;
};

export function FeaturePage({ title, description }: FeaturePageProps) {
  return (
    <Container>
      <div className="py-16">
        <h1 className="text-3xl font-semibold">{title}</h1>
        <p className="mt-3 text-muted-foreground">{description}</p>
      </div>
    </Container>
  );
}
