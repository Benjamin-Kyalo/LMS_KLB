import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import Library from "./Library";

const mocks = vi.hoisted(() => ({
  reload: vi.fn(async () => {}),
  setQuery: vi.fn(),
  setSort: vi.fn(),
  setPage: vi.fn(),
  setFilter: vi.fn(),
  setFilters: vi.fn(),
}));

vi.mock("../hooks/useApi", () => ({
  usePagedResource: () => ({
    data: [], results: [], loading: false, error: null, count: 0,
    page: 1, query: "", sort: "title", filters: {},
    reload: mocks.reload, setQuery: mocks.setQuery, setSort: mocks.setSort,
    setPage: mocks.setPage, setFilter: mocks.setFilter, setFilters: mocks.setFilters,
  }),
  useResource: () => ({ data: {}, loading: false, error: null, reload: mocks.reload }),
}));

describe("library", () => {
  afterEach(() => {
    cleanup();
    delete window.__KLB_SITE_CONFIG__;
  });

  it("renders the managed public headings and introduction", () => {
    const { container } = render(<MemoryRouter><Library /></MemoryRouter>);

    expect(screen.getByRole("heading", { level: 1, name: "The KLB Digital Library" }))
      .toBeTruthy();
    expect(screen.getByRole("heading", {
      name: "Explore educational resources, interactive textbooks and learning materials.",
    })).toBeTruthy();
    expect(screen.getByText(
      "Browse by education level, grade, subject, language and resource type to find material relevant to your learning needs.",
    )).toBeTruthy();
    expect(screen.queryByText(/Do not display a purchase price/)).toBeNull();

    // Implementer-only catalogue fields are no longer printed as prose.
    expect(screen.queryByText("Education level")).toBeNull();
    expect(screen.queryByText("Access availability")).toBeNull();
    expect(screen.queryByText("Search by book title, subject, grade or keyword...")).toBeNull();

    expect(screen.getByRole("heading", { name: "Books to explore" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Find learning resources" })).toBeTruthy();
    expect(container.querySelector(".resource-filters")).toBeTruthy();
  });

  it("renders managed library copy from a runtime override", () => {
    window.__KLB_SITE_CONFIG__ = {
      content: {
        publicPages: {
          library: {
            pageTitle: "Custom library title",
            title: "Custom library introduction",
            introduction: ["Custom introduction paragraph"],
          },
        },
      },
    };
    render(<MemoryRouter><Library /></MemoryRouter>);

    expect(screen.getByRole("heading", { level: 1, name: "Custom library title" })).toBeTruthy();
    expect(screen.getByRole("heading", { name: "Custom library introduction" })).toBeTruthy();
    expect(screen.getByText("Custom introduction paragraph")).toBeTruthy();
  });
});
