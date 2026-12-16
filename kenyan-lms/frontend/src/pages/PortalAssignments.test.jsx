import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, fireEvent, render, screen, waitFor, within } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import PortalAssignments from "./PortalAssignments";

const mocks = vi.hoisted(() => ({
  post: vi.fn(async () => ({})),
  patch: vi.fn(async () => ({})),
  upload: vi.fn(async () => ({})),
  reload: vi.fn(async () => {}),
  push: vi.fn(),
  actor: { id: 7, role: "LEARNER", full_name: "Learner One" },
  child: {
    isGuardian: false,
    selectedLearnerId: null,
    selectedLearner: null,
    learnerParams: {},
    learnerQuery: "",
  },
  assignments: [{
    id: 12,
    title: "Essay assignment",
    course: 3,
    due_date: "2026-12-20T09:00:00Z",
    max_score: "20.00",
    instructions: "Write one page.",
    max_attempts: 1,
    is_published: true,
  }],
}));

vi.mock("../context/AuthContext", () => ({ useAuth: () => ({ user: mocks.actor }) }));
vi.mock("../context/ToastContext", () => ({ useToast: () => ({ push: mocks.push }) }));
vi.mock("../hooks/usePortalChild", () => ({ default: () => mocks.child }));
vi.mock("../services/api", () => ({
  api: { post: mocks.post, patch: mocks.patch, upload: mocks.upload },
}));
vi.mock("../hooks/useApi", () => ({
  useList: (path) => ({
    data: path.includes("/courses/assignments/") ? mocks.assignments
      : path.includes("/courses/submissions/") ? []
        : [{ id: 3, title: "English" }],
    loading: false,
    error: null,
    reload: mocks.reload,
  }),
}));

describe("learner assignment submission", () => {
  afterEach(() => {
    cleanup();
    vi.clearAllMocks();
    mocks.actor = { id: 7, role: "LEARNER", full_name: "Learner One" };
    mocks.child = {
      isGuardian: false,
      selectedLearnerId: null,
      selectedLearner: null,
      learnerParams: {},
      learnerQuery: "",
    };
  });

  it("submits an assignment without leaving the page", async () => {
    render(<MemoryRouter><PortalAssignments /></MemoryRouter>);
    fireEvent.click(screen.getByRole("button", { name: "Submit work" }));

    const dialog = screen.getByRole("dialog");
    fireEvent.change(within(dialog).getByLabelText("Answer"), {
      target: { value: "My completed answer" },
    });
    fireEvent.click(within(dialog).getByRole("button", { name: "Submit work" }));

    await waitFor(() => expect(mocks.post).toHaveBeenCalledWith(
      "/courses/submissions/",
      {
        assignment: 12,
        text_answer: "My completed answer",
        status: "SUBMITTED",
      },
    ));
    expect(mocks.push).toHaveBeenCalledWith("Assignment submitted.", "success");
  });

  it("keeps guardian access read-only", () => {
    mocks.actor = { id: 8, role: "GUARDIAN" };
    mocks.child = {
      isGuardian: true,
      selectedLearnerId: 5,
      selectedLearner: { id: 5, learner_name: "Anne" },
      learnerParams: { learner: 5 },
      learnerQuery: "?learner=5",
    };
    render(<MemoryRouter><PortalAssignments /></MemoryRouter>);
    expect(screen.getByRole("heading", { name: "Learner assignments" })).toBeTruthy();
    expect(screen.queryByRole("button", { name: "Submit work" })).toBeNull();
  });
});
