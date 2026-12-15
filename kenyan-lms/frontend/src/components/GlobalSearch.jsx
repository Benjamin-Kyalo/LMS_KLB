import { useEffect, useMemo, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { Search, X } from "lucide-react";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";

function resultRows(payload) {
  if (Array.isArray(payload)) return payload;
  return payload?.results || [];
}

export default function GlobalSearch() {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [busy, setBusy] = useState(false);
  const inputRef = useRef(null);
  const dialogRef = useRef(null);
  const isStaff = ["ADMIN", "SUPER_ADMIN", "TEACHER", "CUSTOM"].includes(user?.role);
  const isLearner = user?.role === "LEARNER";
  const actions = useMemo(() => [
    ...(isStaff ? [
      { title: "Learners", label: "Manage learner records", to: "/admin/learners" },
      { title: "Assignments", label: "Manage assignments and submissions", to: "/admin/assignments" },
      { title: "Attendance", label: "Open attendance register", to: "/admin/attendance" },
      { title: "Messages", label: "Open school communications", to: "/admin/communications" },
    ] : isLearner ? [
      { title: "My courses", label: "Continue learning", to: "/portal/courses" },
      { title: "Assignments", label: "View work due", to: "/portal/assignments" },
      { title: "Resources", label: "Find learning material", to: "/portal/resources" },
      { title: "Study planner", label: "Plan this week", to: "/portal/study-plan" },
    ] : [
      { title: "Progress", label: "Review learner progress", to: "/portal/reports" },
      { title: "Resources", label: "Find learning material", to: "/portal/resources" },
      { title: "Messages", label: "Contact the school", to: "/portal/communications" },
      { title: "Profile", label: "Manage your account", to: "/portal/profile" },
    ]),
    { title: "Academic calendar", label: "Exams, events, and due dates", to: isStaff ? "/admin/calendar" : "/portal/calendar" },
    { title: "Notifications", label: "Review recent updates", to: isStaff ? "/admin/notifications" : "/portal/notifications" },
  ], [isStaff, isLearner]);

  useEffect(() => {
    const onKey = (event) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setOpen(true);
      } else if (event.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (open) {
      const priorFocus = document.activeElement;
      inputRef.current?.focus();
      return () => priorFocus?.focus?.();
    }
    setQuery(""); setResults([]);
    return undefined;
  }, [open]);

  function trapTab(event) {
    if (event.key !== "Tab") return;
    const nodes = [...(dialogRef.current?.querySelectorAll("a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled])") || [])];
    if (!nodes.length) return;
    const first = nodes[0];
    const last = nodes[nodes.length - 1];
    if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus(); }
    else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus(); }
  }

  useEffect(() => {
    const term = query.trim();
    if (!term || term.length < 2) { setResults([]); setBusy(false); return undefined; }
    let active = true;
    setBusy(true);
    const timer = window.setTimeout(async () => {
      const encoded = encodeURIComponent(term);
      const paths = [
        ["Course", isStaff ? "/admin/courses" : "/portal/courses", `/courses/?search=${encoded}`],
        ...(isStaff || isLearner ? [["Assignment", isStaff ? "/admin/assignments" : "/portal/assignments", `/courses/assignments/?search=${encoded}`]] : []),
        ["Resource", "/portal/resources", `/content/portal/resources/?keyword=${encoded}`],
        ...(isStaff ? [["Learner", "/admin/learners", `/learners/?search=${encoded}`]] : []),
      ];
      const settled = await Promise.allSettled(paths.map(([, , path]) => api.get(path)));
      if (!active) return;
      const mapped = settled.flatMap((result, index) => {
        if (result.status !== "fulfilled") return [];
        const [kind, to] = paths[index];
        const matches = resultRows(result.value).filter((item) => isStaff
          || (kind === "Course" ? item.status === "PUBLISHED"
            : kind === "Assignment" ? item.is_published
              : true));
        return matches.slice(0, 4).map((item) => ({
          kind,
          title: item.title || item.learner_name || item.name || "Untitled",
          detail: item.subject_name || item.course_title || item.class_name || item.description || "",
          to: `${to}?${kind === "Resource" ? "keyword" : "search"}=${encoded}`,
        }));
      });
      setResults(mapped);
      setBusy(false);
    }, 220);
    return () => { active = false; window.clearTimeout(timer); };
  }, [query, isStaff, isLearner]);

  return (
    <div className="global-search-trigger">
      {user && <button type="button" className="secondary" onClick={() => setOpen(true)} aria-label="Open search" title="Search (Ctrl+K)"><Search size={17} aria-hidden="true" /> <span className="global-search-trigger-label">Search</span></button>}
      {open && user && (
        <div className="global-search-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setOpen(false); }}>
          <section ref={dialogRef} className="global-search-dialog" role="dialog" aria-modal="true" aria-labelledby="global-search-title" onKeyDown={trapTab}>
            <div className="form-section">
              <h2 id="global-search-title">Search KLB Elimu</h2>
              <div className="search-input-row"><Search size={18} aria-hidden="true"/><input ref={inputRef} type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search courses, assignments, resources…" aria-label="Search courses, assignments, and resources"/><button type="button" className="ghost small" onClick={() => setOpen(false)} aria-label="Close search"><X size={18}/></button></div>
            </div>
            <div className="global-search-results" aria-live="polite">
              {query.trim().length < 2 && <><p className="overline">Quick access</p>{actions.map((item) => <Link className="global-search-result" key={item.to} to={item.to} onClick={() => setOpen(false)}><strong>{item.title}</strong><span className="muted">{item.label}</span></Link>)}</>}
              {busy && <p className="muted" role="status">Searching…</p>}
              {!busy && query.trim().length >= 2 && results.map((item, index) => <Link className="global-search-result" key={`${item.kind}-${item.title}-${index}`} to={item.to} onClick={() => setOpen(false)}><span className="overline">{item.kind}</span><strong>{item.title}</strong>{item.detail && <span className="muted">{item.detail}</span>}</Link>)}
              {!busy && query.trim().length >= 2 && !results.length && <p className="muted">No matching courses, assignments, or resources were found.</p>}
            </div>
          </section>
        </div>
      )}
    </div>
  );
}
