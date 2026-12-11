import type { Particle } from "./canvas-particles";

export type PointerOffset = { x: number; y: number };

export function renderAtmosphere(
  context: CanvasRenderingContext2D,
  width: number,
  height: number,
  particles: Particle[],
  time: number,
  pointer: PointerOffset,
): void {
  context.clearRect(0, 0, width, height);

  const base = context.createLinearGradient(0, 0, width, height);
  base.addColorStop(0, "#090A10");
  base.addColorStop(0.55, "#12102A");
  base.addColorStop(1, "#090A10");
  context.fillStyle = base;
  context.fillRect(0, 0, width, height);

  function glow(x: number, y: number, radius: number, color: string) {
    const gradient = context.createRadialGradient(x, y, 0, x, y, radius);
    gradient.addColorStop(0, color);
    gradient.addColorStop(1, "rgba(0, 0, 0, 0)");
    context.fillStyle = gradient;
    context.fillRect(0, 0, width, height);
  }

  const breathe = 0.5 + Math.sin(time / 4000) * 0.5;
  glow(
    width * 0.22 + pointer.x * 18,
    height * 0.3 + pointer.y * 12,
    width * 0.5,
    `rgba(109, 40, 217, ${(0.18 + breathe * 0.05).toFixed(3)})`,
  );
  glow(
    width * 0.8 - pointer.x * 14,
    height * 0.2 + pointer.y * 10,
    width * 0.42,
    "rgba(59, 130, 246, 0.12)",
  );
  glow(
    width * 0.6,
    height * 0.95,
    width * 0.55,
    "rgba(167, 139, 250, 0.1)",
  );

  const spotlight = context.createLinearGradient(
    width * 0.55,
    0,
    width * 0.75,
    height,
  );
  spotlight.addColorStop(0, "rgba(196, 181, 253, 0.1)");
  spotlight.addColorStop(1, "rgba(196, 181, 253, 0)");
  context.fillStyle = spotlight;
  context.beginPath();
  context.moveTo(width * 0.52, 0);
  context.lineTo(width * 0.64, 0);
  context.lineTo(width * 0.88, height);
  context.lineTo(width * 0.4, height);
  context.closePath();
  context.fill();

  for (const particle of particles) {
    const twinkle = 0.6 + Math.sin(time / 900 + particle.phase) * 0.4;
    context.beginPath();
    context.arc(
      particle.x + pointer.x * 6,
      particle.y + pointer.y * 4,
      particle.radius,
      0,
      Math.PI * 2,
    );
    context.fillStyle = `rgba(226, 232, 240, ${(particle.alpha * twinkle).toFixed(3)})`;
    context.fill();
  }
}
