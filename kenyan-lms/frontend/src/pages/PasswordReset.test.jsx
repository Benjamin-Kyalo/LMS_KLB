import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import PasswordReset from "./PasswordReset";

const mocks = vi.hoisted(() => ({
  post: vi.fn(async () => ({})),
  push: vi.fn(),
}));

vi.mock("../services/api", () => ({ api: { post: mocks.post } }));
vi.mock("../context/ToastContext", () => ({ useToast: () => ({ push: mocks.push }) }));

function renderPage(path) {
  return render(
    <MemoryRouter initialEntries={[path]}>
      <Routes>
        <Route path="/forgot-password" element={<PasswordReset />} />
        <Route path="/reset/:uid/:token" element={<PasswordReset />} />
        <Route path="/login" element={<div>Sign in page</div>} />
      </Routes>
    </MemoryRouter>
  );
}

describe("PasswordReset", () => {
  afterEach(() => {
    cleanup();
    mocks.post.mockClear();
    mocks.push.mockClear();
  });

  it("uses the exact forgot-password wording and confirmation", async () => {
    renderPage("/forgot-password");

    expect(screen.getByRole("heading", {
      name: "Let's get you back into your account.",
    })).toBeTruthy();
    expect(screen.getByText(
      "Enter the email address associated with your account. We will send instructions to help you reset your password.",
    )).toBeTruthy();
    expect(screen.getByRole("button", { name: "Send Reset Instructions" })).toBeTruthy();

    fireEvent.change(screen.getByLabelText("Email address"), {
      target: { value: "learner@example.invalid" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Send Reset Instructions" }));

    await waitFor(() => expect(mocks.post).toHaveBeenCalledWith(
      "/auth/password/reset/request/",
      { email: "learner@example.invalid" },
    ));
    expect(await screen.findByText(
      "Password reset instructions have been sent to the registered email address, if an account matches the details provided.",
    )).toBeTruthy();
  });

  it("uses the exact reset-password wording and success message", async () => {
    renderPage("/reset/uid-1/token-1");

    expect(screen.getByRole("heading", { name: "Choose a new password." })).toBeTruthy();
    expect(screen.getByText(
      "Create a password that is difficult to guess but easy for you to remember. Avoid using passwords you already use elsewhere.",
    )).toBeTruthy();
    expect(screen.getByLabelText("New password")).toBeTruthy();
    expect(screen.getByLabelText("Confirm new password")).toBeTruthy();

    fireEvent.change(screen.getByLabelText("New password"), { target: { value: "StrongPass123" } });
    fireEvent.change(screen.getByLabelText("Confirm new password"), { target: { value: "StrongPass123" } });
    fireEvent.click(screen.getByRole("button", { name: "Update Password" }));

    await waitFor(() => expect(screen.getByText("Sign in page")).toBeTruthy());
    expect(mocks.post).toHaveBeenCalledWith("/auth/password/reset/confirm/", {
      uid: "uid-1",
      token: "token-1",
      new_password: "StrongPass123",
    });
    expect(mocks.push).toHaveBeenCalledWith(
      "Your password has been updated. You can now sign in using your new credentials.",
      "success",
    );
  });
});
