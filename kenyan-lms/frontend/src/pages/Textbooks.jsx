import { useState } from "react";
import { Link } from "react-router-dom";
import { useList } from "../hooks/useApi";
import usePortalChild from "../hooks/usePortalChild";
import { api } from "../services/api";
import Modal from "../components/Modal";
import Loading from "../components/Loading";
import RollingLabel from "../components/RollingLabel";
import { statusTag } from "../utilities/format";
import { useToast } from "../context/ToastContext";
import { useAuth } from "../context/AuthContext";
import { isLearner } from "../utilities/roles";

export default function Textbooks({ resourcesTo = "/portal/resources" }) {
  // The catalogue endpoint only returns published titles that this
  // institution has an active licence for.
  const { data, loading, error, reload } = useList("/content/available/");
  const { push } = useToast();
  const { user } = useAuth();
  const child = usePortalChild();
  const learner = isLearner(user);
  const [detail, setDetail] = useState(null);
  const [detailError, setDetailError] = useState(null);
  const [refreshing, setRefreshing] = useState(false);
  const [selectedChapter, setSelectedChapter] = useState(null);
  const [chapterBusy, setChapterBusy] = useState(false);
  const [chapterProgress, setChapterProgress] = useState({});

  async function open(id) {
    setDetailError(null);
    try {
      const [book, progress] = await Promise.all([
        api.get(`/content/available/${id}/read/`),
        learner || child.isGuardian
          ? api.get(`/content/chapter-progress/${child.learnerQuery}`).catch(() => null)
          : Promise.resolve(null),
      ]);
      setDetail(book);
      const rows = Array.isArray(progress) ? progress : progress?.results || [];
      setChapterProgress(Object.fromEntries(rows.map((row) => [String(row.chapter), row])));
    } catch (err) { setDetailError(err.message); }
  }

  async function refresh() {
    setRefreshing(true);
    try { await reload(); }
    finally { setRefreshing(false); }
  }

  function readChapter(chapter) {
    setSelectedChapter(chapter);
  }

  function closeChapter() {
    setSelectedChapter(null);
  }

  async function markChapter(status) {
    if (!selectedChapter || !detail) return;
    setChapterBusy(true);
    try {
      // The API derives the learner from the signed-in account, so retries
      // cannot be redirected to another learner record.
      const saved = await api.post("/content/chapter-progress/mark/", {
        chapter: selectedChapter.id,
        status,
        ...(status === "COMPLETED" ? { completed_at: new Date().toISOString() } : {}),
      });
      setChapterProgress((current) => ({
        ...current,
        [String(selectedChapter.id)]: saved,
      }));
      push(status === "COMPLETED" ? "Chapter marked as completed." : "Chapter marked as in progress.", "success");
    } catch (err) {
      push(err.message || "Could not save reading progress.", "error");
    } finally {
      setChapterBusy(false);
    }
  }

  if (loading) return <Loading />;

  return (
    <section>
      <div className="page-head">
        <div>
          <div className="overline">Digital publishing</div>
          <h1>Textbook library</h1>
          <p className="muted">Open licensed textbooks, read chapters, and keep track of your learning.</p>
          {child.isGuardian && (
            <p className="muted">Viewing resources for {child.selectedLearner?.learner_name || "the selected learner"}. Reading progress belongs to the learner.</p>
          )}
        </div>
        <div className="actions">
          <button className="secondary" onClick={refresh} aria-busy={refreshing} disabled={refreshing}>
            {refreshing ? "Refreshing..." : <RollingLabel>Refresh catalogue</RollingLabel>}
          </button>
        </div>
      </div>

      {error && <div className="notice error">{error}</div>}
      {!error && data.length === 0 && (
        <div className="panel panel-pad" style={{ textAlign: "center", padding: "2rem" }}>
          <h3>No licensed textbooks available yet</h3>
          <p className="muted">Published titles appear here once your institution has an active content licence.</p>
          <Link to={resourcesTo} className="button-link">
            <RollingLabel>Browse learning resources</RollingLabel>
          </Link>
        </div>
      )}

      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(260px,1fr))", gap: "1rem" }}>
        {data.map((book) => (
          <div key={book.id} className="panel panel-pad">
            <div className="overline">{book.publisher_name || "KLB"}</div>
            <h3 style={{ marginBottom: "0.3rem" }}>{book.title}</h3>
            <p className="muted" style={{ fontSize: "0.85rem" }}>{book.subject_name || "General"} - {book.chapter_count} chapters</p>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "0.6rem" }}>
              {statusTag(book.status)}
              <button
                className="secondary small"
                onClick={() => open(book.id)}
                aria-label={`Open ${book.title || "textbook"}`}
              >
                Open
              </button>
            </div>
          </div>
        ))}
      </div>

      {detailError && <div className="notice error" style={{ marginTop: "1rem" }}>{detailError}</div>}

      {detail && (
        <Modal title={detail.title} onClose={() => { setDetail(null); setSelectedChapter(null); }}>
          <p className="muted">{detail.description || "No description provided."}</p>
          {learner && (detail.chapters || []).length > 0 && (
            <button
              className="secondary small"
              type="button"
              onClick={() => {
                const chapters = detail.chapters || [];
                const next = chapters.find((chapter) => chapterProgress[String(chapter.id)]?.status === "IN_PROGRESS")
                  || chapters.find((chapter) => chapterProgress[String(chapter.id)]?.status !== "COMPLETED")
                  || chapters[0];
                readChapter(next);
              }}
            >
              Continue reading
            </button>
          )}
          {(detail.chapters || []).length === 0 && <p className="muted">This title has no chapters yet.</p>}
          <div style={{ display: "grid", gap: "0.75rem", marginTop: "0.75rem" }}>
            {(detail.chapters || []).map((chapter) => (
              <div key={chapter.id} style={{ border: "1px solid var(--line)", padding: "0.85rem", borderRadius: "8px", background: selectedChapter?.id === chapter.id ? "var(--ramp-50)" : "#fff" }}>
                <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", alignItems: "flex-start", flexWrap: "wrap" }}>
                  <div>
                    <strong>Chapter {chapter.chapter_number}: {chapter.title}</strong>
                    <div className="muted" style={{ fontSize: "0.85rem", marginTop: "0.2rem" }}>
                      {(chapter.exercises || []).length} exercises - {(chapter.resources || []).length} resources
                    </div>
                    {learner && chapterProgress[String(chapter.id)] && (
                      <span className={`tag ${chapterProgress[String(chapter.id)].status === "COMPLETED" ? "good" : "warn"}`}>
                        {chapterProgress[String(chapter.id)].status === "COMPLETED" ? "Completed" : "In progress"}
                      </span>
                    )}
                  </div>
                  <button
                    className="small"
                    onClick={() => readChapter(chapter)}
                    aria-label={`Read chapter ${chapter.chapter_number}: ${chapter.title}`}
                  >
                    {selectedChapter?.id === chapter.id ? "Reading" : "Read chapter"}
                  </button>
                </div>
              </div>
            ))}
          </div>

          {selectedChapter && (
            <div style={{ marginTop: "1.25rem", borderTop: "1px solid var(--line)", paddingTop: "1rem" }}>
              <p className="eyebrow">Chapter reader</p>
              <h3 style={{ marginTop: "0.25rem" }}>Chapter {selectedChapter.chapter_number}: {selectedChapter.title}</h3>
              {selectedChapter.summary ? <p className="muted">{selectedChapter.summary}</p> : null}
              <div style={{ border: "1px solid var(--line)", padding: "1rem", margin: "1rem 0", minHeight: "220px", overflowY: "auto", background: "var(--paper)", lineHeight: "1.7", borderRadius: "8px" }}>
                {selectedChapter.content || <p className="muted">No chapter content is available for this chapter yet.</p>}
              </div>

              {(selectedChapter.resources || []).length > 0 && (
                <div style={{ marginBottom: "1rem" }}>
                  <h4>Learning resources</h4>
                  <ul>
                    {(selectedChapter.resources || []).map((r) => (
                      <li key={r.id}>{r.title || r.resource_title || `Resource ${r.id}`}</li>
                    ))}
                  </ul>
                </div>
              )}
              {(selectedChapter.exercises || []).length > 0 && (
                <div style={{ marginBottom: "1rem" }}>
                  <h4>Practice activities</h4>
                  <ul>
                    {(selectedChapter.exercises || []).map((ex) => (
                      <li key={ex.id}>{ex.title || ex.question || `Exercise ${ex.id}`}</li>
                    ))}
                  </ul>
                </div>
              )}

              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "0.75rem", flexWrap: "wrap" }}>
                <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
                  {learner && (
                    <>
                      <button className="secondary small" onClick={() => markChapter("IN_PROGRESS")} disabled={chapterBusy} aria-label="Mark chapter as in progress">
                        <RollingLabel>{chapterBusy ? "Saving..." : "Mark in progress"}</RollingLabel>
                      </button>
                      <button className="small" onClick={() => markChapter("COMPLETED")} disabled={chapterBusy} aria-label="Mark chapter as completed">
                        <RollingLabel>{chapterBusy ? "Saving..." : "Mark completed"}</RollingLabel>
                      </button>
                    </>
                  )}
                </div>
                <button className="ghost small" onClick={closeChapter} aria-label="Close chapter reader">
                  Close chapter
                </button>
              </div>
            </div>
          )}

          <div className="form-actions">
            <button type="button" className="ghost" onClick={() => { setDetail(null); setSelectedChapter(null); }}><RollingLabel>Close</RollingLabel></button>
          </div>
        </Modal>
      )}
    </section>
  );
}
