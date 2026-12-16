import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { ClipboardList } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import { useList } from "../hooks/useApi";
import usePortalChild from "../hooks/usePortalChild";
import useTableControls from "../hooks/useTableControls";
import { api } from "../services/api";
import { isLearner } from "../utilities/roles";
import { formatDateTime } from "../utilities/format";
import DataTable from "../components/DataTable";
import FormField from "../components/FormField";
import Modal from "../components/Modal";
import RollingLabel from "../components/RollingLabel";
import { DialogLead, DialogSection } from "../components/DialogParts";
import { TablePagination, TableToolbar } from "../components/TableTools";

function asArray(value) {
  if (Array.isArray(value)) return value;
  return value?.results || [];
}

function stateTag(status) {
  const tone = status === "RETURNED" ? "info"
    : status === "GRADED" ? "good"
      : status === "SUBMITTED" ? "warn"
        : status === "DRAFT" ? "" : "";
  return <span className={`tag ${tone}`}>{status || "Not started"}</span>;
}

export default function PortalAssignments() {
  const { user } = useAuth();
  const { push } = useToast();
  const child = usePortalChild();
  const learner = isLearner(user);
  const assignments = useList("/courses/assignments/?is_published=true");
  const submissions = useList("/courses/submissions/", child.learnerParams);
  const courses = useList("/courses/");
  const controls = useTableControls(assignments.data);
  const [draft, setDraft] = useState(null);
  const [answer, setAnswer] = useState("");
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [actionError, setActionError] = useState(null);

  const submissionsByAssignment = useMemo(() => {
    const map = new Map();
    asArray(submissions.data).forEach((row) => map.set(String(row.assignment), row));
    return map;
  }, [submissions.data]);

  const courseNames = useMemo(() => {
    const map = new Map();
    asArray(courses.data).forEach((row) => map.set(String(row.id), row.title || "Course"));
    return map;
  }, [courses.data]);

  function openDraft(row) {
    const existing = submissionsByAssignment.get(String(row.id));
    setDraft(row);
    setAnswer(existing?.text_answer || "");
    setFile(null);
    setActionError(null);
  }

  async function save(status) {
    if (!answer.trim() && !file) {
      setActionError("Add an answer or choose a file before saving.");
      return;
    }
    setBusy(true);
    setActionError(null);
    try {
      const existing = submissionsByAssignment.get(String(draft.id));
      const path = existing
        ? `/courses/submissions/${existing.id}/`
        : "/courses/submissions/";
      const method = existing ? "PATCH" : "POST";
      if (file) {
        const body = new FormData();
        body.append("assignment", String(draft.id));
        body.append("text_answer", answer);
        body.append("status", status);
        body.append("attachment", file);
        await api.upload(path, body, method);
      } else {
        const body = { assignment: draft.id, text_answer: answer, status };
        if (existing) await api.patch(path, body);
        else await api.post(path, body);
      }
      push(status === "DRAFT" ? "Draft saved." : "Assignment submitted.", "success");
      setDraft(null);
      await submissions.reload();
    } catch (err) {
      setActionError(err.message || "The submission could not be saved.");
    } finally {
      setBusy(false);
    }
  }

  const errors = [assignments.error, submissions.error, courses.error].filter(Boolean);

  return (
    <section>
      <div className="page-head">
        <div>
          <div className="overline">Learning</div>
          <h1>{child.isGuardian ? "Learner assignments" : "Assignments"}</h1>
          <p>
            {child.isGuardian
              ? "See the work set for the selected learner and open their feedback."
              : "Read your assignments, send your work and follow teacher feedback."}
          </p>
          {child.isGuardian && (
            <p className="muted">
              Viewing {child.selectedLearner?.learner_name || "the selected learner"}.
              {" "}Only a learner can submit work.
            </p>
          )}
        </div>
      </div>

      {errors.map((error, index) => (
        <p className="notice error" role="alert" key={index}>{error}</p>
      ))}

      <div className="notice info dialog-error" role="note">
        Save a draft while you work, then submit when you are ready. Feedback appears after your teacher publishes it.
      </div>

      <TableToolbar title="assignments" controls={controls} onRefresh={assignments.reload} />
      <DataTable
        columns={[
          { key: "title", label: "Assignment" },
          { key: "course", label: "Course", render: (r) => courseNames.get(String(r.course)) || "Course" },
          { key: "due_date", label: "Due", render: (r) => formatDateTime(r.due_date) },
          {
            key: "status",
            label: "My work",
            render: (r) => stateTag(submissionsByAssignment.get(String(r.id))?.status),
          },
          { key: "_actions", label: "Actions", render: (r) => {
            const existing = submissionsByAssignment.get(String(r.id));
            const finished = existing && ["GRADED", "RETURNED"].includes(existing.status);
            if (!learner) {
              return <Link className="ghost small" to="/portal/submissions">View feedback</Link>;
            }
            if (finished) {
              return (
                <div className="row-actions">
                  <Link className="ghost small" to="/portal/submissions">View feedback</Link>
                  {existing.allow_resubmission && existing.current_attempt < existing.max_attempts && (
                    <Link className="small" to="/portal/submissions">Resubmit</Link>
                  )}
                </div>
              );
            }
            return (
              <button className="small" type="button" onClick={() => openDraft(r)}>
                <RollingLabel>{existing ? "Continue" : "Submit work"}</RollingLabel>
              </button>
            );
          } },
        ]}
        rows={controls.visibleRows}
        loading={assignments.loading}
        error={assignments.error}
        emptyTitle="No assignments yet"
        emptyHint="Published assignments from your school will appear here."
      />
      {!assignments.loading && !assignments.error && <TablePagination controls={controls} />}

      {draft && (
        <Modal title="Submit assignment" onClose={() => setDraft(null)}>
          <form onSubmit={(event) => { event.preventDefault(); save("SUBMITTED"); }}>
            <DialogLead icon={ClipboardList} kicker={courseNames.get(String(draft.course)) || "Assignment"}>
              <strong>{draft.title}</strong>
            </DialogLead>
            <DialogSection title="Instructions" hint={draft.due_date ? `Due ${formatDateTime(draft.due_date)}` : "No due date set"}>
              <p className="muted" style={{ whiteSpace: "pre-wrap" }}>
                {draft.instructions || "Your teacher has not added written instructions."}
              </p>
              <p className="muted">
                Maximum score: {draft.max_score ?? "—"} · Attempt {submissionsByAssignment.get(String(draft.id))?.current_attempt || 1} of {draft.max_attempts || 1}
              </p>
            </DialogSection>
            {actionError && <div className="notice error dialog-error" role="alert">{actionError}</div>}
            <DialogSection title="Your work" hint="Write an answer, attach a file, or both.">
              <div className="form-grid">
                <FormField label="Answer" full>
                  <textarea rows={6} value={answer} onChange={(event) => setAnswer(event.target.value)} />
                </FormField>
                <FormField label="Attachment" hint="Optional. PDF, document or image." full>
                  <input type="file" onChange={(event) => setFile(event.target.files?.[0] || null)} />
                </FormField>
              </div>
            </DialogSection>
            <div className="dialog-actions">
              <button type="button" className="ghost" onClick={() => setDraft(null)}>
                <RollingLabel>Cancel</RollingLabel>
              </button>
              <button type="button" className="secondary" disabled={busy} onClick={() => save("DRAFT")}>
                <RollingLabel>{busy ? "Saving…" : "Save draft"}</RollingLabel>
              </button>
              <button type="submit" disabled={busy} aria-busy={busy || undefined}>
                <RollingLabel>{busy ? "Sending…" : "Submit work"}</RollingLabel>
              </button>
            </div>
          </form>
        </Modal>
      )}
    </section>
  );
}
