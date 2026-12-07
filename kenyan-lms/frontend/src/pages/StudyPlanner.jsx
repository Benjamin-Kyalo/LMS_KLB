import { useState } from "react";
import { useList } from "../hooks/useApi";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { isGuardian } from "../utilities/roles";
import { useToast } from "../context/ToastContext";
import { readableError } from "../utilities/errorCopy";

export default function StudyPlanner({ compact = false }) {
  const { user } = useAuth();
  const { push } = useToast();
  const plan = useList("/courses/study-plan/");
  const readOnly = isGuardian(user);
  const [title, setTitle] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [priority, setPriority] = useState("NORMAL");
  const [saving, setSaving] = useState(false);

  async function addItem(event) {
    event.preventDefault();
    setSaving(true);
    try {
      await api.post("/courses/study-plan/", { title, due_date: dueDate || null, priority });
      setTitle(""); setDueDate(""); setPriority("NORMAL");
      await plan.reload();
      push("Study goal added to your plan.", "success");
    } catch (error) { push(readableError(error, "The plan item could not be saved."), "error"); }
    finally { setSaving(false); }
  }

  async function changeStatus(item, status) {
    try {
      await api.patch(`/courses/study-plan/${item.id}/`, { status });
      await plan.reload();
    } catch (error) { push(readableError(error, "The plan could not be updated."), "error"); }
  }

  async function remove(item) {
    try { await api.delete(`/courses/study-plan/${item.id}/`); await plan.reload(); }
    catch (error) { push(readableError(error, "The plan item could not be removed."), "error"); }
  }

  return (
    <section className={compact ? "study-planner compact" : "study-planner"}>
      <div className="page-head"><div><div className="overline">Make time for learning</div>{compact ? <h2>Study planner</h2> : <h1>Study planner</h1>}<p className="muted">Break school work into clear, manageable goals and keep track of what is next.</p></div></div>
      {!readOnly && <form className="panel panel-pad study-plan-form" onSubmit={addItem}><h2>Add a study goal</h2><div className="form-grid"><label>Goal<input value={title} onChange={(event) => setTitle(event.target.value)} maxLength={180} required placeholder="e.g. Revise fractions" /></label><label>Target date<input type="date" value={dueDate} onChange={(event) => setDueDate(event.target.value)} /></label><label>Priority<select value={priority} onChange={(event) => setPriority(event.target.value)}><option value="LOW">Low</option><option value="NORMAL">Normal</option><option value="HIGH">High</option></select></label></div><div className="form-actions"><button type="submit" className="primary" disabled={saving || !title.trim()}>{saving ? "Adding…" : "Add to my plan"}</button></div></form>}
      {readOnly && <p className="notice info">You can view this learner’s study goals here. Only the learner and school staff can change them.</p>}
      {plan.error && <p className="notice error" role="alert">{readableError(plan.error, "Your plan could not be loaded.")}</p>}
      {plan.loading ? <div className="panel panel-pad" role="status">Loading your plan…</div> : plan.data.length ? <div className="planner-list">{plan.data.map((item) => <article className="planner-row" key={item.id}><input type="checkbox" checked={item.status === "DONE"} disabled={readOnly} aria-label={`Mark ${item.title} ${item.status === "DONE" ? "not done" : "done"}`} onChange={(event) => changeStatus(item, event.target.checked ? "DONE" : "PLANNED")} /><div><strong>{item.title}</strong><p className="muted">{item.due_date ? `Target ${new Date(`${item.due_date}T12:00:00`).toLocaleDateString()}` : "No target date"} · {item.priority.toLowerCase()} priority{item.learner_name ? ` · ${item.learner_name}` : ""}</p></div>{!readOnly && <button className="ghost small" type="button" onClick={() => remove(item)}>Remove</button>}</article>)}</div> : <div className="panel panel-pad"><h2>Your plan starts here</h2><p className="muted">Add a study goal, set a target date, and mark it complete when you finish.</p></div>}
    </section>
  );
}
