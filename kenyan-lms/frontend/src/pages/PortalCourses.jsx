import { useMemo, useState } from "react";
import { BookOpen } from "lucide-react";
import { useList } from "../hooks/useApi";
import usePortalChild from "../hooks/usePortalChild";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import Loading from "../components/Loading";
import Modal from "../components/Modal";
import { DialogLead, DialogSection } from "../components/DialogParts";
import { readableError } from "../utilities/errorCopy";
import { useLocation } from "react-router-dom";

function safeMediaUrl(value) {
  const url = String(value || "");
  if (url.startsWith("/") && !url.startsWith("//")) return url;
  if (/^https:\/\//i.test(url)) return url;
  return "";
}

export default function PortalCourses() {
  const { user } = useAuth();
  const child = usePortalChild();
  const location = useLocation();
  const learner = user?.role === "LEARNER";
  const { push } = useToast();
  const courses = useList("/courses/");
  const modules = useList("/courses/modules/");
  const progress = useList("/courses/progress/", child.learnerParams);
  const [busyLesson, setBusyLesson] = useState(null);
  const [activeLesson, setActiveLesson] = useState(null);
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

  if (courses.loading || modules.loading || progress.loading) return <Loading label="Opening your learning paths…" />;
  const errors = [courses.error, modules.error, progress.error].filter(Boolean);
  const query = new URLSearchParams(location.search);
  const searchTerm = (query.get("keyword") || query.get("search") || "").trim().toLowerCase();
  const rows = courses.data.filter((course) => course.status === "PUBLISHED").map((course) => {
    const courseModules = modules.data.filter((item) => String(item.course) === String(course.id));
    const lessons = courseModules.flatMap((module) => module.lessons || []);
    const completeCount = lessons.filter((lesson) => completed.has(String(lesson.id))).length;
    return { ...course, courseModules, lessons, completeCount, percent: lessons.length ? Math.round(completeCount / lessons.length * 100) : 0 };
  }).filter((course) => !searchTerm || `${course.title} ${course.subject_name || ""} ${course.description || ""}`.toLowerCase().includes(searchTerm));

  return (
    <section>
      <div className="page-head"><div><div className="overline">Your learning path</div><h1>{child.isGuardian ? "Learner courses" : "My courses"}</h1><p className="muted">{searchTerm ? `Search results for “${searchTerm}”. ` : ""}Move through each course in order, track your progress, and revisit completed lessons.</p>{child.isGuardian && <p className="muted">Viewing {child.selectedLearner?.learner_name || "the selected learner"}. Completion is recorded by the learner; see the progress report for their record.</p>}</div></div>
      {errors.map((error, index) => <p className="notice error" role="alert" key={index}>{readableError(error, "Some learning information could not be loaded.")}</p>)}
      {!rows.length ? <div className="panel panel-pad"><h2>No courses yet</h2><p className="muted">Published courses from your school will appear here.</p></div> : <div className="learning-path-list">{rows.map((course) => <article className="panel learning-path-card" key={course.id}>
        <div className="page-head"><div><div className="overline">{course.subject_name || "Course"} {course.code ? `· ${course.code}` : ""}</div><h2>{course.title}</h2><p className="muted">{course.description || "Follow the modules and lessons below."}</p></div><strong>{course.percent}% complete</strong></div>
        <div className="progress-track" role="progressbar" aria-label={`${course.title} progress`} aria-valuemin="0" aria-valuemax="100" aria-valuenow={course.percent}><span style={{ width: `${course.percent}%` }} /></div>
        {learner && course.percent < 100 && course.lessons.find((lesson) => !completed.has(String(lesson.id))) && (
          <button
            className="secondary small"
            type="button"
            onClick={() => setActiveLesson(course.lessons.find((lesson) => !completed.has(String(lesson.id))))}
          >
            Continue learning
          </button>
        )}
        <p className="muted">{course.completeCount} of {course.lessons.length} lessons completed · {course.courseModules.length} module{course.courseModules.length === 1 ? "" : "s"}</p>
        <div className="learning-path-modules">{course.courseModules.map((module, index) => <details className="learning-path-module" key={module.id}>
          <summary><span>Module {module.sequence || index + 1}: {module.title}</span><span>{(module.lessons || []).filter((lesson) => completed.has(String(lesson.id))).length}/{(module.lessons || []).length} complete</span></summary>
          {module.description && <p className="muted">{module.description}</p>}
          {(module.lessons || []).map((lesson) => <div className="learning-path-lesson" key={lesson.id}><span className={`lesson-status${completed.has(String(lesson.id)) ? " is-complete" : ""}`} aria-hidden="true">{completed.has(String(lesson.id)) ? "✓" : "○"}</span><div><button className="ghost small" type="button" onClick={() => setActiveLesson(lesson)} aria-label={`Open lesson ${lesson.title}`}>{lesson.title}</button><p className="muted">{lesson.estimated_minutes || 15} min · {lesson.content_type?.toLowerCase()}</p></div>{completed.has(String(lesson.id)) ? <span className="tag good">Complete</span> : learner && <button className="secondary small" type="button" disabled={busyLesson === lesson.id} onClick={() => markComplete(lesson)}>{busyLesson === lesson.id ? "Saving…" : "Mark complete"}</button>}</div>)}
        </details>)}</div>
        {learner && course.lessons.length > 0 && course.completeCount === course.lessons.length && <button type="button" className="secondary" onClick={() => window.print()}>Print course achievement</button>}
        {learner && course.lessons.length > 0 && course.completeCount === course.lessons.length && <article className="course-certificate"><div className="overline">KLB Elimu · Learning achievement</div><h1>Certificate of completion</h1><p>This recognises that</p><h2>{user?.full_name || user?.username}</h2><p>completed the learning path</p><h2>{course.title}</h2><p>{course.subject_name || "Course"} · {new Date().toLocaleDateString()}</p></article>}
      </article>)}</div>}

      {activeLesson && (
        <Modal title={activeLesson.title} onClose={() => setActiveLesson(null)}>
          <DialogLead icon={BookOpen} kicker={activeLesson.content_type || "Lesson"}>
            Work through this lesson, then mark it complete when you are ready.
          </DialogLead>
          <DialogSection title="Lesson content">
            <p className="muted" style={{ whiteSpace: "pre-wrap" }}>
              {activeLesson.content || "No lesson text has been added yet."}
            </p>
          </DialogSection>
          {safeMediaUrl(activeLesson.media_url) && (
            <DialogSection title="Learning media">
              <a href={safeMediaUrl(activeLesson.media_url)} target="_blank" rel="noopener noreferrer">
                Open lesson media
              </a>
            </DialogSection>
          )}
          {learner && !completed.has(String(activeLesson.id)) && (
            <div className="form-actions">
              <button
                type="button"
                disabled={busyLesson === activeLesson.id}
                onClick={async () => { await markComplete(activeLesson); setActiveLesson(null); }}
              >
                Mark complete
              </button>
              <button type="button" className="ghost" onClick={() => setActiveLesson(null)}>Close</button>
            </div>
          )}
          {(!learner || completed.has(String(activeLesson.id))) && (
            <div className="form-actions">
              <button type="button" className="ghost" onClick={() => setActiveLesson(null)}>Close</button>
            </div>
          )}
        </Modal>
      )}
    </section>
  );
}


