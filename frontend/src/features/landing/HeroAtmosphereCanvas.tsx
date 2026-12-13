import { useEffect, useRef } from "react";

import { createParticles, stepParticles } from "./canvas-particles";
import { renderAtmosphere } from "./canvas-renderer";
import { useReducedMotion } from "./useReducedMotion";

type HeroAtmosphereCanvasProps = {
  className?: string;
  theme?: "light" | "dark";
};

export function HeroAtmosphereCanvas({
  className = "",
  theme = "dark",
}: HeroAtmosphereCanvasProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const reducedMotion = useReducedMotion();

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas || reducedMotion) {
      return;
    }

    let context: CanvasRenderingContext2D | null = null;
    try {
      context = canvas.getContext("2d");
    } catch {
      context = null;
    }
    if (!context) {
      return;
    }
    const ctx = context;
    const canvasElement = canvas;

    let width = 1;
    let height = 1;
    let frame = 0;
    let running = false;
    let last = 0;
    let particles = createParticles(1, 1, 1);
    const pointer = { x: 0, y: 0 };
    const narrow = window.innerWidth < 768;

    function resize() {
      const rect = canvasElement.getBoundingClientRect();
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      const ratio = Math.min(window.devicePixelRatio || 1, 2);
      canvasElement.width = Math.round(width * ratio);
      canvasElement.height = Math.round(height * ratio);
      ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      particles = createParticles(width < 768 ? 16 : 36, width, height);
    }

    function draw(now: number) {
      if (!running) {
        return;
      }
      const delta = Math.min(now - last, 50) / 16.67;
      last = now;
      stepParticles(particles, width, height, delta);
      renderAtmosphere(ctx, width, height, particles, now, pointer, theme);
      frame = window.requestAnimationFrame(draw);
    }

    function start() {
      if (running || document.hidden) {
        return;
      }
      running = true;
      last = performance.now();
      frame = window.requestAnimationFrame(draw);
    }

    function stop() {
      running = false;
      window.cancelAnimationFrame(frame);
    }

    function handleVisibilityChange() {
      if (document.hidden) {
        stop();
      } else {
        start();
      }
    }

    function handlePointerMove(event: PointerEvent) {
      const rect = canvasElement.getBoundingClientRect();
      pointer.x =
        ((event.clientX - rect.left) / Math.max(1, rect.width) - 0.5) * 2;
      pointer.y =
        ((event.clientY - rect.top) / Math.max(1, rect.height) - 0.5) * 2;
    }

    resize();
    const observer =
      typeof ResizeObserver === "function" ? new ResizeObserver(resize) : null;
    observer?.observe(canvasElement);
    document.addEventListener("visibilitychange", handleVisibilityChange);
    if (!narrow) {
      window.addEventListener("pointermove", handlePointerMove);
    }
    start();

    return () => {
      stop();
      observer?.disconnect();
      document.removeEventListener("visibilitychange", handleVisibilityChange);
      window.removeEventListener("pointermove", handlePointerMove);
    };
  }, [reducedMotion, theme]);

  return (
    <canvas
      ref={canvasRef}
      aria-hidden="true"
      className={`pointer-events-none absolute inset-0 h-full w-full ${className}`}
    />
  );
}
