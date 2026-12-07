import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useResource } from "../hooks/useApi";
import StatCard from "../components/StatCard";
import ChartCard from "../components/ChartCard";
import Loading from "../components/Loading";
import RollingLabel from "../components/RollingLabel";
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
  const overview = messages.pageIntroductions?.overview
    || "Here is a summary of the activities and information available to your account.";
  const dashboardLoading = messages.loading?.[0] || "Preparing your dashboard...";
  const somethingWrong = messages.errors?.somethingWrong
    || "We could not complete that action. Try again. If it continues, contact your school administrator or use the Help Centre.";
  const staffView = !(isLearner(user) || isGuardian(user));
  const dashboardKey = dashboardKeyFor(user);
  const welcomeValues = {
    "First Name": user?.first_name,
    "Teacher Name": user?.first_name,
    "Parent Name": user?.first_name,
    "School Name": user?.institution_name,
  };
  const summary = useResource(staffView ? "/reports/dashboard/" : null);
  const charts = useResource(staffView ? "/reports/analytics/" : null);

  if (!user) return <Loading label={messages.loading?.[6] || "Checking your account..."} />;
  if (staffView && (summary.loading || charts.loading)) return <Loading label={dashboardLoading} />;

  const chartData = charts.data || {};
  const trend = (chartData.attendance_trend || []).map((item) => ({
    label: item.date.slice(5),
    PRESENT: item.PRESENT,
    ABSENT: item.ABSENT,
    LATE: item.LATE,
    EXCUSED: item.EXCUSED,
  }));
  const exams = (chartData.exam_results || []).map((item) => ({
    label: item.label.length > 18 ? `${item.label.slice(0, 17)}…` : item.label,
    percentage: item.percentage,
  }));
  const learnerCardIndex = dashboardKey === "teacher" ? 5 : dashboardKey === "klbAdmin" ? 4 : 0;

  function refresh() {
    summary.reload();
    charts.reload();
  }

  return (
    <section>
      <div className="page-head">
        <div>
          <div className="overline">{copy(`dashboards.${dashboardKey}.title`, "Overview")}</div>
          <h1>{copy(`dashboards.${dashboardKey}.welcome`, `Karibu, ${user.first_name || user.username}`, welcomeValues)}</h1>
          <p>{copy(`dashboards.${dashboardKey}.intro`, overview)}</p>
          <p className="muted">{copy(`dashboards.${dashboardKey}.subIntro`)}</p>
        </div>
        <div className="actions">
          {staffView && (
            <button className="secondary" onClick={refresh}>
              <RollingLabel>Refresh data</RollingLabel>
            </button>
          )}
        </div>
      </div>

      {staffView && (summary.error || charts.error) ? (
        <div className="notice error" role="alert" style={{ marginBottom: "1rem" }}>
          {somethingWrong}{" "}
          <button className="ghost small" onClick={refresh}><RollingLabel>Try again</RollingLabel></button>
        </div>
      ) : null}

      {staffView && !summary.error && (
        <>
          <div className="stat-grid">
            <StatCard
              value={summary.data?.total_learners}
              label={copy(`dashboards.${dashboardKey}.cards.${learnerCardIndex}`, "Learners")}
              to="/admin/learners"
              hint="Open learner records"
            />
            <StatCard value={summary.data?.active_learners} label="Active learners" to="/admin/learners" hint="Open learner records" />
            <StatCard
              value={summary.data?.attendance_rate_percent != null ? `${summary.data.attendance_rate_percent}%` : "—"}
              label="Attendance rate"
              to="/admin/attendance"
              hint="Open attendance register"
            />
            <StatCard
              value={summary.data?.average_exam_score ?? "—"}
              label="Average exam score"
              to="/admin/exams"
              hint="Open exams and results"
            />
          </div>

          <div className="chart-grid chart-grid--focused">
            <ChartCard
              title="Attendance over time"
              subtitle="Last 14 recorded days"
              type="line"
              data={trend}
              xKey="label"
              series={[
                { key: "PRESENT", label: "Present", colour: colors.attendance.PRESENT },
                { key: "ABSENT", label: "Absent", colour: colors.attendance.ABSENT },
                { key: "LATE", label: "Late", colour: colors.attendance.LATE },
                { key: "EXCUSED", label: "Excused", colour: colors.attendance.EXCUSED },
              ]}
              emptyText="Attendance dates will appear here once marked."
            />
            <ChartCard
              title="Exam performance"
              subtitle="Percentage score by exam"
              type="bar"
              data={exams}
              xKey="label"
              series={[{ key: "percentage", label: "Score %", colour: colors.score }]}
              emptyText="No exam results recorded yet."
            />
          </div>
          <div className="chart-more">
            <Link to="/admin/analytics">Open the full analytics view →</Link>
          </div>
        </>
      )}
    </section>
  );
}
