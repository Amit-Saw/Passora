import { render } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import { HeroAtmosphereCanvas } from "./HeroAtmosphereCanvas";

function installMatchMedia(reducedMotion: boolean) {
  vi.stubGlobal(
    "matchMedia",
    vi.fn().mockImplementation((query: string) => ({
      matches: reducedMotion && query.includes("reduced-motion"),
      media: query,
      onchange: null,
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      addListener: vi.fn(),
      removeListener: vi.fn(),
      dispatchEvent: vi.fn(),
    })),
  );
}

describe("hero atmosphere canvas", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("is decorative and skips canvas work with reduced motion", () => {
    installMatchMedia(true);
    const getContext = vi.spyOn(
      HTMLCanvasElement.prototype,
      "getContext",
    );
    const requestFrame = vi.spyOn(window, "requestAnimationFrame");

    const { container } = render(<HeroAtmosphereCanvas />);

    expect(container.querySelector("canvas")).toHaveAttribute(
      "aria-hidden",
      "true",
    );
    expect(getContext).not.toHaveBeenCalled();
    expect(requestFrame).not.toHaveBeenCalled();
  });
});
