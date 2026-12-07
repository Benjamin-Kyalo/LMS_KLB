import { describe, expect, it } from "vitest";
import { readableError } from "./errorCopy";

describe("readableError", () => {
  const fallback = "Try again.";

  it("keeps a normal platform message", () => {
    expect(readableError("Use a photo at least 640×360 pixels.", fallback))
      .toBe("Use a photo at least 640×360 pixels.");
  });

  it("rejects raw JSON, HTML and stack traces", () => {
    expect(readableError('{"detail":"Forbidden"}', fallback)).toBe(fallback);
    expect(readableError("<div>Internal Server Error</div>", fallback)).toBe(fallback);
    expect(readableError("TypeError: boom\n    at handler (app.js:1)", fallback)).toBe(fallback);
  });

  it("unwraps an Error object and handles empty values", () => {
    expect(readableError(new Error("Saving failed."), fallback)).toBe("Saving failed.");
    expect(readableError(null, fallback)).toBe(fallback);
    expect(readableError("[object Object]", fallback)).toBe(fallback);
  });
});
