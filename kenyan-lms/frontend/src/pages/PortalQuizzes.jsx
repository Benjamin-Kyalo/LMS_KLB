import { useState } from "react";
import PortalList from "../components/PortalList";
import QuizPlayer from "./QuizPlayer";
import { useAuth } from "../context/AuthContext";
import { isLearner } from "../utilities/roles";

export default function PortalQuizzes() {
  const { user } = useAuth();
  const [selectedQuizId, setSelectedQuizId] = useState(null);
  const learner = isLearner(user);

  return (
    <section className="stack">
      <PortalList
        title="Quizzes"
        overline="Assessment"
        endpoint="/assessments/quizzes/"
        columns={[
          { key: "title", label: "Quiz" },
          { key: "question_count", label: "Questions" },
          { key: "time_limit_minutes", label: "Minutes" },
          { key: "is_published", label: "Published", render: (r) => (r.is_published ? "Yes" : "No") },
        ]}
        emptyHint="No quizzes have been published yet. When a teacher publishes a quiz, it will appear here."
        actionLabel={learner ? "Start quiz" : null}
        onAction={learner ? (row) => setSelectedQuizId(row.id) : null}
      />

      {selectedQuizId ? (
        <div className="card" style={{ padding: "1rem" }}>
          <QuizPlayer quizId={selectedQuizId} onClose={() => setSelectedQuizId(null)} />
        </div>
      ) : null}
    </section>
  );
}
