import { useMemo } from "react";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useList, useResource } from "../hooks/useApi";
import { useSiteContent } from "../context/SiteContentContext";

export default function TeacherWorkspaceHome() {
  const { user } = useAuth();
  const { get } = useSiteContent();
  const roleNames = new Set((user?.roles || []).map((role) => String(role.name || "").toUpperCase()));
  const teacherView = roleNames.has("TEACHER");
  const guardianView = roleNames.has("GUARDIAN");
  const staffView = teacherView || roleNames.has("SCHOOL_ADMIN") || roleNames.has("PLATFORM_SUPER_ADMIN");

  const copy = (key, fallback = "", values) => get(key, { fallback, values });

  const assignments = useList("assignments");
  const submissions = useList("submissions");
  const announcements = useList("announcements");
  const classes = useList("classes");
  const classSubjects = useList("class-subjects");
  const summary = useResource(staffView ? "/admin/summary/" : null);
  const learners = useList("learners");

  const learnerCount = (learners.data?.count ?? (learners.data?.results || learners.data || []).length) || 0;
  const assignmentList = assignments.data?.results || assignments.data || [];
  const submissionList = submissions.data?.results || submissions.data || [];
  const classList = classes.data?.results || classes.data || [];
  const classSubjectList = classSubjects.data?.results || classSubjects.data || [];

  const taughtClasses = useMemo(() => {
    if (!teacherView) return [];
    const teacherId = user?.teacher_profile?.id;
    if (!teacherId) return classList;
    const ids = new Set(
      classSubjectList
        .filter((row) => String(row.teacher) === String(teacherId))
        .map((row) => String(row.classroom))
    );
    const filtered = classList.filter((row) => ids.has(String(row.id)));
    return filtered.length ? filtered : classList;
  }, [teacherView, user, classList, classSubjectList]);

  const pendingSubmissions = useMemo(() => {
    return submissionList.filter((s) => String(s.status || "").toUpperCase() !== "GRADED").slice(0, 6);
  }, [submissionList]);

  const upcomingAssignments = useMemo(() => {
    const now = new Date();
    return assignmentList
      .filter((a) => a.due_date && new Date(a.due_date) >= now)
      .sort((a, b) => new Date(a.due_date) - new Date(b.due_date))
      .slice(0, 5);
  }, [assignmentList]);

  const recentAnnouncements = (announcements.data?.results || announcements.data || []).slice(0, 3);
  const showClasses = taughtClasses.length ? taughtClasses : classList;

  return (
    <section className="stack">
      <div className="dashboard-hero">
        <div>
          <p className="eyebrow">{copy("dashboards.teacher.title", "Overview")}</p>
          <h1>{copy("dashboards.teacher.welcome", `Karibu, ${user?.first_name || user?.username || "Teacher"}`, { TeacherName: user?.first_name || "" })}</h1>
          <p>{copy("dashboards.teacher.intro", "Here is a summary of the activities and information available to your account.")}</p>
          <p className="muted">{copy("dashboards.teacher.subIntro", "Manage your classes, organise learning activities and support learner progress.")}</p>
        </div>
        <div className="hero-side">
          <div className="stat-panel">
            <span className="stat-label">Classes</span>
            <strong>{showClasses.length || 0}</strong>
          </div>
          <div className="stat-panel">
            <span className="stat-label">Learners</span>
            <strong>{learnerCount || 0}</strong>
          </div>
          <div className="stat-panel">
            <span className="stat-label">To mark</span>
            <strong>{pendingSubmissions.length}</strong>
          </div>
        </div>
      </div>

      {staffView && (summary.error || submissions.error || assignments.error) ? (
        <div className="notice error" role="alert">
          Some workspace information could not be loaded right now. You can still use the links below.
        </div>
      ) : null}

      <div className="grid two">
        <article className="card">
          <p className="eyebrow">Today's classes</p>
          <h2>Class overview</h2>
          <p className="muted">{showClasses.length} classes with {learnerCount} linked learners.</p>
          {showClasses.slice(0, 5).length ? (
            <ul className="detail-list">
              {showClasses.slice(0, 5).map((item) => (
                <li key={item.id}>
                  <strong>{item.name}</strong>
                  <span className="muted"> {item.level || ""}{item.stream ? ` - ${item.stream}` : ""}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">Classes assigned to you will appear here.</p>
          )}
          <Link className="inline-link" to="/admin/classes">Open classes</Link>
        </article>

        <article className="card">
          <p className="eyebrow">Marking queue</p>
          <h2>Submissions awaiting feedback</h2>
          <p className="muted">{pendingSubmissions.length} submission{pendingSubmissions.length !== 1 ? "s" : ""} awaiting feedback.</p>
          {pendingSubmissions.length ? (
            <ul className="detail-list">
              {pendingSubmissions.map((item) => (
                <li key={item.id}>
                  <strong>{item.assignment_title || item.assignment_name || `Assignment ${item.assignment}`}</strong>
                  <span className="muted"> {item.learner_name || item.learner || ""} - {item.status || "Submitted"}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">Submissions that need marking will appear here.</p>
          )}
          <Link className="inline-link" to="/admin/submissions">Open submissions</Link>
        </article>
      </div>

      <div className="grid two">
        <article className="card">
          <p className="eyebrow">Upcoming work</p>
          <h2>Assignments due soon</h2>
          <p className="muted">{upcomingAssignments.length} assignment{upcomingAssignments.length !== 1 ? "s" : ""} due soon.</p>
          {upcomingAssignments.length ? (
            <ul className="detail-list">
              {upcomingAssignments.map((item) => (
                <li key={item.id}>
                  <strong>{item.title}</strong>
                  <span className="muted"> Due {item.due_date ? new Date(item.due_date).toLocaleDateString() : "-"}</span>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">No upcoming assignments.</p>
          )}
          <Link className="inline-link" to="/admin/assignments">Open assignments</Link>
        </article>

        <article className="card">
          <p className="eyebrow">Messages and updates</p>
          <h2>School announcements</h2>
          {announcements.loading ? (
            <p className="muted">Loading announcements...</p>
          ) : recentAnnouncements.length ? (
            <ul className="detail-list">
              {recentAnnouncements.map((item) => (
                <li key={item.id}>
                  <strong>{item.title}</strong>
                  <p className="muted">{item.body}</p>
                </li>
              ))}
            </ul>
          ) : (
            <p className="muted">New school announcements will appear here.</p>
          )}
          <Link className="inline-link" to="/admin/communications">Open communications</Link>
        </article>
      </div>

      <article className="card">
        <p className="eyebrow">Quick actions</p>
        <h2>Teaching tasks</h2>
        <div className="action-grid">
          <Link className="action-tile" to="/admin/assignments">
            <strong>Create or review assignments</strong>
            <span className="muted">Set work, deadlines, and instructions.</span>
          </Link>
          <Link className="action-tile" to="/admin/quizzes">
            <strong>Prepare quizzes</strong>
            <span className="muted">Build checks for understanding.</span>
          </Link>
          <Link className="action-tile" to="/admin/gradebook">
            <strong>Open gradebook</strong>
            <span className="muted">Review marks and progress.</span>
          </Link>
          <Link className="action-tile" to="/admin/lessons">
            <strong>Organise lessons</strong>
            <span className="muted">Plan lesson content and resources.</span>
          </Link>
        </div>
      </article>
    </section>
  );
}

