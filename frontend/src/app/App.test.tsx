import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { App } from "./App";

describe("App", () => {
  it("renders the approved product introduction and primary discovery action", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { name: /your next great experience/i }),
    ).toBeInTheDocument();
    expect(
      screen.getAllByRole("link", { name: /explore events/i })[1],
    ).toHaveAttribute("href", "/events");
  });

  it("renders an accessible not-found state for unknown routes", () => {
    window.history.pushState({}, "", "/unknown");
    render(<App />);

    expect(
      screen.getByRole("heading", { name: /page not found/i }),
    ).toBeInTheDocument();
  });
});
