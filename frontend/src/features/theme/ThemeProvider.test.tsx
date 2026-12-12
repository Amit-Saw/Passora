import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { ThemeProvider } from "./ThemeProvider";
import { ThemeToggle } from "./ThemeToggle";
import { useTheme } from "./useTheme";

type MediaListener = (event: MediaQueryListEvent) => void;

function installMatchMedia(initialDark: boolean) {
  let listeners: MediaListener[] = [];
  let systemDark = initialDark;
  vi.stubGlobal(
    "matchMedia",
    vi.fn().mockImplementation((query: string) => ({
      matches: query.includes("dark") && systemDark,
      media: query,
      onchange: null,
      addEventListener: (_type: string, listener: MediaListener) =>
        listeners.push(listener),
      removeEventListener: (_type: string, listener: MediaListener) => {
        listeners = listeners.filter((entry) => entry !== listener);
      },
      addListener: vi.fn(),
      removeListener: vi.fn(),
      dispatchEvent: vi.fn(),
    })),
  );
  return {
    setSystemDark(next: boolean) {
      systemDark = next;
      for (const listener of listeners) {
        listener({ matches: next } as MediaQueryListEvent);
      }
    },
  };
}

function ThemeProbe() {
  const { preference, resolvedTheme, setPreference } = useTheme();
  return (
    <div>
      <p>preference: {preference}</p>
      <p>resolved: {resolvedTheme}</p>
      <button type="button" onClick={() => setPreference("dark")}>
        Use dark
      </button>
    </div>
  );
}

function renderProbe() {
  return render(
    <ThemeProvider>
      <ThemeProbe />
    </ThemeProvider>,
  );
}

describe("theme preference", () => {
  beforeEach(() => {
    localStorage.clear();
    delete document.documentElement.dataset.theme;
  });

  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("uses the system appearance when no preference is stored", () => {
    installMatchMedia(true);
    renderProbe();
    expect(screen.getByText("preference: system")).toBeInTheDocument();
    expect(screen.getByText("resolved: dark")).toBeInTheDocument();
    expect(document.documentElement.dataset.theme).toBe("dark");
  });

  it("ignores an invalid stored preference", () => {
    localStorage.setItem("passora-theme", "sepia");
    installMatchMedia(false);
    renderProbe();
    expect(screen.getByText("preference: system")).toBeInTheDocument();
    expect(document.documentElement.dataset.theme).toBe("light");
  });

  it("persists an explicit preference and restores it after remount", async () => {
    installMatchMedia(false);
    const first = renderProbe();
    await userEvent
      .setup()
      .click(screen.getByRole("button", { name: "Use dark" }));
    expect(localStorage.getItem("passora-theme")).toBe("dark");
    expect(document.documentElement.dataset.theme).toBe("dark");
    first.unmount();

    installMatchMedia(false);
    renderProbe();
    expect(screen.getByText("preference: dark")).toBeInTheDocument();
    expect(screen.getByText("resolved: dark")).toBeInTheDocument();
  });

  it("follows operating-system changes while in system mode", async () => {
    const media = installMatchMedia(false);
    renderProbe();
    expect(document.documentElement.dataset.theme).toBe("light");

    media.setSystemDark(true);
    expect(await screen.findByText("resolved: dark")).toBeInTheDocument();
    await waitFor(() =>
      expect(document.documentElement.dataset.theme).toBe("dark"),
    );
  });

  it("offers light, dark and system choices with the current one checked", async () => {
    installMatchMedia(false);
    const user = userEvent.setup();
    render(
      <ThemeProvider>
        <ThemeToggle />
      </ThemeProvider>,
    );

    await user.click(screen.getByRole("button", { name: /theme settings/i }));
    const dark = screen.getByRole("menuitemradio", { name: /dark/i });
    expect(
      screen.getByRole("menuitemradio", { name: /system/i }),
    ).toHaveAttribute("aria-checked", "true");
    await user.click(dark);
    expect(document.documentElement.dataset.theme).toBe("dark");
    await user.click(screen.getByRole("button", { name: /theme settings/i }));
    expect(
      screen.getByRole("menuitemradio", { name: /dark/i }),
    ).toHaveAttribute("aria-checked", "true");
  });
});
