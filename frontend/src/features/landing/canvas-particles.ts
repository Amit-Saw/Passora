export type Particle = {
  x: number;
  y: number;
  radius: number;
  velocityX: number;
  velocityY: number;
  alpha: number;
  phase: number;
};

function wrap(value: number, size: number): number {
  return ((value % size) + size) % size;
}

export function createParticles(
  count: number,
  width: number,
  height: number,
): Particle[] {
  return Array.from({ length: count }, () => ({
    x: Math.random() * width,
    y: Math.random() * height,
    radius: 0.8 + Math.random() * 1.2,
    velocityX: (Math.random() - 0.5) * 0.18,
    velocityY: -(0.05 + Math.random() * 0.18),
    alpha: 0.15 + Math.random() * 0.45,
    phase: Math.random() * Math.PI * 2,
  }));
}

export function stepParticles(
  particles: Particle[],
  width: number,
  height: number,
  delta: number,
): void {
  for (const particle of particles) {
    particle.x = wrap(particle.x + particle.velocityX * delta, width);
    particle.y = wrap(particle.y + particle.velocityY * delta, height);
    particle.phase += 0.01 * delta;
  }
}
