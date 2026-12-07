import { useState } from "react";
import { BookOpen } from "lucide-react";
import { useSiteContent } from "../context/SiteContentContext";
import { api } from "../services/api";
import RollingLabel from "./RollingLabel";

function first(...values) {
  return values.find((value) => value !== null && value !== undefined && value !== "") || "";
}

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

export default function ResourceCard({ resource, onSelect, ui, allowSave = false }) {
  const { content } = useSiteContent();
  const uiCopy = ui || content.publicPages?.library?.ui || {};
  const text = (key, fallback) => dotted(uiCopy, key, fallback);
  const format = first(
    resource.resource_type,
    dotted(content, "appPages.library.resourceCard.format", "Digital resource"),
    "Resource",
  );
  const level = first(resource.education_level_name, resource.level_name);
  const area = first(resource.learning_area_name, resource.collection_name);
  const availability = resource.offline_available
    ? text("downloadable", "Downloadable")
    : text("online", "Online");
  const [busy, setBusy] = useState(false);
  const [saved, setSaved] = useState(false);
  const [saveMessage, setSaveMessage] = useState("");
  const [thumbFailed, setThumbFailed] = useState(false);
  const thumbnail = resource.thumbnail_url && !thumbFailed ? resource.thumbnail_url : "";
  const resourceName = resource.title || "resource";
  const viewAction = text("viewResource", "View resource");
  const preparingAction = text("preparing", "Preparing resource");
  const viewLabel = `${viewAction}: ${resourceName}`;
  const busyLabel = `${preparingAction}: ${resourceName}`;

  async function view() {
    setBusy(true);
    try { await onSelect(resource); }
    finally { setBusy(false); }
  }

  async function saveResource() {
    setBusy(true);
    setSaveMessage("");
    try {
      await api.post("/content/saved/", { resource: resource.id });
      setSaved(true);
      setSaveMessage("Saved to your resources.");
    } catch (error) {
      const alreadySaved = /already|unique/i.test(error.message || "");
      if (alreadySaved) setSaved(true);
      setSaveMessage(alreadySaved ? "This resource is already saved." : error.message || "Could not save this resource.");
    } finally { setBusy(false); }
  }

  return (
    <article className="resource-card panel">
      <div className="resource-card-media">
        {thumbnail ? (
          <img
            src={thumbnail}
            alt={`Thumbnail for ${resource.title}`}
            width="640"
            height="360"
            loading="lazy"
            decoding="async"
            onError={() => setThumbFailed(true)}
          />
        ) : (
          <div className="resource-card-media-fallback" aria-hidden="true">
            <BookOpen size={30} strokeWidth={1.5} />
            <span>{format}</span>
          </div>
        )}
      </div>
      <div className="resource-card-body">
        <div className="resource-card-tags">
          <span className="tag info">{format}</span>
          <span className="tag">{availability}</span>
        </div>
        <h3>{resource.title}</h3>
        {(level || area) && (
          <p className="muted resource-card-context">{[level, area].filter(Boolean).join(" · ")}</p>
        )}
        {resource.description && <p className="resource-card-copy">{resource.description}</p>}
      </div>
      <div className="resource-card-actions">
        <button
          type="button"
          className="secondary small"
          onClick={view}
          aria-label={busy ? busyLabel : viewLabel}
          aria-busy={busy}
          disabled={busy}
        >
          <RollingLabel>{busy ? preparingAction : viewAction}</RollingLabel>
        </button>
        {allowSave && <button type="button" className="ghost small" onClick={saveResource} disabled={busy || saved} aria-pressed={saved}>{saved ? "Saved" : "Save resource"}</button>}
        {saveMessage && <span className="sr-only" role="status">{saveMessage}</span>}
      </div>
    </article>
  );
}
