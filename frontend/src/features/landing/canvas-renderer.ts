import type { Particle } from "./canvas-particles";

export type PointerOffset = { x: number; y: number };

const beams = [
  {
    source: 0.17,
    phase: 0.2,
    period: 17000,
    reach: 0.075,
    color: "196, 181, 253",
  },
  {
    source: 0.39,
    phase: 2.1,
    period: 21000,
    reach: 0.085,
    color: "125, 211, 252",
  },
  {
    source: 0.63,
    phase: 4.3,
    period: 19000,
    reach: 0.07,
    color: "216, 180, 254",
  },
  {
    source: 0.84,
    phase: 1.5,
    period: 23000,
    reach: 0.08,
    color: "165, 180, 252",
  },
] as const;

export function renderAtmosphere(
  context: CanvasRenderingContext2D,
  width: number,
  height: number,
  particles: Particle[],
  time: number,
  pointer: PointerOffset,
  theme: "light" | "dark" = "dark",
): void {
  context.clearRect(0, 0, width, height);

  const dark = theme === "dark";
  const base = context.createLinearGradient(0, 0, width, height);
  base.addColorStop(0, dark ? "#090A10" : "#FAF9FF");
  base.addColorStop(0.55, dark ? "#12102A" : "#EEE9FF");
  base.addColorStop(1, dark ? "#090A10" : "#FAF9FF");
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
    dark
      ? `rgba(109, 40, 217, ${(0.18 + breathe * 0.05).toFixed(3)})`
      : `rgba(139, 92, 246, ${(0.12 + breathe * 0.05).toFixed(3)})`,
  );
  glow(
    width * 0.8 - pointer.x * 14,
    height * 0.2 + pointer.y * 10,
    width * 0.42,
    dark ? "rgba(59, 130, 246, 0.12)" : "rgba(99, 102, 241, 0.10)",
  );
  glow(
    width * 0.6,
    height * 0.95,
    width * 0.55,
    dark ? "rgba(167, 139, 250, 0.1)" : "rgba(167, 139, 250, 0.16)",
  );

  const lighting = beams.map((beam) => {
    const sourceX = width * beam.source;
    const centerX =
      sourceX +
      Math.sin((time / beam.period) * Math.PI * 2 + beam.phase) *
        width *
        beam.reach;
    const spread = width * 0.24;
    const edge = width * 0.02;
    const falloff = context.createLinearGradient(
      centerX - spread,
      0,
      centerX + spread,
      0,
    );
    falloff.addColorStop(0, `rgba(${beam.color}, 0)`);
    falloff.addColorStop(0.5, `rgba(${beam.color}, 0.105)`);
    falloff.addColorStop(1, `rgba(${beam.color}, 0)`);
    context.fillStyle = falloff;
    context.beginPath();
    context.moveTo(sourceX - edge, 0);
    context.lineTo(sourceX + edge, 0);
    context.lineTo(centerX + spread, height);
    context.lineTo(centerX - spread, height);
    context.closePath();
    context.fill();

    const pool = context.createRadialGradient(
      centerX,
      height * 0.92,
      0,
      centerX,
      height * 0.92,
      spread,
    );
    pool.addColorStop(0, `rgba(${beam.color}, 0.075)`);
    pool.addColorStop(1, `rgba(${beam.color}, 0)`);
    context.fillStyle = pool;
    context.fillRect(
      centerX - spread,
      height * 0.55,
      spread * 2,
      height * 0.45,
    );
    return { sourceX, centerX, spread };
  });

  for (const particle of particles) {
    const twinkle = 0.6 + Math.sin(time / 900 + particle.phase) * 0.4;
    let illumination = 0;
    for (const { sourceX, centerX, spread } of lighting) {
      const beamX = sourceX + (centerX - sourceX) * (particle.y / height);
      illumination = Math.max(
        illumination,
        (1 - Math.abs(particle.x - beamX) / spread) * 0.12,
      );
    }
    context.beginPath();
    context.arc(
      particle.x + pointer.x * 6,
      particle.y + pointer.y * 4,
      particle.radius,
      0,
      Math.PI * 2,
    );
    context.fillStyle = `rgba(226, 232, 240, ${Math.min(0.75, particle.alpha * twinkle + illumination).toFixed(3)})`;
    context.fill();
  }
}
