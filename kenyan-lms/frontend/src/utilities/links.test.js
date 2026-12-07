import { describe, expect, it } from "vitest";
import { safeFileUrl, safeInternalPath } from "./links";

describe("safeInternalPath", () => {
  it("keeps a local path with query and hash", () => {
    expect(safeInternalPath("/portal/reports?learner=1#summary"))
      .toBe("/portal/reports?learner=1#summary");
  });

  it("rejects protocol-relative, absolute and malformed values", () => {
    expect(safeInternalPath("//evil.example.com")).toBe("");
    expect(safeInternalPath("https://evil.example.com")).toBe("");
    expect(safeInternalPath("/portal/courses with spaces")).toBe("");
    expect(safeInternalPath("javascript:alert(1)")).toBe("");
  });
});

describe("safeFileUrl", () => {
  it("keeps local media and ordinary http(s) files", () => {
    expect(safeFileUrl("/media/guide.pdf")).toBe("/media/guide.pdf");
    expect(safeFileUrl("https://cdn.example.com/guide.pdf"))
      .toBe("https://cdn.example.com/guide.pdf");
  });

  it("rejects scripts and unsafe paths", () => {
    expect(safeFileUrl("javascript:alert(1)")).toBe("");
    expect(safeFileUrl("//evil.example.com/guide.pdf")).toBe("");
    expect(safeFileUrl("/media/<script>.pdf")).toBe("");
  });
});
