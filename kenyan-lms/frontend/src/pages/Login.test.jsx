import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import Login from "./Login";
import { getSiteContent } from "../config/publicSite";

const mocks = vi.hoisted(() => ({
  signIn: vi.fn(async () => ({ user: { id: 1, role: "LEARNER" } })),
  authError: null,
}));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ signIn: mocks.signIn, loading: false, error: mocks.authError }),
}));

function renderPage() {
  return render(
    <MemoryRouter initialEntries={["/login"]}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/onboarding" element={<div>First-time setup</div>} />
        <Route path="/portal" element={<div>Learner portal</div>} />
      </Routes>
    </MemoryRouter>
  );
}

describe("public sign-in page", () => {
  afterEach(() => {
    cleanup();
    delete window.__KLB_SITE_CONFIG__;
    mocks.signIn.mockClear();
    mocks.authError = null;
  });

  it("does not advertise the internal administration portal", () => {
    const { container } = renderPage();
    expect(container.querySelector('img[src="/images/signin-time.jpg"]')).toBeTruthy();
    expect(screen.getByRole("heading", { level: 2, name: "Welcome back." })).toBeTruthy();
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect([...container.querySelectorAll("a")].some((link) => (link.getAttribute("href") || "").includes("/admin"))).toBe(false);
  });

  it("still provides the dedicated administration sign-in form at its internal route", () => {
    render(<MemoryRouter><Login variant="admin" /></MemoryRouter>);
    expect(screen.getByRole("heading", { level: 2, name: "Administrator sign in" })).toBeTruthy();
    expect(screen.getAllByRole("heading", { level: 1 })).toHaveLength(1);
    expect(screen.getByRole("link", { name: "Redeem an administrator invitation" }).getAttribute("href")).toBe("/admin/signup");
  });

  it("uses editable brand and sign in wording", () => {
    window.__KLB_SITE_CONFIG__ = {
      content: {
        header: { brand: { name: "Custom learning brand" } },
        auth: {
          login: {
            storyImageSrc: "/media/site-content/login/custom.png",
            publicHeading: "Custom sign in heading",
            storyCopy: "Custom sign in story",
            footnote: "Custom sign in footnote",
          },
        },
        appPages: {
          auth: { signIn: { supporting: "Custom sign in note" } },
        },
      },
    };
    const { container } = renderPage();

    expect(container.querySelector('img[src="/media/site-content/login/custom.png"]')).toBeTruthy();
    expect(screen.getByText("Custom learning brand")).toBeTruthy();
    expect(screen.getByRole("heading", { level: 1, name: "Custom sign in heading" })).toBeTruthy();
    expect(screen.getByText("Custom sign in story")).toBeTruthy();
    expect(screen.getByText("Custom sign in footnote")).toBeTruthy();
    expect(screen.getByText("Custom sign in note")).toBeTruthy();
  });

  it("shows the supplied sign-in error and keeps the form usable after a failed attempt", async () => {
    const user = userEvent.setup();
    mocks.signIn.mockRejectedValueOnce(new Error("Invalid credentials"));
    mocks.authError = "Invalid credentials";
    renderPage();

    await user.type(screen.getByLabelText("Email address or username"), "amina");
    await user.type(screen.getByLabelText("Password"), "wrong-password");
    await user.click(screen.getByRole("button", { name: "Sign In" }));

    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toContain(getSiteContent().messages.errors.invalidLogin);
    expect(alert.textContent).not.toContain("Invalid credentials");
    expect(screen.getByLabelText("Email address or username")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Sign In" })).toBeTruthy();
  });

  it("sends an incomplete account to first-time setup", async () => {
    const user = userEvent.setup();
    mocks.signIn.mockResolvedValueOnce({
      user: { id: 4, role: "GUARDIAN", onboarding: { is_complete: false } },
    });
    renderPage();

    await user.type(screen.getByLabelText("Email address or username"), "amina");
    await user.type(screen.getByLabelText("Password"), "StrongPass123!");
    await user.click(screen.getByRole("button", { name: "Sign In" }));

    await waitFor(() => expect(screen.getByText("First-time setup")).toBeTruthy());
  });

  it("renders the exact blueprint sign-in wording", () => {
    renderPage();

    expect(screen.getByRole("heading", { level: 2, name: "Welcome back." })).toBeTruthy();
    expect(screen.getAllByText(
      "Your classroom, learning resources and school activities are just a sign-in away.",
    ).length).toBeGreaterThan(0);
    expect(screen.getByLabelText("Email address or username")).toBeTruthy();
    expect(screen.getByLabelText("Password")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Sign In" })).toBeTruthy();
    expect(screen.getByRole("link", { name: "Forgot Password?" })).toBeTruthy();
    expect(screen.getByText(
      "New to KLB Elimu? You can create a learner, guardian or teacher account, or contact your school administrator for access.",
    )).toBeTruthy();
  });
});
