import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";

import { DemoNotice } from "./DemoNotice";

describe("demo notice", () => {
  afterEach(() => {
    window.localStorage.clear();
  });

  it("announces fictional demo content once and remembers dismissal", async () => {
    const user = userEvent.setup();
    const { unmount } = render(<DemoNotice />);

    const notice = screen.getByRole("region", { name: "Demo information" });
    expect(notice).toHaveTextContent(
      /events, venues, and tickets are fictional/i,
    );
    expect(notice).toHaveTextContent(/imagery is illustrative/i);

    await user.click(
      screen.getByRole("button", { name: "Dismiss demo information" }),
    );
    expect(
      screen.queryByRole("region", { name: "Demo information" }),
    ).not.toBeInTheDocument();

    unmount();
    render(<DemoNotice />);
    expect(
      screen.queryByRole("region", { name: "Demo information" }),
    ).not.toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: "Show demo information" }),
    ).toBeInTheDocument();
  });

  it("reopens by keyboard, focuses dismissal, and restores the trigger on Escape", async () => {
    const user = userEvent.setup();
    render(<DemoNotice />);

    const trigger = screen.getByRole("button", {
      name: "Show demo information",
    });
    await user.click(
      screen.getByRole("button", { name: "Dismiss demo information" }),
    );
    trigger.focus();
    await user.keyboard("{Enter}");
    expect(trigger).toHaveAttribute("aria-expanded", "true");
    expect(
      screen.getByRole("button", { name: "Dismiss demo information" }),
    ).toHaveFocus();

    await user.keyboard("{Escape}");
    expect(trigger).toHaveFocus();
    expect(trigger).toHaveAttribute("aria-expanded", "false");
  });
});
