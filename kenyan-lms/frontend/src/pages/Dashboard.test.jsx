import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Dashboard from "./Dashboard";

const mocks = vi.hoisted(() => ({
  user: { id: 1, username: "admin", role: "ADMIN" },
}));

vi.mock("../context/AuthContext", () => ({
  useAuth: () => ({ user: mocks.user }),
}));

const summary = {
  total_learners: 12,
  active_learners: 10,
  attendance_rate_percent: 87.5,
  average_exam_score: 74.2,
};
const analytics = {
  attendance_status: [],
  attendance_trend: [],
  exam_results: [],
  learner_status: [],
};

vi.mock("../hooks/useApi", () => ({
  useResource: (path) => ({
    data: path.includes("dashboard") ? summary : analytics,
    loading: false,
    error: null,
    reload: vi.fn(),
  }),
}));

vi.mock("../components/ChartCard", () => ({
  default: ({ title }) => <section aria-label={title}>{title}</section>,
}));

describe("Dashboard", () => {
  afterEach(() => {
    cleanup();
    mocks.user = { id: 1, username: "admin", role: "ADMIN" };
  });

  it("renders clickable KPI cards and the visual report sections", () => {
    render(<MemoryRouter><Dashboard /></MemoryRouter>);
    const learners = screen.getByRole("link", { name: /Learners: 12\. Open details/i });
    expect(learners.getAttribute("href")).toBe("/admin/learners");
    expect(screen.getByRole("link", { name: /Attendance rate: 87\.5%/i }).getAttribute("href")).toBe("/admin/attendance");
    expect(screen.getByRole("button", { name: /Refresh data/i })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Attendance over time" })).toBeTruthy();
    expect(screen.getByRole("region", { name: "Exam performance" })).toBeTruthy();
    expect(screen.queryByRole("region", { name: "Attendance mix" })).toBeNull();
    expect(screen.queryByText("Guided path")).toBeNull();
    expect(screen.queryByRole("heading", { name: "Items Requiring Attention" })).toBeNull();
  });

  it("uses the school administrator blueprint copy and keeps unmatched placeholders", () => {
    render(<MemoryRouter><Dashboard /></MemoryRouter>);

    expect(screen.getByRole("heading", {
      level: 1,
      name: "Welcome to [School Name], [First Name].",
    })).toBeTruthy();
    expect(screen.getByText(
      "Your school's learning activities, people and academic records are brought together here. Take a look at what is happening today and attend to anything that needs your attention.",
    )).toBeTruthy();
    expect(screen.getByText("A well-organised school creates more room for meaningful learning.")).toBeTruthy();
    expect(screen.getByRole("link", { name: /Total Learners: 12/ })).toBeTruthy();
  });

  it("uses the teacher blueprint copy with live names", () => {
    mocks.user = {
      id: 2, username: "grace", first_name: "Grace", role: "TEACHER",
    };
    render(<MemoryRouter><Dashboard /></MemoryRouter>);

    expect(screen.getByRole("heading", { level: 1, name: "Good morning, Grace." })).toBeTruthy();
    expect(screen.getByText(
      "Every learner arrives with questions. Your teaching helps them find the answers.",
    )).toBeTruthy();
    expect(screen.queryByRole("heading", { name: "To Do" })).toBeNull();
    expect(screen.getByRole("link", { name: /Learners I Teach: 12/ })).toBeTruthy();
  });
});
