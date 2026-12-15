import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen, waitFor } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PortalHome from "./PortalHome";

const state = vi.hoisted(() => ({
  user: {
    id: 40,
    username: "amina.parent",
    first_name: "Amina",
    role: "GUARDIAN",
    roles: [{ name: "GUARDIAN" }],
    institution_name: "Kenya Literature Bureau",
    onboarding: { is_complete: false },
  },
}));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: state.user }),
}));
vi.mock("../context/SiteContentContext", () => ({
  useSiteContent: () => ({
    content: {
      messages: {},
      app: { portalNav: [] },
      appPages: {},
    },
  }),
}));
vi.mock("../utilities/appCopy", () => ({
  useAppCopy: () => (_key, fallback) => fallback,
}));
vi.mock("../context/ThemeContext", () => ({
  useTheme: () => ({ colors: { attendance: {}, score: "#123456" } }),
}));
vi.mock("../hooks/useDashboardPreferences", () => ({
  useDashboardPreferences: () => ({
    layout: { order: [], hidden: [] },
    setLayout: vi.fn(),
    save: vi.fn(),
    saving: false,
    error: null,
  }),
  orderedSections: (ids) => ids,
}));

const getMock = vi.hoisted(() => vi.fn());
vi.mock("../hooks/useApi", () => ({
  useList: () => ({ data: [], loading: false, error: null, reload: vi.fn() }),
}));
vi.mock("../services/api", () => ({
  api: { get: getMock },
}));

describe("guardian portal home", () => {
  afterEach(() => {
    cleanup();
    getMock.mockReset();
  });

  it("explains that learner data stays hidden until a link is verified", async () => {
    render(<MemoryRouter initialEntries={["/portal"]}><PortalHome /></MemoryRouter>);
    await waitFor(() => {
      expect(screen.getByText(/No linked learner yet/)).toBeTruthy();
    });
    expect(screen.getByText(/Your linked learner will appear here after the school confirms the relationship\./)).toBeTruthy();
    expect(screen.getByRole("link", { name: "Complete setup" }).getAttribute("href")).toBe("/onboarding");
  });
});
