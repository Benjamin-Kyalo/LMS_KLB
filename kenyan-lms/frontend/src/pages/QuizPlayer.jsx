import { useMemo, useState } from "react";
import { useList } from "../hooks/useApi";
import { api } from "../services/api";
import { useAuth } from "../context/AuthContext";
import { useToast } from "../context/ToastContext";
import Loading from "../components/Loading";
import { readableError } from "../utilities/errorCopy";
import RollingLabel from "../components/RollingLabel";

/**
 * QuizPlayer - interactive quiz attempt with progress, answer selection,
 * review before submit, and result display.
 */
export default function QuizPlayer({ quizId, onClose }) {
  const { user } = useAuth();
  const { push } = useToast();
  const quizQuery = useList("/assessments/quizzes/");
  const quiz = useMemo(() => {
    const rows = quizQuery.data?.results || quizQuery.data || [];
    return rows.find((q) => String(q.id) === String(quizId));
  }, [quizQuery.data, quizId]);

  const [answers, setAnswers] = useState({});
  const [currentIndex, setCurrentIndex] = useState(0);
  const [status, setStatus] = useState("in_progress"); // in_progress | review | submitting | submitted
  const [result, setResult] = useState(null);

  const questions = quiz?.quiz_questions || [];
  const current = questions[currentIndex];
  const progress = questions.length > 0 ? ((currentIndex + 1) / questions.length) * 100 : 0;
  const answeredCount = Object.keys(answers).filter((k) => answers[k] && String(answers[k]).trim() !== "").length;

  async function submitAttempt() {
    setStatus("submitting");
    try {
      const learnerId = user?.learner_profile?.id;
      if (!learnerId) {
        push("Your account is not linked to a learner profile, so this quiz cannot be submitted.", "error");
        setStatus("in_progress");
        return;
      }
      const attempt = await api.post("/assessments/attempts/", {
        quiz: quizId,
        learner: learnerId,
        attempt_number: 1,
        status: "IN_PROGRESS",
      });
      const submission = await api.post("/assessments/attempts/submit/", {
        attempt: attempt.id,
        answers: Object.entries(answers).map(([question, answer]) => ({ question: Number(question), answer })),
      });
      setResult(submission);
      setStatus("submitted");
      push("Quiz submitted.", "success");
    } catch (err) {
      push(readableError(err), "error");
      setStatus("in_progress");
    }
  }

  function selectAnswer(questionId, value) {
    if (status !== "in_progress") return;
    setAnswers((prev) => ({ ...prev, [questionId]: value }));
  }

  function goNext() {
    if (currentIndex < questions.length - 1) setCurrentIndex((i) => i + 1);
  }
  function goPrev() {
    if (currentIndex > 0) setCurrentIndex((i) => i - 1);
  }

  if (quizQuery.loading) return <Loading label="Loading quiz" />;
  if (!quiz) return <div className="muted">Quiz not found.</div>;

  if (status === "submitted" && result) {
    const score = result.score ?? 0;
    const maxScore = result.max_score ?? quiz.total_marks ?? 0;
    const percentage = maxScore > 0 ? Math.round((score / maxScore) * 100) : 0;
    return (
      <div className="stack">
        <div className="card" style={{ padding: "1.25rem" }}>
          <p className="eyebrow">Quiz result</p>
          <h2>{quiz.title}</h2>
          <p>Score: <strong>{score} / {maxScore}</strong> ({percentage}%)</p>
          <p className="muted">Time limit: {quiz.time_limit_minutes} minutes</p>
          <ol>
            {(result.answers || []).map((ans) => {
              const question = questions.find((qq) => String(qq.question_id || qq.question) === String(ans.question)) || {};
              const correct = ans.is_correct === true || String(ans.is_correct) === "true";
              return (
                <li key={ans.question} style={{ marginBottom: "0.8rem", paddingBottom: "0.4rem", borderBottom: "1px solid var(--line)" }}>
                  <strong>{question.question_text || `Question ${ans.question}`}</strong>
                  <div className="muted">Your answer: {ans.answer || "-"}</div>
                  {!correct ? <div className="muted">Marked: {ans.marks_awarded ?? 0} mark(s)</div> : <div className="muted">Marked correct.</div>}
                </li>
              );
            })}
          </ol>
          <div className="dialog-actions">
            <button className="ghost" onClick={onClose}><RollingLabel>Close</RollingLabel></button>
          </div>
        </div>
      </div>
    );
  }

  if (status === "review") {
    return (
      <div className="stack">
        <div className="card" style={{ padding: "1.25rem" }}>
          <p className="eyebrow">Review your answers</p>
          <h2>{quiz.title}</h2>
          <p className="muted">You have answered {answeredCount} of {questions.length} questions.</p>
          <ol>
            {questions.map((qq, i) => {
              const qId = qq.question_id || qq.question;
              const val = answers[qId];
              return (
                <li key={qId} style={{ marginBottom: "0.6rem" }}>
                  <button className="link-button" type="button" onClick={() => { setCurrentIndex(i); setStatus("in_progress"); }}>
                    Question {i + 1}: {val ? "Answered" : "Not answered"}
                  </button>
                </li>
              );
            })}
          </ol>
          <div className="dialog-actions">
            <button className="ghost" onClick={() => setStatus("in_progress")}><RollingLabel>Back to quiz</RollingLabel></button>
            <button onClick={submitAttempt} disabled={status === "submitting"}><RollingLabel>{status === "submitting" ? "Submitting..." : "Submit quiz"}</RollingLabel></button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="stack">
      <div className="card" style={{ padding: "1.25rem" }}>
        <div style={{ display: "flex", justifyContent: "space-between", gap: "1rem", flexWrap: "wrap", alignItems: "flex-start" }}>
          <div>
            <p className="eyebrow">Quiz</p>
            <h2>{quiz.title}</h2>
            <p className="muted">{quiz.instructions || "Answer the questions below."}</p>
          </div>
          <button className="ghost" onClick={onClose}><RollingLabel>Exit</RollingLabel></button>
        </div>

        <div style={{ margin: "1rem 0" }}>
          <div style={{ display: "flex", justifyContent: "space-between", fontSize: "0.85rem", color: "var(--muted)" }}>
            <span>Question {questions.length ? currentIndex + 1 : 0} of {questions.length}</span>
            <span>{answeredCount} answered</span>
          </div>
          <div style={{ height: "8px", background: "#e6ecf5", borderRadius: "999px", overflow: "hidden", marginTop: "0.4rem" }}>
            <div style={{ width: `${progress}%`, height: "100%", background: "var(--ramp-700)", transition: "width 0.2s" }} />
          </div>
        </div>

        {current ? (
          <div className="stack" style={{ gap: "0.75rem" }}>
            <div>
              <p className="eyebrow">Question {currentIndex + 1}</p>
              <h3 style={{ marginTop: "0.25rem" }}>{current.question_text || current.text || `Question ${currentIndex + 1}`}</h3>
              {current.marks ? <p className="muted small">{current.marks} mark{current.marks === 1 ? "" : "s"}</p> : null}
            </div>

            {Array.isArray(current.options || current.choices) && (current.options || current.choices).length > 0 ? (
              <div className="stack" style={{ gap: "0.5rem" }}>
                {(current.options || current.choices || []).map((choice, idx) => {
                  const choiceValue = typeof choice === "string" ? choice : (choice.text || choice.value || String(idx));
                  const choiceId = typeof choice === "string" ? choice : (choice.id || choice.value || choiceValue);
                  const qId = current.question_id || current.question;
                  const selected = String(answers[qId] || "") === String(choiceId);
                  return (
                    <label key={idx} style={{ display: "flex", gap: "0.6rem", alignItems: "flex-start", padding: "0.75rem 0.9rem", border: "1px solid " + (selected ? "var(--ramp-700)" : "#d9e2ef"), borderRadius: "8px", background: selected ? "var(--ramp-100)" : "#fff", cursor: "pointer" }}>
                      <input
                        type="radio"
                        name={`q-${qId}`}
                        checked={selected}
                        onChange={() => selectAnswer(qId, choiceId)}
                        style={{ marginTop: "0.2rem" }}
                      />
                      <span>{choiceValue}</span>
                    </label>
                  );
                })}
              </div>
            ) : (
              <div className="field">
                <label htmlFor={`answer-${current.question_id || current.question}`}>Your answer</label>
                <textarea
                  id={`answer-${current.question_id || current.question}`}
                  rows={4}
                  value={answers[current.question_id || current.question] || ""}
                  onChange={(e) => selectAnswer(current.question_id || current.question, e.target.value)}
                  placeholder="Type your answer here."
                />
              </div>
            )}

            <div className="dialog-actions" style={{ justifyContent: "space-between" }}>
              <div>
                <button className="ghost" onClick={goPrev} disabled={currentIndex === 0}><RollingLabel>Previous</RollingLabel></button>
              </div>
              <div style={{ display: "flex", gap: "0.5rem" }}>
                {currentIndex < questions.length - 1 ? (
                  <button onClick={goNext}><RollingLabel>Next question</RollingLabel></button>
                ) : (
                  <button onClick={() => setStatus("review")}><RollingLabel>Review answers</RollingLabel></button>
                )}
              </div>
            </div>
          </div>
        ) : (
          <p className="muted">This quiz has no questions yet.</p>
        )}
      </div>
    </div>
  );
}



