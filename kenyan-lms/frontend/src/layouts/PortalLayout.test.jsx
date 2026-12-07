import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PortalLayout from "./PortalLayout";

const state = vi.hoisted(() => ({
  user: { id: 1, role: "LEARNER", username: "learner.one" },
  signOut: vi.fn(async () => {}),
}));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: state.user, signOut: state.signOut }),
}));

function renderLayout() {
  return render(
    <MemoryRouter initialEntries={["/portal"]}>
      <PortalLayout />
    </MemoryRouter>
  );
}

describe("PortalLayout", () => {
  afterEach(() => {
    cleanup();
    state.user = { id: 1, role: "LEARNER", username: "learner.one" };
    state.signOut.mockClear();
  });

  it("uses the managed learner menu, role label and navigation name", () => {
    renderLayout();

    expect(screen.getByRole("navigation", { name: "Learner portal" })).toBeTruthy();
    expect(screen.getByText("Learner")).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Dashboard" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Assignments" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Assessments" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Results" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Notifications" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Profile" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Sign out" })).toBeTruthy();
  });

  it("uses the managed parent menu and parent navigation name for guardians", () => {
    state.user = { id: 2, role: "GUARDIAN", username: "guardian.one" };
    renderLayout();

    expect(screen.getByRole("navigation", { name: "Parent portal" })).toBeTruthy();
    expect(screen.getByText("Parent / Guardian")).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Dashboard" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "Learning Progress" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "School Announcements" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "Messages" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "My Account" })).toBeTruthy();
    expect(screen.queryByRole("link", { name: "My Assignments" })).toBeNull();
  });

  it("uses the managed close action for the mobile menu toggle", () => {
    renderLayout();

    const toggle = screen.getByRole("button", { name: "Menu" });
    fireEvent.click(toggle);
    expect(screen.getByRole("button", { name: "Close" })).toBeTruthy();
    expect(screen.getByRole("button", { name: "Close" }).getAttribute("aria-expanded")).toBe("true");
  });
});
