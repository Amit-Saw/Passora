import { describe, expect, it, vi } from "vitest";

import type { Particle } from "./canvas-particles";
import { renderAtmosphere } from "./canvas-renderer";

function mockContext() {
  const gradients: { stops: Array<[number, string]> }[] = [];
  const createGradient = vi.fn(() => {
    const gradient = {
      stops: [] as Array<[number, string]>,
      addColorStop: vi.fn(),
    };
    gradient.addColorStop.mockImplementation(
      (offset: number, color: string) => {
        gradient.stops.push([offset, color]);
      },
    );
    gradients.push(gradient);
    return gradient;
  });
  const context = {
    clearRect: vi.fn(),
    createLinearGradient: createGradient,
    createRadialGradient: createGradient,
    fillRect: vi.fn(),
    beginPath: vi.fn(),
    moveTo: vi.fn(),
    lineTo: vi.fn(),
    closePath: vi.fn(),
    fill: vi.fn(),
    arc: vi.fn(),
    fillStyle: "",
  } as unknown as CanvasRenderingContext2D;
  return { context, gradients, createGradient };
}

describe("cinematic stage lighting", () => {
  it("draws four softly fading beams with different slow trajectories", () => {
    const { context, gradients, createGradient } = mockContext();
    renderAtmosphere(context, 1200, 700, [], 0, { x: 0, y: 0 });
    const firstFrame = vi
      .mocked(context.lineTo)
      .mock.calls.map(([x, y]) => [x, y]);

    vi.mocked(context.lineTo).mockClear();
    renderAtmosphere(context, 1200, 700, [], 1000, { x: 0, y: 0 });
    const nextFrame = vi
      .mocked(context.lineTo)
      .mock.calls.map(([x, y]) => [x, y]);

    expect(firstFrame.length).toBeGreaterThanOrEqual(12);
    expect(nextFrame).not.toEqual(firstFrame);
    expect(createGradient.mock.calls.length).toBeLessThan(40);
    expect(
      gradients.some((gradient) =>
        gradient.stops.some(([, color]) => color.includes("rgba(")),
      ),
    ).toBe(true);
  });

  it("illuminates particles subtly without exceeding an opaque alpha", () => {
    const { context } = mockContext();
    const particle: Particle = {
      x: 600,
      y: 450,
      radius: 1,
      velocityX: 0,
      velocityY: 0,
      alpha: 0.4,
      phase: 0,
    };
    renderAtmosphere(context, 1200, 700, [particle], 0, { x: 0, y: 0 });
    const color = String(context.fillStyle);
    const alpha = Number(color.match(/,\s*([\d.]+)\)$/)?.[1]);
    expect(alpha).toBeGreaterThan(0);
    expect(alpha).toBeLessThan(0.8);
  });
});
