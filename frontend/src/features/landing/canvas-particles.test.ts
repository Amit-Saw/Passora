import { describe, expect, it } from "vitest";

import { createParticles, stepParticles } from "./canvas-particles";

describe("hero canvas particles", () => {
  it("creates bounded particles inside the viewport", () => {
    const particles = createParticles(36, 800, 600);
    expect(particles).toHaveLength(36);
    for (const particle of particles) {
      expect(particle.x).toBeGreaterThanOrEqual(0);
      expect(particle.x).toBeLessThanOrEqual(800);
      expect(particle.y).toBeGreaterThanOrEqual(0);
      expect(particle.y).toBeLessThanOrEqual(600);
      expect(particle.radius).toBeGreaterThan(0);
      expect(particle.alpha).toBeGreaterThan(0);
      expect(particle.alpha).toBeLessThanOrEqual(1);
    }
  });

  it("moves particles by their velocity and wraps them around edges", () => {
    const particle = {
      x: 799,
      y: 1,
      radius: 1,
      velocityX: 4,
      velocityY: -4,
      alpha: 0.5,
      phase: 0,
    };

    stepParticles([particle], 800, 600, 1);

    expect(particle.x).toBeCloseTo(3);
    expect(particle.y).toBeCloseTo(597);
  });

  it("keeps particle objects stable between frames", () => {
    const particles = createParticles(8, 400, 300);
    const original = particles[0];
    stepParticles(particles, 400, 300, 1);
    expect(particles[0]).toBe(original);
  });
});
