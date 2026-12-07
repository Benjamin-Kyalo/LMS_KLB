import { afterEach, describe, expect, it } from "vitest";
import { cleanup, render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import AccessDeniedNotice from "./AccessDeniedNotice";

function renderNotice() {
  return render(
    <MemoryRouter initialEntries={[{
      pathname: "/portal",
      state: {
        accessDenied: {
          heading: "This area is not available to your account.",
          content: "Contact your school administrator if you believe you should have access.",
        },
      },
    }]}>
      <AccessDeniedNotice />
    </MemoryRouter>,
  );
}

describe("AccessDeniedNotice", () => {
  afterEach(cleanup);

  it("shows the redirect explanation as a visible alert", async () => {
    renderNotice();
    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toContain("This area is not available to your account.");
    expect(alert.textContent).toContain("Contact your school administrator");
  });

  it("renders nothing when there is no redirect state", () => {
    const { container } = render(<MemoryRouter><AccessDeniedNotice /></MemoryRouter>);
    expect(container.innerHTML).toBe("");
  });
});
