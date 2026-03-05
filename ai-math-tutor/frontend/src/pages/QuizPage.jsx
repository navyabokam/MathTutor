import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import AppShell from "../components/AppShell";
import api from "../lib/api";
import { getStudent } from "../lib/auth";

const topics = ["Fractions", "Algebra", "Geometry", "Trigonometry", "Ratios"];

function QuizPage() {
  const navigate = useNavigate();
  const student = getStudent();
  const [topic, setTopic] = useState("Fractions");
  const [grade, setGrade] = useState(student?.grade || 6);
  const [quiz, setQuiz] = useState([]);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const allAnswered = useMemo(() => quiz.length > 0 && quiz.every((_, index) => answers[index]), [quiz, answers]);

  const review = useMemo(
    () =>
      quiz.map((item, index) => {
        const selected = (answers[index] || "").trim();
        const correct = (item.answer || "").trim();
        return {
          ...item,
          index,
          selected,
          correct,
          isCorrect: selected === correct,
        };
      }),
    [quiz, answers],
  );

  async function generateQuiz() {
    setIsLoading(true);
    setResult(null);
    try {
      const { data } = await api.post("/api/quiz/generate", {
        student_id: student.student_id,
        topic,
        grade_level: grade,
        number_of_questions: 5,
      });
      setQuiz(data.questions || []);
      setAnswers({});
    } finally {
      setIsLoading(false);
    }
  }

  async function submitQuiz() {
    let score = 0;
    const attemptDetails = quiz.map((item, index) => {
      const selectedAnswer = (answers[index] || "").trim();
      const correctAnswer = (item.answer || "").trim();
      const isCorrect = selectedAnswer === correctAnswer;

      if (isCorrect) {
        score += 1;
      }

      return {
        question: item.question,
        options: item.options || [],
        selected_answer: selectedAnswer,
        correct_answer: correctAnswer,
        is_correct: isCorrect,
      };
    });

    const { data } = await api.post("/api/quiz/submit", {
      student_id: student.student_id,
      topic,
      score,
      total: quiz.length,
      attempt_details: attemptDetails,
    });

    setResult(data);
  }

  function askMathBuddy(item) {
    const prompt = `I got this ${topic} quiz question wrong. Question: ${item.question}. My answer: ${item.selected || "No answer"}. Correct answer: ${item.correct}. Please explain step-by-step in a simple way and give one similar practice question.`;
    navigate(`/chat?ask=${encodeURIComponent(prompt)}`);
  }

  return (
    <AppShell>
      <div className="quiz-stack">
        <section className="card">
          <h2 className="section-title">📝 Interactive Quiz</h2>
          <div className="control-grid">
            <select className="ed-input" value={topic} onChange={(e) => setTopic(e.target.value)}>
              {topics.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>

            <select className="ed-input" value={grade} onChange={(e) => setGrade(Number(e.target.value))}>
              {[6, 7, 8, 9, 10].map((item) => (
                <option key={item} value={item}>
                  Grade {item}
                </option>
              ))}
            </select>

            <button className="btn btn-primary" onClick={generateQuiz}>
              {isLoading ? "Generating..." : "Generate Quiz"}
            </button>
          </div>
        </section>

        {quiz.length > 0 && (
          <section className="card quiz-stack">
            {quiz.map((item, index) => (
              <div key={index} className="question-card">
                <h3 className="font-semibold text-slate-800">
                  Q{index + 1}. {item.question}
                </h3>
                <div className="question-options">
                  {(item.options || []).map((option, optIndex) => (
                    <label
                      key={optIndex}
                      className={`option-item ${
                        result
                          ? option === (item.answer || "")
                            ? "option-correct"
                            : answers[index] === option
                              ? "option-wrong"
                              : ""
                          : ""
                      }`}
                    >
                      <input
                        type="radio"
                        name={`q-${index}`}
                        value={option}
                        checked={answers[index] === option}
                        disabled={Boolean(result)}
                        onChange={(e) =>
                          setAnswers((prev) => ({
                            ...prev,
                            [index]: e.target.value,
                          }))
                        }
                      />
                      <span>{option}</span>
                      {result && option === (item.answer || "") && <span className="option-tag option-tag-correct">Correct</span>}
                      {result && answers[index] === option && option !== (item.answer || "") && (
                        <span className="option-tag option-tag-wrong">Your choice</span>
                      )}
                    </label>
                  ))}
                </div>

                {result && review[index] && !review[index].isCorrect && (
                  <div className="wrong-review">
                    <p className="wrong-review-text">
                      ❌ Your answer: <strong>{review[index].selected || "No answer"}</strong>
                    </p>
                    <p className="wrong-review-text">
                      ✅ Correct answer: <strong>{review[index].correct}</strong>
                    </p>
                    <button
                      type="button"
                      className="btn btn-outline btn-small"
                      onClick={() => askMathBuddy(review[index])}
                    >
                      Ask MathBuddy for this question
                    </button>
                  </div>
                )}
              </div>
            ))}

            <button
              className="btn btn-secondary"
              disabled={!allAnswered}
              onClick={submitQuiz}
            >
              Submit Quiz
            </button>
          </section>
        )}

        {result && (
          <section className="card">
            <h2 className="section-title">📌 Quiz Result</h2>
            <p className="mt-2 text-slate-700">Score: {result.score}/{result.total}</p>
            <p className="text-slate-700">Accuracy: {result.accuracy_percentage}%</p>
            <p className="result-feedback">{result.feedback}</p>
            <div className="result-chips">
              <span className="chip-success">✅ Correct areas improving</span>
              <span className="chip-error">📌 Practice weak areas</span>
            </div>
          </section>
        )}
      </div>
    </AppShell>
  );
}

export default QuizPage;
