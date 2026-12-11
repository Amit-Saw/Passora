import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";

import {
  AuthContext,
  type AuthSession,
} from "../../features/auth/auth-context";
import { ThemeProvider } from "../../features/theme/ThemeProvider";
import { Header } from "./Header";

const adminSession: AuthSession = {
  user: {
    id: "550e8400-e29b-41d4-a716-446655440001",
    name: "Ada Admin",
    email: "ada@example.com",
    role: "ADMIN",
  },
};

function renderHeader(session: AuthSession = adminSession) {
  const clearSession = vi.fn();
  render(
    <ThemeProvider>
      <MemoryRouter>
        <AuthContext.Provider
          value={{
            session,
            isAuthenticated: true,
            establishSession: vi.fn(),
            clearSession,
          }}
        >
          <Header />
        </AuthContext.Provider>
      </MemoryRouter>
    </ThemeProvider>,
  );
  return { clearSession };
}

describe("header navigation", () => {
  it("opens an accessible drawer, traps focus, and restores the trigger on Escape", async () => {
    const user = userEvent.setup();
    renderHeader();

    const trigger = screen.getByRole("button", { name: "Open navigation" });
    expect(trigger).toHaveAttribute("aria-expanded", "false");
    await user.click(trigger);
    expect(trigger).toHaveAttribute("aria-expanded", "true");

    const drawer = screen.getByRole("dialog", { name: /navigation menu/i });
    expect(
      within(drawer).getByRole("link", { name: /explore events/i }),
    ).toBeInTheDocument();
    expect(
      within(drawer).getByRole("button", { name: /log out/i }),
    ).toBeInTheDocument();
    expect(
      within(drawer).getByRole("button", { name: /close navigation/i }),
    ).toHaveFocus();

    await user.tab({ shift: true });
    expect(
      within(drawer).getByRole("button", { name: /log out/i }),
    ).toHaveFocus();

    await user.keyboard("{Escape}");
    expect(
      screen.queryByRole("dialog", { name: /navigation menu/i }),
    ).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });

  it("keeps permission-aware links in the drawer", async () => {
    const user = userEvent.setup();
    renderHeader({
      user: { ...adminSession.user, name: "Uma User", role: "USER" },
    });

    await user.click(screen.getByRole("button", { name: "Open navigation" }));
    const drawer = screen.getByRole("dialog", { name: /navigation menu/i });

    expect(
      within(drawer).queryByRole("link", { name: /^admin$/i }),
    ).not.toBeInTheDocument();
    expect(
      within(drawer).getByRole("link", { name: /my bookings/i }),
    ).toBeInTheDocument();
  });

  it("closes the drawer after following a link", async () => {
    const user = userEvent.setup();
    renderHeader();

    await user.click(screen.getByRole("button", { name: "Open navigation" }));
    const drawer = screen.getByRole("dialog", { name: /navigation menu/i });
    await user.click(
      within(drawer).getByRole("link", { name: /explore events/i }),
    );

    expect(
      screen.queryByRole("dialog", { name: /navigation menu/i }),
    ).not.toBeInTheDocument();
  });
});
