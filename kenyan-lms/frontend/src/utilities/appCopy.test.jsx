import { afterEach, describe, expect, it } from "vitest";
import { cleanup, renderHook } from "@testing-library/react";
import { useAppCopy } from "./appCopy";

describe("useAppCopy", () => {
  afterEach(() => {
    cleanup();
    delete window.__KLB_SITE_CONFIG__;
  });

  it("resolves exact blueprint wording from dotted paths", () => {
    const { result } = renderHook(() => useAppCopy());
    expect(result.current("auth.signIn.heading")).toBe("Welcome back.");
    expect(result.current("appPages.auth.signIn.submitLabel")).toBe("Sign In");
  });

  it("keeps placeholders when no live values are supplied", () => {
    const { result } = renderHook(() => useAppCopy());
    expect(result.current("dashboards.schoolAdmin.welcome"))
      .toBe("Welcome to [School Name], [First Name].");
    expect(result.current("teacher.attendance.confirmation"))
      .toBe("Attendance has been recorded successfully for [Class Name] on [Date].");
  });

  it("substitutes supplied values and preserves unknown placeholders", () => {
    const { result } = renderHook(() => useAppCopy());
    expect(result.current("dashboards.schoolAdmin.welcome", "", {
      "School Name": "Sunrise School",
      first_name: "Amina",
    })).toBe("Welcome to Sunrise School, Amina.");
    expect(result.current("missing.path", "Fallback on [Date]", { date: "12 May" }))
      .toBe("Fallback on 12 May");
    expect(result.current("dashboards.parent.welcome", "", { first_name: "Amina" }))
      .toBe("Welcome, [Parent Name].");
  });

  it("honours runtime overrides and falls back when no copy exists", () => {
    window.__KLB_SITE_CONFIG__ = {
      content: { appPages: { auth: { signIn: { heading: "Custom sign in" } } } },
    };
    const { result } = renderHook(() => useAppCopy());
    expect(result.current("auth.signIn.heading", "Default heading")).toBe("Custom sign in");
    expect(result.current("auth.signIn.usernameLabel", "Email address or username"))
      .toBe("Email address or username");
    expect(result.current("not.a.path", "Fallback text")).toBe("Fallback text");
  });
});
