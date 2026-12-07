import { useState } from "react";
import { usePagedResource, useResource } from "../hooks/useApi";
import { useSiteContent } from "../context/SiteContentContext";
import ResourceCard from "./ResourceCard";
import ResourceDetail from "./ResourceDetail";
import ResourceFilters from "./ResourceFilters";
import RollingLabel from "./RollingLabel";
import { readableError } from "../utilities/errorCopy";
import { Link, useLocation } from "react-router-dom";

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

function Pagination({ page, setPage, count, pageSize, loading, text }) {
  const pages = Math.max(1, Math.ceil((count || 0) / pageSize));
  if (loading && !count) return null;
  return (
    <nav className="resource-pagination" aria-label="Resource pages">
      <button
        className="ghost small"
        disabled={page <= 1}
        onClick={() => setPage(page - 1)}
        aria-label="Previous page"
      >
        {text("previous", "Previous")}
      </button>
      <span>Page {page} of {pages} · {count} resource{count === 1 ? "" : "s"}</span>
      <button
        className="ghost small"
        disabled={page >= pages}
        onClick={() => setPage(page + 1)}
        aria-label="Next page"
      >
        {text("next", "Next")}
      </button>
    </nav>
  );
}

// One catalogue UI serves the public library and the authenticated portal.
// The endpoint decides visibility; this component only presents what it returns.
export default function ResourceCatalogue({
  endpoint, title, overline, description, className = "", headingLevel = "h1", ui, id,
}) {
  const Heading = headingLevel === "h2" ? "h2" : "h1";
  const { content } = useSiteContent();
  const location = useLocation();
  const uiCopy = ui || content.publicPages?.library?.ui || {};
  const text = (key, fallback) => dotted(uiCopy, key, fallback);
  const [selected, setSelected] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const facets = useResource("/content/facets/");
  const searchFromUrl = new URLSearchParams(location.search).get("keyword") || "";
  const catalogue = usePagedResource(endpoint, { pageSize: 12, sort: "title", query: searchFromUrl });
  const endpointPath = String(endpoint || "");
  const internal = endpointPath.includes("/content/portal/");
  const internalLibrary = endpointPath.includes("/content/portal/resources/");
  const libraryCopy = content.appPages?.library || {};
  const internalCopy = libraryCopy.internal || {};
  const searchCopy = libraryCopy.search || {};
  const searching = Boolean(String(catalogue.query || "").trim());
  const visibleFilters = {
    ...catalogue.filters,
    level: catalogue.filters.education_level || "",
    area: catalogue.filters.learning_area || "",
  };

  const heading = internalLibrary
    ? dotted(searching ? searchCopy : internalCopy, "title", title)
    : title;
  const intro = internalLibrary
    ? dotted(searching ? searchCopy : internalCopy, "intro", description)
    : description;
  const emptyHeading = text("noResources", "No matching resources");
  const emptyCopy = internalLibrary
    ? dotted(
      searchCopy,
      searching ? "noResults" : "noCategory",
      text("noResourcesHint", "Try changing your search or exploring another category."),
    )
    : text("noResourcesHint", "Try changing your search or exploring another category.");

  async function refresh() {
    setRefreshing(true);
    try { await catalogue.reload(); }
    finally { setRefreshing(false); }
  }

  function handleFilter(key, value) {
    // The filter labels are friendly; the API uses its own field names.
    if (key === "level") {
      catalogue.setFilters((previous) => ({ ...previous, education_level: value, learning_area: "" }));
      return;
    }
    if (key === "area") {
      catalogue.setFilter("learning_area", value);
      return;
    }
    catalogue.setFilter(key, value);
  }

  return (
    <section id={id} className={`resource-catalogue ${className}`}>
      <div className="page-head">
        <div>
          {overline && <div className="overline">{overline}</div>}
          <Heading>{heading}</Heading>
          {intro && <p className="muted">{intro}</p>}
        </div>
        <button
          className="secondary"
          onClick={refresh}
          aria-label="Refresh resources"
          aria-busy={refreshing}
          disabled={refreshing}
        >
          {refreshing
            ? <RollingLabel>{text("refreshing", "Refreshing…")}</RollingLabel>
            : <RollingLabel>{text("refresh", "Refresh")}</RollingLabel>}
        </button>
        {internal && <Link className="button-link ghost" to="/portal/saved-resources">Saved resources</Link>}
      </div>

      {facets.error && (
        <div className="notice warn" role="alert">Filters are unavailable right now. Try again.</div>
      )}
      <ResourceFilters
        internal={internal}
        ui={uiCopy}
        facets={facets.data || {}}
        filters={visibleFilters}
        onFilter={handleFilter}
        query={catalogue.query}
        onQuery={catalogue.setQuery}
        sort={catalogue.sort}
        onSort={catalogue.setSort}
      />

      {catalogue.error && (
        <div className="notice error" role="alert">
          {readableError(catalogue.error, "We could not load resources right now. Try again.")}
        </div>
      )}

      {catalogue.loading ? (
        <div className="panel panel-pad" role="status">
          {text("loading", "Opening your learning resources...")}
        </div>
      ) : catalogue.results.length === 0 ? (
        <div className="panel panel-pad">
          <h2>{emptyHeading}</h2>
          <p className="muted">{emptyCopy}</p>
        </div>
      ) : (
        <div className="resource-grid">
          {catalogue.results.map((resource) => (
            <ResourceCard key={resource.id} resource={resource} onSelect={setSelected} ui={uiCopy} allowSave={internal} />
          ))}
        </div>
      )}

      <Pagination
        page={catalogue.page}
        setPage={catalogue.setPage}
        count={catalogue.count}
        pageSize={12}
        loading={catalogue.loading}
        text={text}
      />

      {selected && <ResourceDetail resource={selected} onClose={() => setSelected(null)} ui={uiCopy} />}
    </section>
  );
}
