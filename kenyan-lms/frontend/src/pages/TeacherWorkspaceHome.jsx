import { Link } from "react-router-dom";
import { useResource } from "../hooks/useApi";
import Loading from "../components/Loading";
import { readableError } from "../utilities/errorCopy";

export default function TeacherWorkspaceHome() {
  const workspace = useResource("/teachers/workspace/");
  if (workspace.loading) return <Loading label="Preparing your teaching workspace…" />;
  const data = workspace.data || { classes: [], pending_submissions: 0, unread_messages: 0 };
  return <section>
    <div className="page-head"><div><div className="overline">Daily teaching</div><h1>Teacher workspace</h1><p className="muted">Your classes, attendance, learner work, and messages in one place.</p></div></div>
    {workspace.error && <p className="notice error" role="alert">{readableError(workspace.error, "Your teaching workspace could not be loaded.")}</p>}
    <div className="stat-grid"><div className="stat"><div className="num">{data.classes.length}</div><div className="label">Class and subject groups</div></div><div className="stat"><div className="num">{data.pending_submissions}</div><div className="label">Submissions to review</div></div><div className="stat"><div className="num">{data.unread_messages}</div><div className="label">Unread messages</div></div></div>
    <div className="teacher-class-grid">{data.classes.map((item) => <article className="panel teacher-class-card" key={item.id}><div className="overline">{item.subject} · {item.year}</div><h2>{item.class_name}</h2>{item.term && <p className="muted">{item.term}</p>}<dl className="detail-list"><div><dt>Learners</dt><dd>{item.learner_count}</dd></div><div><dt>Attendance records</dt><dd>{item.attendance_records}</dd></div><div><dt>Work to review</dt><dd>{item.pending_submissions}</dd></div></dl>{item.courses.length > 0 && <div><h3>Courses</h3><ul>{item.courses.map((course) => <li key={course.id}>{course.title}</li>)}</ul></div>}<div className="actions"><Link className="button-link secondary" to={`/admin/attendance?school_class=${item.class_id}`}>Take attendance</Link><Link className="button-link ghost" to="/admin/submissions">Review work</Link></div></article>)}</div>
    {!data.classes.length && <div className="panel panel-pad"><h2>No class assignments yet</h2><p className="muted">Once a school administrator assigns a class and subject, your daily teaching information will appear here.</p></div>}
    <div className="panel panel-pad teacher-workspace-links"><h2>Teaching tools</h2><div className="portal-shortcuts"><Link to="/admin/assignments">Create or review assignments</Link><Link to="/admin/communications">Message families</Link><Link to="/admin/curriculum">Plan a curriculum lesson</Link><Link to="/admin/timetable">View timetable</Link></div></div>
  </section>;
}
