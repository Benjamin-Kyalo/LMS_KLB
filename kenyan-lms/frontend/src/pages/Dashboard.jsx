import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useList, useResource } from "../hooks/useApi";
import { useDashboardPreferences, orderedSections } from "../hooks/useDashboardPreferences";
import DashboardWidgetSettings from "../components/DashboardWidgetSettings";
import StatCard from "../components/StatCard";
import ChartCard from "../components/ChartCard";
import Loading from "../components/Loading";
import { isLearner, isGuardian, isSuperAdmin, isTeacher } from "../utilities/roles";
import { useTheme } from "../context/ThemeContext";
import { useSiteContent } from "../context/SiteContentContext";
import { useAppCopy } from "../utilities/appCopy";

function dashboardKeyFor(user) {
  if (isLearner(user)) return "learner";
  if (isGuardian(user)) return "parent";
  if (isTeacher(user)) return "teacher";
  if (isSuperAdmin(user)) return "klbAdmin";
  return "schoolAdmin";
}

export default function Dashboard() {
  const { user } = useAuth();
  const { colors } = useTheme();
  const { content } = useSiteContent();
  const copy = useAppCopy();
  const messages = content.messages || {};
  const overview = messages.pageIntroductions?.overview || "Here is a summary of the activities and information available to your account.";
  const dashboardLoading = messages.loading?.[0] || "Preparing your dashboard...";
  const somethingWrong = messages.errors?.somethingWrong || "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.";
  const staffView = !(isLearner(user) || isGuardian(user));
  const dashboardKey = dashboardKeyFor(user);
  const welcomeValues = { "First Name": user?.first_name, "Teacher Name": user?.first_name, "Parent Name": user?.first_name, "School Name": user?.institution_name };
  const summary = useResource(staffView ? "/reports/dashboard/" : null);
  const charts = useResource(staffView ? "/reports/analytics/" : null);
  const announcements = useList("/communications/announcements/");
  const preferences = useDashboardPreferences();

  if (!user) return <Loading label={messages.loading?.[6] || "Checking your account..."} />;
  if (staffView && (summary.loading || charts.loading)) return <Loading label={dashboardLoading} />;

  const chartData = charts.data || {};
  const trend = (chartData.attendance_trend || []).map((item) => ({ label: item.date.slice(5), PRESENT: item.PRESENT, ABSENT: item.ABSENT, LATE: item.LATE, EXCUSED: item.EXCUSED }));
  const exams = (chartData.exam_results || []).map((item) => ({ label: item.label.length > 18 ? `${item.label.slice(0, 17)}…` : item.label, percentage: item.percentage }));
  const learnerCardIndex = dashboardKey === "teacher" ? 5 : dashboardKey === "klbAdmin" ? 4 : 0;
  const sections = [
    { id: "overview", label: "Overview", content: <div className="panel panel-pad"><h2>Today at a glance</h2><p className="muted">Your school workspace is ready. Use the shortcuts below to pick up the next task.</p><div className="portal-shortcuts"><Link to="/admin/learners">Learner records</Link><Link to="/admin/assignments">Assignments</Link><Link to="/admin/attendance">Attendance</Link><Link to="/admin/communications">Messages</Link></div></div> },
    { id: "quick_actions", label: "Key numbers", content: <div className="stat-grid"><StatCard value={summary.data?.total_learners} label={copy(`dashboards.${dashboardKey}.cards.${learnerCardIndex}`, "Learners")} to="/admin/learners" hint="Open learner records"/><StatCard value={summary.data?.active_learners} label="Active learners" to="/admin/learners" hint="Open learner records"/><StatCard value={summary.data?.attendance_rate_percent != null ? `${summary.data.attendance_rate_percent}%` : "—"} label="Attendance rate" to="/admin/attendance" hint="Open attendance register"/><StatCard value={summary.data?.average_exam_score ?? "—"} label="Average exam score" to="/admin/exams" hint="Open exams and results"/></div> },
    { id: "progress", label: "Progress and analytics", content: <><div className="chart-grid chart-grid--focused"><ChartCard title="Attendance over time" subtitle="Last 14 recorded days" type="line" data={trend} xKey="label" series={[{ key: "PRESENT", label: "Present", colour: colors.attendance.PRESENT }, { key: "ABSENT", label: "Absent", colour: colors.attendance.ABSENT }, { key: "LATE", label: "Late", colour: colors.attendance.LATE }, { key: "EXCUSED", label: "Excused", colour: colors.attendance.EXCUSED }]} emptyText="Attendance dates will appear here once marked."/><ChartCard title="Exam performance" subtitle="Percentage score by exam" type="bar" data={exams} xKey="label" series={[{ key: "percentage", label: "Score %", colour: colors.score }]} emptyText="No exam results recorded yet."/></div><p className="chart-more"><Link to="/admin/analytics">Open full analytics →</Link></p></> },
    { id: "work_queue", label: "Teaching workspace", content: <div className="panel panel-pad"><h2>Teaching workspace</h2><p className="muted">Bring class lists, attendance, learner work, and feedback into your daily routine.</p><div className="portal-shortcuts"><Link to="/admin/tutor">Open class and curriculum workspace</Link><Link to="/admin/submissions">Review submissions</Link><Link to="/admin/teacher-approvals">Review teacher approvals</Link></div></div> },
    { id: "calendar", label: "Academic calendar", content: <div className="panel panel-pad"><h2>Upcoming dates</h2><p className="muted">See school events, examinations, assignments, and timetable information together.</p><Link className="button-link secondary" to="/admin/calendar">Open academic calendar</Link></div> },
    { id: "announcements", label: "Announcements", content: <div className="panel panel-pad"><h2>School announcements</h2>{announcements.loading ? <p className="muted">Loading announcements…</p> : announcements.data.slice(0, 3).length ? <ul>{announcements.data.slice(0, 3).map((item) => <li key={item.id}><strong>{item.title}</strong><p>{item.body}</p></li>)}</ul> : <p className="muted">New school announcements will appear here.</p>}<Link to="/admin/communications">Open communications</Link></div> },
    { id: "resources", label: "Learning resources", content: <div className="panel panel-pad"><h2>Learning resources</h2><p className="muted">Manage learning material and collections for your school.</p><Link to="/admin/resources">Open resource library</Link></div> },
    { id: "messages", label: "Messages and updates", content: <div className="panel panel-pad"><h2>Messages and updates</h2><p className="muted">Review direct conversations and notifications that need your attention.</p><div className="portal-shortcuts"><Link to="/admin/communications">Open messages</Link><Link to="/admin/notifications">Open notifications</Link></div></div> },
    { id: "recent_activity", label: "Recent activity", content: <div className="panel panel-pad"><h2>Recent activity</h2><p className="muted">Your recent changes and important records are available in audit history.</p><Link to="/admin/audit">View audit history</Link></div> },
  ];
  const ordered = orderedSections(sections.map((item) => item.id), preferences.layout.order);
  const visible = ordered.filter((id) => !preferences.layout.hidden.includes(id));
  const byId = new Map(sections.map((item) => [item.id, item]));

  return (
    <section>
      <div className="dashboard-hero">
        <div><div className="overline">{copy(`dashboards.${dashboardKey}.title`, "Overview")}</div><h1>{copy(`dashboards.${dashboardKey}.welcome`, `Karibu, ${user.first_name || user.username}`, welcomeValues)}</h1><p>{copy(`dashboards.${dashboardKey}.intro`, overview)}</p><p className="muted">{copy(`dashboards.${dashboardKey}.subIntro`)}</p></div>
      </div>
      <DashboardWidgetSettings sections={sections.map(({ id, label }) => ({ id, label }))} layout={preferences.layout} setLayout={preferences.setLayout} save={preferences.save} saving={preferences.saving} error={preferences.error} />
      {staffView && (summary.error || charts.error) && <div className="notice error" role="alert" style={{ marginBottom: "1rem" }}>{somethingWrong}</div>}
      <div className="dashboard-sections">{visible.map((id) => <section className="dashboard-section" key={id} aria-label={byId.get(id).label}>{byId.get(id).content}</section>)}</div>
    </section>
  );
}
