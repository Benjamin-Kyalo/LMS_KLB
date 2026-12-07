import { useCallback } from "react";
import { useSiteContent } from "../context/SiteContentContext";

function getPath(object, path) {
  return path.split(".").reduce((value, key) => value?.[key], object);
}

function lookupValue(values, label) {
  const name = label.trim();
  const pascal = name.replace(/\s+(.)/g, (_, letter) => letter.toUpperCase());
  const camel = pascal.charAt(0).toLowerCase() + pascal.slice(1);
  const snake = name.toLowerCase().replace(/\s+/g, "_");
  for (const key of [name, camel, snake]) {
    if (Object.prototype.hasOwnProperty.call(values, key)
      && values[key] !== null && values[key] !== undefined && values[key] !== "") {
      return values[key];
    }
  }
  return null;
}

function replacePlaceholders(source, values) {
  if (!values || typeof source !== "string") return source;
  return source.replace(/\[([^\]]+)\]/g, (match, label) => {
    const value = lookupValue(values, label);
    return value === null ? match : String(value);
  });
}

export function useAppCopy() {
  const { content } = useSiteContent();
  return useCallback((path, fallback = "", values = null) => {
    const fullPath = String(path).startsWith("appPages.")
      ? String(path)
      : `appPages.${path}`;
    const found = getPath(content, fullPath);
    const source = typeof found === "string" || Array.isArray(found) ? found : fallback;
    return replacePlaceholders(source, values);
  }, [content]);
}
