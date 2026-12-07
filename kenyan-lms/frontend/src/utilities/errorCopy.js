// User-facing error text must stay readable and professional. API failures are
// already reduced to a short message in services/api.js; this is the last line
// of defence for unexpected errors and raw markup or JSON.
const DEFAULT_FALLBACK =
  "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.";

export function readableError(value, fallback = DEFAULT_FALLBACK) {
  if (value && typeof value === "object" && typeof value.message === "string") {
    return readableError(value.message, fallback);
  }
  const text = typeof value === "string" ? value.trim() : "";
  if (!text || text === "[object Object]") return fallback;
  if (/^[\[{]/.test(text) || /<\/?[A-Za-z][^>]*>/.test(text)) return fallback;
  if (/\b(?:TypeError|ReferenceError|SyntaxError)\b/.test(text) || /\n\s+at\s+/.test(text)) {
    return fallback;
  }
  return text.length > 300 ? `${text.slice(0, 297)}…` : text;
}
