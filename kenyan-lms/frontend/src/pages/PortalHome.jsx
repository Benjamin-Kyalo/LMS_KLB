import { useEffect, useState } from "react";
import { Link, Navigate, useOutletContext } from "react-router-dom";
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
  const outlet = useOutletContext() || {};
  const messages = content.messages || {};
  const reportsIntro = messages.pageIntroductions?.reports || "See your learning activity, progress, and next steps in one place.";
  const reportLoading = messages.loading?.[5] || "Loading your learning space...";
  const somethingWrong = messages.errors?.somethingWrong || "We could not load this information right now. Try again.";
  const { data: learners, loading } = useList("/reports/my-learners/");
  const [reports, setReports] = useState({});
  const [selectedLearnerId, setSelectedLearnerId] = useState(null);
  const [error, setError] = useState(null);

  const learnerList = learners?.results || learners || [];
  const guardian = isGuardian(user);
  const learner = isLearner(user);

  useEffect(() => {
    if (guardian && outlet.selectedLearnerId) {
      setSelectedLearnerId(outlet.selectedLearnerId);
    }
  }, [guardian, outlet.selectedLearnerId]);

  useEffect(() => {
    if (loading || !learnerList.length) return undefined;
    if (!selectedLearnerId || !learnerList.some((item) => String(item.id) === String(selectedLearnerId))) {
      setSelectedLearnerId(learnerList[0].id);
    }
    let active = true;
    Promise.allSettled(learnerList.map((item) => api.get(`/reports/learner/${item.id}/`))).then((results) => {
      if (!active) return;
      const next = {};
      results.forEach((result, index) => {
        if (result.status === "fulfilled") next[learnerList[index].id] = result.value;
      });
      setReports(next);
      if (!Object.keys(next).length && results.some((item) => item.status === "rejected")) setError(somethingWrong);
    });
    return () => { active = false; };
  }, [loading, learnerList, selectedLearnerId, somethingWrong]);

  if (!learner && !guardian) return <Navigate to="/admin" replace />;
  if (loading) return <Loading label={reportLoading} />;

  const activeLearner = learnerList.find((item) => String(item.id) === String(selectedLearnerId)) || learnerList[0];
  const report = activeLearner ? reports[activeLearner.id] : null;
  const dashboardKey = guardian ? "parent" : "learner";
  const welcomeValues = { "First Name": user?.first_name, "Parent Name": user?.first_name };

  const attendanceData = Object.entries(report?.attendance || {}).map(([status, value]) => ({
    status,
    label: status.charAt(0) + status.slice(1).toLowerCase(),
    value,
    fill: colors.attendance?.[status] || "#6b7280",
  }));
  const examData = (report?.exams || []).map((item) => {
    const label = item.label || item.exam || "Exam";
    return { label: label.length > 22 ? `${label.slice(0, 21)}...` : label, percentage: item.percentage };
  });

  const sections = [
    {
      id: "overview",
      label: "Progress snapshot",
      content: !learnerList.length ? (
        <div className="panel panel-pad">
          <h2>No linked learner yet</h2>
          <p className="muted">
            {guardian
              ? "Your linked learner will appear here after the school confirms the relationship."
              : "Your school administrator needs to link your learner record before progress can be shown."}
          </p>
          {guardian && user?.onboarding?.is_complete === false && <Link className="inline-link" to="/onboarding">Complete setup</Link>}
        </div>
      ) : (
        <div className="panel panel-pad">
          <div className="overline">{guardian ? "Learner overview" : "Your learning"}</div>
          <h2>{report?.learner?.name || activeLearner?.learner_name || "Learner"}</h2>
          {guardian && learnerList.length > 1 && (
            <label className="family-learner-select">
              View learner
              <select value={activeLearner?.id || ""} onChange={(event) => setSelectedLearnerId(event.target.value)}>
                {learnerList.map((item) => (
                  <option value={item.id} key={item.id}>
                    {item.learner_name} - {item.class_name || "Class not set"}
                  </option>
                ))}
              </select>
            </label>
          )}
          <p className="muted">
            {(report?.learner?.admission_number || activeLearner?.admission_number || "Admission number not set")}
            {" · "}
            {(report?.learner?.class || activeLearner?.class_name || "No class assigned")}
            {" · "}
            {(report?.learner?.institution || user?.institution_name || "School")}
          </p>
          <div className="stat-grid">
            <div className="stat">
              <div className="num">{report?.average_score ?? "-"}</div>
              <div className="label">Average score</div>
            </div>
            <div className="stat secondary">
              <div className="num">{report?.attendance?.PRESENT ?? "-"}</div>
              <div className="label">Days present</div>
            </div>
            <div className="stat">
              <div className="num">{report?.assignments_submitted ?? "-"}</div>
              <div className="label">Assignments submitted</div>
            </div>
          </div>
        </div>
      ),
    },
    {
      id: "quick_actions",
      label: "Continue learning",
      content: (
        <div className="panel panel-pad">
          <h2>{guardian ? "Support learning" : "Continue learning"}</h2>
          <p className="muted">
            {guardian
              ? "Open courses, textbooks, and progress for the selected learner."
              : "Pick up where you left off, read a textbook, or complete an activity."}
          </p>
          <div className="portal-shortcuts">
            <Link to="/portal/courses">My courses</Link>
            <Link to="/portal/textbooks">Textbook library</Link>
            {!guardian && <Link to="/portal/assignments">Assignments</Link>}
            {!guardian && <Link to="/portal/quizzes">Quizzes</Link>}
            <Link to="/portal/reports">Progress report</Link>
          </div>
        </div>
      ),
    },
    {
      id: "progress",
      label: "Progress and reports",
      content: !learnerList.length ? (
        <div className="panel panel-pad"><h2>Progress summary</h2><p className="muted">A linked learner record is needed to show progress.</p></div>
      ) : (
        <div className="portal-progress-stack">
          <div className="panel panel-pad printable-progress-summary">
            <div className="page-head">
              <div>
                <div className="overline">Learning record</div>
                <h2>Progress summary</h2>
                <p className="muted">A clear summary of attendance and assessment results.</p>
              </div>
              <button type="button" className="secondary" onClick={() => window.print()}>Print / save as PDF</button>
            </div>
            <dl className="detail-list">
              <div><dt>Learner</dt><dd>{report?.learner?.name || activeLearner?.learner_name || "-"}</dd></div>
              <div><dt>Class</dt><dd>{report?.learner?.class || activeLearner?.class_name || "Not assigned"}</dd></div>
              <div><dt>Average assessment score</dt><dd>{report?.average_score ?? "Not available"}</dd></div>
              <div><dt>Days present</dt><dd>{report?.attendance?.PRESENT ?? "Not available"}</dd></div>
            </dl>
            {examData.length > 0 && (
              <div>
                <h3>Assessment results</h3>
                <ul>{examData.map((exam) => <li key={exam.label}>{exam.label}: {exam.percentage}%</li>)}</ul>
              </div>
            )}
          </div>
          {guardian && learnerList.length > 1 && (
            <section className="panel panel-pad family-comparison">
              <div className="overline">Family overview</div>
              <h2>Linked learners</h2>
              <div className="table-scroll">
                <table className="data-table">
                  <thead><tr><th>Learner</th><th>Class</th><th>Average score</th><th>Days present</th></tr></thead>
                  <tbody>
                    {learnerList.map((item) => {
                      const summary = reports[item.id];
                      return (
                        <tr key={item.id}>
                          <th scope="row">{item.learner_name}</th>
                          <td>{item.class_name || "-"}</td>
                          <td>{summary?.average_score ?? "Loading..."}</td>
                          <td>{summary?.attendance?.PRESENT ?? "-"}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          )}
          <h2>Progress trends</h2>
          <div className="chart-grid">
            <ChartCard title="Attendance" subtitle="Recorded days by status" type="pie" data={attendanceData} emptyText="No attendance recorded yet." />
            <ChartCard title="Assessment scores" subtitle="Percentage score by exam" type="bar" data={examData} xKey="label" series={[{ key: "percentage", label: "Score %", colour: colors.score || "#1d4ed8" }]} emptyText="No exam results recorded yet." />
          </div>
        </div>
      ),
    },
    { id: "calendar", label: "Academic calendar", content: <div className="panel panel-pad"><h2>Academic calendar</h2><p className="muted">See school events, deadlines, and exams in one place.</p><Link className="inline-link" to="/portal/calendar">Open calendar</Link></div> },
    { id: "work_queue", label: guardian ? "Learning support" : "Study plan", content: guardian ? <div className="panel panel-pad"><h2>Learning support</h2><p className="muted">Check assignments, feedback, and messages from teachers for the selected learner.</p><div className="portal-shortcuts"><Link to="/portal/submissions">Submissions & feedback</Link><Link to="/portal/communications">Messages</Link></div></div> : <StudyPlanner compact /> },
    { id: "resources", label: "Saved resources", content: <div className="panel panel-pad"><h2>Saved resources</h2><p className="muted">Return to materials you saved for later.</p><Link className="inline-link" to="/portal/saved-resources">Open saved resources</Link></div> },
    { id: "messages", label: "Messages and notifications", content: <div className="panel panel-pad"><h2>Messages and updates</h2><div className="portal-shortcuts"><Link to="/portal/communications">Messages</Link><Link to="/portal/notifications">Notifications</Link></div></div> },
  ];

  const ordered = orderedSections(sections.map((item) => item.id), preferences.layout.order);
  const visible = ordered.filter((id) => !preferences.layout.hidden.includes(id));
  const byId = new Map(sections.map((item) => [item.id, item]));

  const heroImage = guardian ? "/images/ref-family.jpg" : "/images/ref-learning.jpg";
  const heroAlt = guardian ? "Parent supporting a learner with school work" : "Learner studying with digital learning resources";

  return (
    <section>
      <div className="role-hero">
        <div className="role-hero-copy">
          <div className="overline">{copy(`dashboards.${dashboardKey}.title`, guardian ? "Parent / Guardian" : "Learner")}</div>
          <h1>{copy(`dashboards.${dashboardKey}.welcome`, guardian ? `Welcome, ${user?.first_name || user?.username || ""}` : "Welcome to your learning space.", welcomeValues)}</h1>
          <p>{copy(`dashboards.${dashboardKey}.intro`, reportsIntro)}</p>
          <p className="muted">
            {copy(`dashboards.${dashboardKey}.subIntro`, guardian
              ? "See progress, attendance, and feedback for your linked learner."
              : "Continue your lessons, complete your activities and track your progress.")}
          </p>
          <div className="role-hero-actions">
            {guardian ? (
              <>
                <Link className="button-link" to="/portal/reports">View progress</Link>
                <Link className="button-link secondary" to="/portal/communications">Messages</Link>
              </>
            ) : (
              <>
                <Link className="button-link" to="/portal/courses">My courses</Link>
                <Link className="button-link secondary" to="/portal/textbooks">Textbook library</Link>
              </>
            )}
          </div>
          <div className="role-hero-stats">
            <div className="role-hero-stat"><span className="num">{report?.average_score ?? "-"}</span><span className="label">Average score</span></div>
            <div className="role-hero-stat"><span className="num">{report?.attendance?.PRESENT ?? "-"}</span><span className="label">Days present</span></div>
            <div className="role-hero-stat"><span className="num">{report?.assignments_submitted ?? "-"}</span><span className="label">Assignments submitted</span></div>
          </div>
        </div>
        <div className="role-hero-media">
          <img src={heroImage} alt={heroAlt} loading="lazy" />
        </div>
      </div>
      {error && <div className="notice error" role="alert">{readableError(error, somethingWrong)}</div>}
      <DashboardWidgetSettings sections={sections.map(({ id, label }) => ({ id, label }))} layout={preferences.layout} setLayout={preferences.setLayout} save={preferences.save} saving={preferences.saving} error={preferences.error} />
      <div className="dashboard-sections">{visible.map((id) => <section className="dashboard-section" key={id} aria-label={byId.get(id).label}>{byId.get(id).content}</section>)}</div>
    </section>
  );
}
