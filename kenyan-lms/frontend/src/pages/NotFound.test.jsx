import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import NotFound from "./NotFound";

const mocks = vi.hoisted(() => ({ user: null }));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: mocks.user }),
}));

function renderPage() {
  return render(<MemoryRouter><NotFound /></MemoryRouter>);
}

describe("NotFound", () => {
  afterEach(() => {
    cleanup();
    mocks.user = null;
  });

  it("sends a visitor to the public homepage", () => {
    renderPage();
    const link = screen.getByRole("link", { name: "Go to the homepage" });
    expect(link.getAttribute("href")).toBe("/");
  });

  it("sends a signed-in user to their workspace", () => {
    mocks.user = { id: 1, role: "GUARDIAN" };
    renderPage();
    const link = screen.getByRole("link", { name: "Return to your workspace" });
    expect(link.getAttribute("href")).toBe("/portal");
  });
});
