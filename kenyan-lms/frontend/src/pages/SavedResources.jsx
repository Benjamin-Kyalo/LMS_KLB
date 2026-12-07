import { useList } from "../hooks/useApi";
import { api } from "../services/api";
import { useToast } from "../context/ToastContext";
import { readableError } from "../utilities/errorCopy";
import { useState } from "react";

export default function SavedResources() {
  const saved = useList("/content/saved/");
  const { push } = useToast();
  const [edits, setEdits] = useState({});

  async function remove(item) {
    try { await api.delete(`/content/saved/${item.id}/`); await saved.reload(); }
    catch (error) { push(readableError(error, "The saved resource could not be removed."), "error"); }
  }

  async function saveDetails(item) {
    const values = edits[item.id] || {};
    try {
      await api.patch(`/content/saved/${item.id}/`, {
        collection_name: values.collection_name ?? item.collection_name,
        note: values.note ?? item.note,
      });
      push("Saved resource updated.", "success");
      await saved.reload();
    } catch (error) { push(readableError(error, "The saved resource could not be updated."), "error"); }
  }

  return (
    <section>
      <div className="page-head"><div><div className="overline">Your personal library</div><h1>Saved resources</h1><p className="muted">Keep useful learning material together so it is easy to find again.</p></div></div>
      {saved.error && <p className="notice error" role="alert">{readableError(saved.error, "Your saved resources could not be loaded.")}</p>}
      {saved.loading ? <div className="panel panel-pad" role="status">Loading saved resources…</div> : !saved.data.length ? <div className="panel panel-pad"><h2>Start a saved collection</h2><p className="muted">Use “Save resource” in the learning library to add materials here.</p></div> : <div className="saved-resource-list">{saved.data.map((item) => { const values = edits[item.id] || {}; return <article className="panel" key={item.id}><div className="overline">{item.collection_name} · {item.resource_type}</div><h2>{item.resource_title}</h2><div className="form-grid"><label>Collection<input maxLength={100} value={values.collection_name ?? item.collection_name} onChange={(event) => setEdits((current) => ({ ...current, [item.id]: { ...current[item.id], collection_name: event.target.value } }))} /></label><label>Note<input maxLength={280} value={values.note ?? item.note} onChange={(event) => setEdits((current) => ({ ...current, [item.id]: { ...current[item.id], note: event.target.value } }))} placeholder="Why did you save this?" /></label></div><div className="actions"><a className="button-link secondary" href={item.resource_url} target="_blank" rel="noreferrer">Open resource</a><button className="ghost small" type="button" onClick={() => saveDetails(item)}>Save details</button><button className="ghost small" type="button" onClick={() => remove(item)}>Remove</button></div></article>; })}</div>}
    </section>
  );
}
