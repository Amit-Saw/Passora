import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it } from "vitest";

import { ThemeProvider } from "../features/theme/ThemeProvider";
import { useTheme } from "../features/theme/useTheme";
import { THEME_STORAGE_KEY } from "../features/theme/theme";
import { LandingPage } from "./LandingPage";

function ThemeHarness() {
  const { setPreference } = useTheme();
  return (
    <>
      <button type="button" onClick={() => setPreference("dark")}>
        Use dark
      </button>
      <button type="button" onClick={() => setPreference("light")}>
        Use light
      </button>
      <LandingPage />
    </>
  );
}

function renderHero() {
  return render(
    <MemoryRouter>
      <ThemeProvider>
        <ThemeHarness />
      </ThemeProvider>
    </MemoryRouter>,
  );
}

describe("landing hero theme", () => {
  beforeEach(() => {
    window.localStorage.setItem(THEME_STORAGE_KEY, "light");
  });

  it("switches the hero treatment immediately with the selected theme", async () => {
    const { container } = renderHero();
    const hero = () => container.querySelector("section");

    expect(hero()?.className).toContain("bg-[#FAF9FF]");
    expect(hero()?.className).not.toContain("bg-[#090A10]");

    await userEvent.click(screen.getByRole("button", { name: "Use dark" }));
    expect(hero()?.className).toContain("bg-[#090A10]");

    await userEvent.click(screen.getByRole("button", { name: "Use light" }));
    expect(hero()?.className).toContain("bg-[#FAF9FF]");
  });
});
