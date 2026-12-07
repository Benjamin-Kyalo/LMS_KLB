import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { listAll } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { STAFF_ROLES } from "../utilities/roles";
import { formatDateTime } from "../utilities/format";

function dateKey(value) {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  const pad = (value) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`;
}

function dueLabel(value) {
  const date = new Date(value);
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  date.setHours(0, 0, 0, 0);
  const days = Math.round((date - today) / 86400000);
  if (days < 0) return "Past due";
  if (days === 0) return "Due today";
  if (days === 1) return "Due tomorrow";
  return `Due in ${days} days`;
}

export default function CalendarPage() {
  const { user } = useAuth();
  const staff = STAFF_ROLES.has(user?.role);
  const [items, setItems] = useState([]);
  const [filter, setFilter] = useState("ALL");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    Promise.allSettled([
      listAll("/academics/events/"),
      listAll("/courses/assignments/"),
      listAll("/assessments/exams/"),
    ]).then((results) => {
      if (!active) return;
      const [events, assignments, exams] = results;
      const rows = [];
      if (events.status === "fulfilled") rows.push(...events.value.filter((event) => staff || event.is_published).map((event) => ({ id: `event-${event.id}`, type: "EVENT", label: "School event", title: event.title, when: event.start_datetime, description: event.description, to: staff ? "/admin/events" : "/portal/calendar" })));
      if (assignments.status === "fulfilled") rows.push(...assignments.value.filter((assignment) => (staff || assignment.is_published) && assignment.due_date).map((assignment) => ({ id: `assignment-${assignment.id}`, type: "ASSIGNMENT", label: dueLabel(assignment.due_date), title: assignment.title, when: assignment.due_date, description: assignment.course_title || "", to: staff ? "/admin/assignments" : "/portal/assignments" })));
      if (exams.status === "fulfilled") rows.push(...exams.value.filter((exam) => exam.exam_date).map((exam) => ({ id: `exam-${exam.id}`, type: "EXAM", label: dueLabel(exam.exam_date), title: exam.title, when: exam.exam_date, description: exam.subject_name || "", to: staff ? "/admin/exams" : "/portal/reports" })));
      rows.sort((a, b) => new Date(a.when) - new Date(b.when));
      setItems(rows);
      if (results.every((result) => result.status === "rejected")) setError("Calendar information is unavailable. Please try again later.");
    }).catch(() => { if (active) setError("Calendar information is unavailable. Please try again later."); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [staff]);

  const filtered = useMemo(() => items.filter((item) => filter === "ALL" || item.type === filter), [items, filter]);
  const groups = useMemo(() => filtered.reduce((result, item) => {
    const key = dateKey(item.when);
    if (!key) return result;
    (result[key] ||= []).push(item);
    return result;
  }, {}), [filtered]);

  return (
    <section>
      <div className="page-head"><div><div className="overline">Plan ahead</div><h1>Academic calendar</h1><p className="muted">School events, assignment deadlines, and examination dates in one view.</p></div><Link className="button-link ghost" to={staff ? "/admin" : "/portal"}>Back to dashboard</Link></div>
      <div className="panel panel-pad calendar-controls" role="group" aria-label="Filter calendar items">
        {[['ALL', 'All dates'], ['EVENT', 'School events'], ['ASSIGNMENT', 'Assignments'], ['EXAM', 'Exams']].map(([value, label]) => <button key={value} type="button" className={filter === value ? "primary" : "secondary"} aria-pressed={filter === value} onClick={() => setFilter(value)}>{label}</button>)}
      </div>
      {error && <p className="notice warn" role="status">{error}</p>}
      {loading ? <div className="panel panel-pad" role="status">Loading calendar…</div> : !filtered.length ? <div className="panel panel-pad"><h2>No dates to show</h2><p className="muted">Published events and upcoming school work will appear here.</p></div> : (
        <div className="calendar-list">
          {Object.entries(groups).map(([day, dayItems]) => <section className="calendar-day" key={day} aria-labelledby={`day-${day}`}>
            <h2 id={`day-${day}`}>{new Date(`${day}T12:00:00`).toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long", year: "numeric" })}</h2>
            {dayItems.map((item) => <div className="calendar-item" key={item.id}><span className="overline">{item.label}</span><div><strong>{item.title}</strong>{item.description && <p className="muted">{item.description}</p>}</div><span>{item.type === "EXAM" ? "" : formatDateTime(item.when)}</span><Link to={item.to}>Open</Link></div>)}
          </section>)}
        </div>
      )}
    </section>
  );
}
