// Link values can come from managed content or API records. Only allow shapes
// that React Router or a browser can safely open.
export function safeInternalPath(value) {
  const raw = String(value || "").trim();
  if (!raw.startsWith("/") || raw.startsWith("//") || /[\s<>"'\\]/.test(raw)) return "";
  try {
    const url = new URL(raw, "https://local.invalid");
    if (url.origin !== "https://local.invalid") return "";
    return `${url.pathname}${url.search}${url.hash}`;
  } catch {
    return "";
  }
}

export function safeFileUrl(value) {
  const raw = String(value || "").trim();
  if (!raw || /[\s<>"'\\]/.test(raw)) return "";
  if (raw.startsWith("/")) return safeInternalPath(raw);
  try {
    const url = new URL(raw);
    if (url.protocol !== "https:" && url.protocol !== "http:") return "";
    return url.href;
  } catch {
    return "";
  }
}
