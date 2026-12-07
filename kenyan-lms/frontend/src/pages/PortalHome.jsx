import { useEffect, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useList } from "../hooks/useApi";
import { useDashboardPreferences, orderedSections } from "../hooks/useDashboardPreferences";
import { api } from "../services/api";
import ChartCard from "../components/ChartCard";
import DashboardWidgetSettings from "../components/DashboardWidgetSettings";
import Loading from "../components/Loading";
import { isGuardian, isLearner } from "../utilities/roles";
import { useTheme } from "../context/ThemeContext";
import { useSiteContent } from "../context/SiteContentContext";
import { useAppCopy } from "../utilities/appCopy";
import { readableError } from "../utilities/errorCopy";
import StudyPlanner from "./StudyPlanner";

export default function PortalHome() {
  const { user } = useAuth();
  const { colors } = useTheme();
  const { content } = useSiteContent();
  const copy = useAppCopy();
  const preferences = useDashboardPreferences();
  const messages = content.messages || {};
  const reportsIntro = messages.pageIntroductions?.reports || "Explore the available records and reports to understand activity and progress.";
  const reportLoading = messages.loading?.[5] || "Preparing your report...";
  const somethingWrong = messages.errors?.somethingWrong || "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.";
  const { data: learners, loading } = useList("/reports/my-learners/");
  const [reports, setReports] = useState({});
  const [selectedLearnerId, setSelectedLearnerId] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (loading || !learners.length) return undefined;
    if (!selectedLearnerId || !learners.some((item) => String(item.id) === String(selectedLearnerId))) setSelectedLearnerId(learners[0].id);
    let active = true;
    Promise.allSettled(learners.map((learner) => api.get(`/reports/learner/${learner.id}/`))).then((results) => {
      if (!active) return;
      const next = {};
      results.forEach((result, index) => { if (result.status === "fulfilled") next[learners[index].id] = result.value; });
      setReports(next);
      if (!Object.keys(next).length && results.some((item) => item.status === "rejected")) setError(somethingWrong);
    });
    return () => { active = false; };
  }, [loading, learners, somethingWrong]);

  if (!isLearner(user) && !isGuardian(user)) return <Navigate to="/admin" replace />;
  if (loading) return <Loading label={reportLoading} />;

  const guardian = isGuardian(user);
  const activeLearner = learners.find((item) => String(item.id) === String(selectedLearnerId)) || learners[0];
  const report = activeLearner ? reports[activeLearner.id] : null;
  const dashboardKey = guardian ? "parent" : "learner";
  const welcomeValues = { "First Name": user?.first_name, "Parent Name": user?.first_name };
  const attendanceData = Object.entries(report?.attendance || {}).map(([status, value]) => ({ status, label: status.charAt(0) + status.slice(1).toLowerCase(), value, fill: colors.attendance[status] }));
  const examData = (report?.exams || []).map((item) => { const label = item.label || item.exam || "Exam"; return { label: label.length > 18 ? `${label.slice(0, 17)}…` : label, percentage: item.percentage }; });
  const sections = [
    { id: "overview", label: "Progress snapshot", content: !learners.length ? <div className="panel panel-pad"><h2>No linked learner yet</h2><p className="muted">{guardian ? "Submit your learner's admission number in first-time setup. Reports open after your school verifies the link." : "Your school administrator must add a learner record for you before reports can be shown."}</p>{guardian && user?.onboarding?.is_complete === false && <Link to="/onboarding">Complete setup →</Link>}</div> : <div className="panel panel-pad"><div className="overline">{guardian ? "Linked learner" : "Your record"}</div><h2>{report?.learner?.name || activeLearner.learner_name}</h2>{guardian && learners.length > 1 && <label className="family-learner-select">View learner<select value={activeLearner.id} onChange={(event) => setSelectedLearnerId(event.target.value)}>{learners.map((item) => <option value={item.id} key={item.id}>{item.learner_name} · {item.class_name || "Class not set"}</option>)}</select></label>}<p className="muted">{report?.learner?.admission_number || activeLearner.admission_number} · {report?.learner?.class || activeLearner.class_name || "No class"} · {report?.learner?.institution || user.institution_name}</p><div className="stat-grid"><div className="stat"><div className="num">{report?.average_score ?? "—"}</div><div className="label">Average score</div></div><div className="stat secondary"><div className="num">{report?.attendance?.PRESENT ?? "—"}</div><div className="label">Days present</div></div></div></div> },
    { id: "progress", label: "Progress and reports", content: !learners.length ? <div className="panel panel-pad"><h2>Progress summary</h2><p className="muted">A linked learner record is needed to show progress.</p></div> : <div className="portal-progress-stack"><div className="panel panel-pad printable-progress-summary"><div className="page-head"><div><div className="overline">Learning record</div><h2>Progress summary</h2><p className="muted">A printable snapshot of current attendance and assessment results.</p></div><button type="button" className="secondary" onClick={() => window.print()}>Print / save as PDF</button></div><dl className="detail-list"><div><dt>Learner</dt><dd>{report?.learner?.name || activeLearner.learner_name}</dd></div><div><dt>Class</dt><dd>{report?.learner?.class || activeLearner.class_name || "Not assigned"}</dd></div><div><dt>Average assessment score</dt><dd>{report?.average_score ?? "Not available"}</dd></div><div><dt>Days present</dt><dd>{report?.attendance?.PRESENT ?? "Not available"}</dd></div></dl>{examData.length > 0 && <div><h3>Assessment results</h3><ul>{examData.map((exam) => <li key={exam.label}>{exam.label}: {exam.percentage}%</li>)}</ul></div>}</div>{guardian && learners.length > 1 && <section className="panel panel-pad family-comparison"><div className="overline">Family overview</div><h2>Compare linked learners</h2><div className="table-scroll"><table className="data-table"><thead><tr><th>Learner</th><th>Class</th><th>Average score</th><th>Days present</th></tr></thead><tbody>{learners.map((item) => { const summary = reports[item.id]; return <tr key={item.id}><th scope="row">{item.learner_name}</th><td>{item.class_name || "—"}</td><td>{summary?.average_score ?? "Loading…"}</td><td>{summary?.attendance?.PRESENT ?? "—"}</td></tr>; })}</tbody></table></div></section>}<h2>Progress trends</h2><div className="chart-grid"><ChartCard title="Attendance" subtitle="Recorded days by status" type="pie" data={attendanceData} emptyText="No attendance recorded yet."/><ChartCard title="Assessment scores" subtitle="Percentage score by exam" type="bar" data={examData} xKey="label" series={[{ key: "percentage", label: "Score %", colour: colors.score }]} emptyText="No exam results recorded yet."/></div></div> },
    { id: "quick_actions", label: "Continue learning", content: <div className="panel panel-pad"><h2>{copy(guardian ? "dashboards.parent.sections.1.title" : "dashboards.learner.sections.0.title", "Continue")}</h2><div className="portal-shortcuts"><Link to="/portal/courses">Open my courses →</Link><Link to="/portal/textbooks">Read a textbook →</Link><Link to="/portal/assignments">View assignments →</Link><Link to="/portal/reports">Full progress report →</Link></div></div> },
    { id: "calendar", label: "Academic calendar", content: <div className="panel panel-pad"><h2>Academic calendar</h2><p className="muted">Keep school events, assignment deadlines, and exams together.</p><Link to="/portal/calendar">Open calendar →</Link></div> },
    { id: "work_queue", label: "Study plan", content: guardian ? <div className="panel panel-pad"><h2>Study goals</h2><p className="muted">View a linked learner’s study plan.</p><Link to="/portal/study-plan">Open study plan →</Link></div> : <StudyPlanner compact /> },
    { id: "resources", label: "Saved resources", content: <div className="panel panel-pad"><h2>Saved resources</h2><p className="muted">Return to materials you have bookmarked for learning.</p><Link to="/portal/saved-resources">Open saved resources →</Link></div> },
    { id: "messages", label: "Messages and notifications", content: <div className="panel panel-pad"><h2>Messages and updates</h2><div className="portal-shortcuts"><Link to="/portal/communications">School messages →</Link><Link to="/portal/notifications">Notifications →</Link></div></div> },
  ];
  const ordered = orderedSections(sections.map((item) => item.id), preferences.layout.order);
  const visible = ordered.filter((id) => !preferences.layout.hidden.includes(id));
  const byId = new Map(sections.map((item) => [item.id, item]));

  return <section>
    <div className="dashboard-hero"><div><div className="overline">{copy(`dashboards.${dashboardKey}.title`, guardian ? "Family" : "Your learning")}</div><h1>{copy(`dashboards.${dashboardKey}.welcome`, `Habari, ${user.first_name || user.username}`, welcomeValues)}</h1><p>{copy(`dashboards.${dashboardKey}.intro`, reportsIntro)}</p><p className="muted">{copy(`dashboards.${dashboardKey}.subIntro`)}</p></div></div>
    {error && <div className="notice error" role="alert">{readableError(error, somethingWrong)}</div>}
    <DashboardWidgetSettings sections={sections.map(({ id, label }) => ({ id, label }))} layout={preferences.layout} setLayout={preferences.setLayout} save={preferences.save} saving={preferences.saving} error={preferences.error} />
    <div className="dashboard-sections">{visible.map((id) => <section className="dashboard-section" key={id} aria-label={byId.get(id).label}>{byId.get(id).content}</section>)}</div>
  </section>;
}
