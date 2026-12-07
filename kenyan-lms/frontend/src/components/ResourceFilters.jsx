import FormField from "./FormField";
import { useSiteContent } from "../context/SiteContentContext";

function dotted(source, path, fallback = "") {
  const found = String(path).split(".").reduce((value, key) => value?.[key], source);
  return typeof found === "string" && found.trim() ? found : fallback;
}

const TYPES = [
  ["PDF", "PDF"], ["VIDEO", "Video"], ["AUDIO", "Audio"],
  ["IMAGE", "Image"], ["INTERACTIVE", "Interactive"], ["LINK", "External link"],
];

function SelectFilter({ label, value, options, onChange, placeholder = "All" }) {
  return (
    <FormField label={label}>
      <select value={value || ""} onChange={(event) => onChange(event.target.value)}>
        <option value="">{placeholder}</option>
        {options.map((option) => (
          <option key={option.value} value={option.value}>{option.label}</option>
        ))}
      </select>
    </FormField>
  );
}

// Public and portal catalogues share the same filter contract. The API owns
// pagination and filtering; this component only collects query parameters.
export default function ResourceFilters({
  facets = {}, filters = {}, onFilter, query = "", onQuery, sort = "title", onSort,
  internal = false, ui,
}) {
  const { content } = useSiteContent();
  const uiCopy = ui || content.publicPages?.library?.ui || {};
  const text = (key, fallback) => dotted(uiCopy, key, fallback);
  const all = text("all", "All");
  const searchPlaceholder = text(
    "resourceSearchPlaceholder",
    dotted(content, "messages.searchPlaceholders.resources", "Title, description or keyword"),
  );
  const levels = facets.levels || [];
  const selectedLevel = String(filters.level || "");
  const level = levels.find((item) => String(item.id) === selectedLevel);
  const areas = level?.learning_areas || facets.learning_areas || [];
  const collections = facets.collections || [];
  const subjects = facets.subjects || [];
  const classes = facets.classes || [];

  return (
    <form className="resource-filters panel panel-pad" onSubmit={(event) => event.preventDefault()}>
      <div className="resource-filter-grid">
        <FormField label={text("searchLabel", "Search resources")} full>
          <input
            type="search"
            value={query}
            placeholder={searchPlaceholder}
            onChange={(event) => onQuery(event.target.value)}
          />
        </FormField>
        <SelectFilter
          label={text("level", "Level")}
          value={filters.level}
          placeholder={all}
          options={levels.map((item) => ({ value: String(item.id), label: item.name }))}
          onChange={(value) => onFilter("level", value)}
        />
        <SelectFilter
          label={text("learningArea", "Learning area")}
          value={filters.area}
          placeholder={all}
          options={areas.map((item) => ({ value: String(item.id), label: item.name }))}
          onChange={(value) => onFilter("area", value)}
        />
        <SelectFilter
          label={text("collection", "Collection")}
          value={filters.collection}
          placeholder={all}
          options={collections.map((item) => ({ value: String(item.id), label: item.name }))}
          onChange={(value) => onFilter("collection", value)}
        />
        <SelectFilter
          label={text("type", "Type")}
          value={filters.resource_type}
          placeholder={all}
          options={TYPES.map(([value, label]) => ({ value, label }))}
          onChange={(value) => onFilter("resource_type", value)}
        />
        <FormField label={text("keyword", "Keyword")}>
          <input
            value={filters.keyword || ""}
            placeholder={text("exampleKeyword", "e.g. fractions")}
            onChange={(event) => onFilter("keyword", event.target.value)}
          />
        </FormField>
        {subjects.length > 0 && (
          <SelectFilter
            label={text("subject", "Subject")}
            value={filters.subject}
            placeholder={all}
            options={subjects.map((item) => ({ value: String(item.id), label: item.name }))}
            onChange={(value) => onFilter("subject", value)}
          />
        )}
        {classes.length > 0 && (
          <SelectFilter
            label={text("class", "Class")}
            value={filters.school_class}
            placeholder={all}
            options={classes.map((item) => ({
              value: String(item.id),
              label: item.display_name || [item.name, item.stream].filter(Boolean).join(" "),
            }))}
            onChange={(value) => onFilter("school_class", value)}
          />
        )}
        <SelectFilter
          label={text("sort", "Sort")}
          value={sort}
          placeholder="Title"
          options={[
            { value: "title", label: "Title A–Z" },
            { value: "-published_at", label: "Newest first" },
            { value: "-size_kb", label: "Largest first" },
          ]}
          onChange={onSort}
        />
      </div>
    </form>
  );
}
