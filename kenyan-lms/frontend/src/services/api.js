// Single place for every HTTP call to the Django backend.
// Reads and mutations go straight to the network; failed requests throw.
// Narrow low-bandwidth caching/queueing is opt-in through server config.

import {
  enqueueWrite, getClientConfig, isCacheable, readCached, writeCached,
} from "./lowBandwidth";
import { readableError } from "../utilities/errorCopy";

const BASE = import.meta.env.VITE_API_BASE_URL || "/api";

export class ApiError extends Error {
  constructor(message, status, details) {
    // Components display error.message directly. Keep it professional here so
    // no raw markup, JSON or stack trace can reach the page.
    super(readableError(message, "The request could not be completed. Please try again."));
    this.status = status;
    this.details = details;
  }
}

// Session authentication uses an HttpOnly cookie plus a readable CSRF cookie.
// The token is also returned after login so the first mutation can proceed
// before the browser has finished writing the cookie.
let memoryCsrfToken = "";

export function setCsrfToken(token) {
  memoryCsrfToken = token || "";
}

export function getCsrfToken() {
  if (memoryCsrfToken) return memoryCsrfToken;
  if (typeof document === "undefined") return "";
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  memoryCsrfToken = match ? decodeURIComponent(match[1]) : "";
  return memoryCsrfToken;
}

const CSRF_METHODS = new Set(["POST", "PATCH", "PUT", "DELETE"]);

// DRF returns absolute pagination links. Accept those, API-prefixed paths and
// plain resource paths without ever producing "/apihttp://..." or "/api/api/...".
function fullUrl(path) {
  if (/^https?:\/\//i.test(path)) return path;
  const baseIsAbsolute = /^https?:\/\//i.test(BASE);
  const basePath = new URL(BASE, "http://local.invalid").pathname.replace(/\/$/, "");
  if (baseIsAbsolute) {
    if (path.startsWith(`${basePath}/`)) return BASE.replace(/\/$/, "") + path.slice(basePath.length);
    return BASE.replace(/\/$/, "") + "/" + path.replace(/^\//, "");
  }
  if (path === basePath || path.startsWith(`${basePath}/`)) return path;
  return BASE + (path.startsWith("/") ? path : "/" + path);
}

// DRF validation errors are usually field keyed, for example
// { image: "Use a photo at least 640×360 pixels." }. Surface that message
// instead of the generic "Bad Request" status text.
function firstMessage(value) {
  if (typeof value === "string") return value;
  if (Array.isArray(value)) return value.length ? firstMessage(value[0]) : "";
  if (!value || typeof value !== "object") return "";
  for (const key of ["detail", "non_field_errors"]) {
    if (value[key]) {
      const found = firstMessage(value[key]);
      if (found) return found;
    }
  }
  for (const item of Object.values(value)) {
    const found = firstMessage(item);
    if (found) return found;
  }
  return "";
}

function apiMessage(data, fallback) {
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    return firstMessage(data) || fallback;
  }
  for (const key of ["detail", "non_field_errors"]) {
    if (data[key]) {
      const found = firstMessage(data[key]);
      if (found) return found;
    }
  }
  for (const [key, value] of Object.entries(data)) {
    const found = firstMessage(value);
    if (found) return `${key.replace(/_/g, " ")}: ${found}`;
  }
  return fallback;
}

// A Django error page is HTML, not an API message. Never show that markup in a
// dialog; give the person a short, professional explanation instead.
function readableNonJsonMessage(text, status) {
  const trimmed = (text || "").trim();
  if (!trimmed) return "";
  if (/<[a-z!\/][^>]*>/i.test(trimmed)) {
    if (status >= 500) {
      return "The server could not complete this request. It has been logged. Please try again.";
    }
    if (status === 404) return "The requested item could not be found.";
    if (status === 403) return "You do not have permission to perform this action.";
    return "The request could not be completed. Please try again.";
  }
  return trimmed.length > 400 ? `${trimmed.slice(0, 397)}…` : trimmed;
}

// Low-level send. Throws ApiError for HTTP failures and TypeError for network
// failures.
async function send(path, { method = "GET", body, headers = {} } = {}) {
  const isForm = typeof FormData !== "undefined" && body instanceof FormData;
  const csrfToken = CSRF_METHODS.has(method.toUpperCase()) ? getCsrfToken() : "";
  let response;
  try {
    response = await fetch(fullUrl(path), {
      method,
      credentials: "include",
      headers: {
        // FormData supplies its own boundary; setting JSON here breaks uploads.
        ...(isForm ? {} : { "Content-Type": "application/json" }),
        ...(csrfToken ? { "X-CSRFToken": csrfToken } : {}),
        ...headers,
      },
      body: isForm ? body : body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    // A network failure arrives as a TypeError. Convert it to the same safe
    // error shape so pages never show browser internals.
    throw new ApiError("We could not reach the server. Check your connection and try again.", 0);
  }

  let data = null;
  const text = await response.text();
  if (text) {
    try { data = JSON.parse(text); }
    catch { data = { detail: readableNonJsonMessage(text, response.status) }; }
  }

  const message = apiMessage(data, response.statusText);
  if (!response.ok) {
    throw new ApiError(message, response.status, data);
  }
  return data;
}

export async function request(path, options = {}) {
  return send(path, options);
}

function mutationHeaders(options) {
  const headers = { ...(options.headers || {}) };
  if (options.ifMatch) headers["If-Match"] = options.ifMatch;
  return headers;
}

// Queue only when the failure is a connection failure and the server has
// explicitly enabled this path. Online validation errors stay unsaved.
function queueFailedMutation(method, path, body, options, originalError) {
  const offline = getClientConfig()?.offline;
  const connectionFailure = !originalError?.status
    || (typeof navigator !== "undefined" && navigator.onLine === false);
  if (!offline?.enabled || !offline.outbox?.enabled || !connectionFailure) {
    throw originalError;
  }
  let item;
  try {
    item = enqueueWrite({
      method, path, body, ifMatch: options.ifMatch || "",
    });
  } catch {
    throw new ApiError(
      "The change could not be saved and could not be queued safely.",
      originalError.status || 400,
      { code: "queue_rejected" },
    );
  }
  if (!item) throw originalError;
  const queued = new ApiError(
    "No connection. This change is queued on this device and needs a retry.",
    0,
    { code: "queued", id: item.id },
  );
  queued.queued = true;
  throw queued;
}

export const api = {
  get: async (path) => {
    const cacheable = isCacheable(path);
    const offline = typeof navigator !== "undefined" && navigator.onLine === false;
    if (cacheable) {
      const cached = readCached(path);
      if (offline) {
        if (cached) return cached.data;
        throw new ApiError("You are offline and this page has not been cached.", 0);
      }
    }
    try {
      const data = await request(path);
      if (cacheable) writeCached(path, data);
      return data;
    } catch (error) {
      if (cacheable) {
        const cached = readCached(path);
        if (cached) return cached.data;
      }
      throw error;
    }
  },
  post: (path, body) => request(path, { method: "POST", body }),
  patch: async (path, body, options = {}) => {
    try {
      return await request(path, {
        method: "PATCH", body, headers: mutationHeaders(options),
      });
    } catch (error) {
      return queueFailedMutation("PATCH", path, body, options, error);
    }
  },
  del: async (path, options = {}) => {
    try {
      return await request(path, {
        method: "DELETE", headers: mutationHeaders(options),
      });
    } catch (error) {
      return queueFailedMutation("DELETE", path, undefined, options, error);
    }
  },
  upload: async (path, formData, method = "PATCH") => {
    if (typeof navigator !== "undefined" && !navigator.onLine) {
      throw new Error("Uploads need a network connection. Try again.");
    }
    return send(path, { method, body: formData });
  },
  // Authenticated downloads fetch a blob so the session cookie is included.
  download: async (path, suggestedName = "download") => {
    if (typeof navigator !== "undefined" && !navigator.onLine) {
      throw new ApiError("Downloads need a network connection. Try again.", 0);
    }
    let response;
    try {
      response = await fetch(fullUrl(path), { credentials: "include" });
    } catch {
      throw new ApiError("We could not reach the server. Check your connection and try again.", 0);
    }
    if (!response.ok) {
      let data = null;
      const text = await response.text();
      if (text) {
        try { data = JSON.parse(text); }
        catch { data = { detail: readableNonJsonMessage(text, response.status) }; }
      }
      throw new ApiError(apiMessage(data, response.statusText), response.status, data);
    }
    const blob = await response.blob();
    const objectUrl = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = objectUrl;
    anchor.download = suggestedName;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(objectUrl), 0);
  },
};

// DRF list endpoints are paginated. This helper always returns an array.
export async function listAll(path) {
  let next = path;
  const items = [];
  while (next) {
    const data = await api.get(next);
    if (Array.isArray(data)) return data;
    items.push(...(data.results || []));
    // Keep the path (including /api) and let fullUrl() decide how to prefix it.
    next = data.next ? new URL(data.next, window.location.origin).pathname + new URL(data.next, window.location.origin).search : null;
  }
  return items;
}
