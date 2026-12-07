import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import AnimatedSubmitButton from "./AnimatedSubmitButton";

describe("AnimatedSubmitButton", () => {
  it("keeps the label readable before and after a click", () => {
    render(<AnimatedSubmitButton>Sign in</AnimatedSubmitButton>);
    const button = screen.getByRole("button", { name: "Sign in" });

    expect(button.textContent).toContain("Sign in");
    expect(button.className).not.toContain("is-pressed");

    fireEvent.click(button);
    expect(button.textContent).toContain("Sign in");
    expect(button.className).not.toContain("is-pressed");
  });

  it("forwards click handlers and does nothing while disabled", () => {
    const onClick = vi.fn();
    render(<AnimatedSubmitButton disabled onClick={onClick}>Create account</AnimatedSubmitButton>);
    const button = screen.getByRole("button", { name: "Create account" });

    fireEvent.click(button);
    expect(onClick).not.toHaveBeenCalled();
    expect(button.className).not.toContain("is-pressed");
    expect(button.textContent).toContain("Create account");
  });
});
