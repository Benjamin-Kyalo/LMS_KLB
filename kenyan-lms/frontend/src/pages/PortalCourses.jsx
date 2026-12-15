import { useMemo, useState } from "react";
import { useList } from "../hooks/useApi";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import Loading from "../components/Loading";
import { readableError } from "../utilities/errorCopy";
import { useLocation } from "react-router-dom";

export default function PortalCourses() {
  const { user } = useAuth();
  const location = useLocation();
  const learner = user?.role === "LEARNER";
  const { push } = useToast();
  const courses = useList("/courses/");
  const modules = useList("/courses/modules/");
  const progress = useList("/courses/progress/");
  const [busyLesson, setBusyLesson] = useState(null);
  const completed = useMemo(() =>
    new Set(progress.data.filter((item) => item.status === "COMPLETED").map((item) => String(item.lesson))),
    [progress.data],
  );

  async function markComplete(lesson) {
    setBusyLesson(lesson.id);
    try {
      await api.post("/courses/progress/mark-complete/", { lesson: lesson.id });
      progress.reload();
      push("Lesson marked complete.", "success");
    } catch (error) {
      push(readableError(error, "Lesson progress could not be saved."), "error");
    } finally { setBusyLesson(null); }
  }

  if (courses.loading || modules.loading || progress.loading) return <Loading label="Opening your learning pathsâ€¦" />;
  const errors = [courses.error, modules.error, progress.error].filter(Boolean);
  const searchTerm = new URLSearchParams(location.search).get("search")?.trim().toLowerCase() || "";
  const rows = courses.data.filter((course) => course.status === "PUBLISHED").map((course) => {
    const courseModules = modules.data.filter((item) => String(item.course) === String(course.id));
    const lessons = courseModules.flatMap((module) => module.lessons || []);
    const completeCount = lessons.filter((lesson) => completed.has(String(lesson.id))).length;
    return { ...course, courseModules, lessons, completeCount, percent: lessons.length ? Math.round(completeCount / lessons.length * 100) : 0 };
  }).filter((course) => !searchTerm || `${course.title} ${course.subject_name || ""} ${course.description || ""}`.toLowerCase().includes(searchTerm));

  return (
    <section>
      <div className="page-head"><div><div className="overline">Your learning path</div><h1>My courses</h1><p className="muted">{searchTerm ? `Search results for â€œ${searchTerm}â€. ` : ""}Move through each course in order, track your progress, and revisit completed lessons.</p></div></div>
      {errors.map((error, index) => <p className="notice error" role="alert" key={index}>{readableError(error, "Some learning information could not be loaded.")}</p>)}
      {!rows.length ? <div className="panel panel-pad"><h2>No courses yet</h2><p className="muted">Published courses from your school will appear here.</p></div> : <div className="learning-path-list">{rows.map((course) => <article className="panel learning-path-card" key={course.id}>
        <div className="page-head"><div><div className="overline">{course.subject_name || "Course"} {course.code ? `Â· ${course.code}` : ""}</div><h2>{course.title}</h2><p className="muted">{course.description || "Follow the modules and lessons below."}</p></div><strong>{course.percent}% complete</strong></div>
        <div className="progress-track" role="progressbar" aria-label={`${course.title} progress`} aria-valuemin="0" aria-valuemax="100" aria-valuenow={course.percent}><span style={{ width: `${course.percent}%` }} /></div>
        <p className="muted">{course.completeCount} of {course.lessons.length} lessons completed Â· {course.courseModules.length} module{course.courseModules.length === 1 ? "" : "s"}</p>
        <div className="learning-path-modules">{course.courseModules.map((module, index) => <details className="learning-path-module" key={module.id}>
          <summary><span>Module {module.sequence || index + 1}: {module.title}</span><span>{(module.lessons || []).filter((lesson) => completed.has(String(lesson.id))).length}/{(module.lessons || []).length} complete</span></summary>
          {module.description && <p className="muted">{module.description}</p>}
          {(module.lessons || []).map((lesson) => <div className="learning-path-lesson" key={lesson.id}><span className={`lesson-status${completed.has(String(lesson.id)) ? " is-complete" : ""}`} aria-hidden="true">{completed.has(String(lesson.id)) ? "âœ“" : "â—‹"}</span><div><strong>{lesson.title}</strong><p className="muted">{lesson.estimated_minutes || 15} min Â· {lesson.content_type?.toLowerCase()}</p></div>{completed.has(String(lesson.id)) ? <span className="tag good">Complete</span> : learner && <button className="secondary small" type="button" disabled={busyLesson === lesson.id} onClick={() => markComplete(lesson)}>{busyLesson === lesson.id ? "Savingâ€¦" : "Mark complete"}</button>}</div>)}
        </details>)}</div>
        {learner && course.lessons.length > 0 && course.completeCount === course.lessons.length && <button type="button" className="secondary" onClick={() => window.print()}>Print course achievement</button>}
        {learner && course.lessons.length > 0 && course.completeCount === course.lessons.length && <article className="course-certificate"><div className="overline">KLB Elimu Â· Learning achievement</div><h1>Certificate of completion</h1><p>This recognises that</p><h2>{user?.full_name || user?.username}</h2><p>completed the learning path</p><h2>{course.title}</h2><p>{course.subject_name || "Course"} Â· {new Date().toLocaleDateString()}</p></article>}
      </article>)}</div>}
    </section>
  );
}


