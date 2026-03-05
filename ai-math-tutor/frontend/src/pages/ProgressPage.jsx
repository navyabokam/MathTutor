import { useEffect, useMemo, useState } from "react";
import {
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
} from "chart.js";
import { Bar } from "react-chartjs-2";
import AppShell from "../components/AppShell";
import api from "../lib/api";
import { getStudent } from "../lib/auth";

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend);

function ProgressPage() {
  const student = getStudent();
  const [progress, setProgress] = useState({ average_percentage: 0, topic_performance: [] });
  const [openAttemptKey, setOpenAttemptKey] = useState("");

  useEffect(() => {
    async function loadProgress() {
      const { data } = await api.get(`/api/students/${student.student_id}/progress`);
      setProgress(data);
    }

    loadProgress();
  }, [student.student_id]);

  const chartData = useMemo(() => {
    const labels = (progress.topic_performance || []).map((item) => item.topic);
    const values = (progress.topic_performance || []).map((item) => item.percentage);

    return {
      labels,
      datasets: [
        {
          label: "Topic Accuracy %",
          data: values,
          backgroundColor: ["#4F8EF7", "#4CAF50", "#FFD93D", "#7B61FF", "#5f9df8"],
          borderRadius: 8,
        },
      ],
    };
  }, [progress.topic_performance]);

  return (
    <AppShell>
      <div className="progress-stack">
        <section className="card">
          <h2 className="section-title">📊 Progress Tracking</h2>
          <p className="mt-2 text-slate-600">Average score across quizzes: {progress.average_percentage}%</p>
        </section>

        <section className="card">
          <h3 className="mb-4 text-lg font-semibold text-slate-800">Topic-wise Performance</h3>
          {(progress.topic_performance || []).length === 0 ? (
            <p className="text-slate-500">Take a quiz to see your topic graph.</p>
          ) : (
            <Bar
              data={chartData}
              options={{
                responsive: true,
                plugins: {
                  legend: { display: false },
                },
                scales: {
                  y: { min: 0, max: 100 },
                },
              }}
            />
          )}
        </section>

        <section className="card">
          <h3 className="section-title">📚 All Quiz Attempts</h3>
          {(progress.attempts || []).length === 0 ? (
            <p className="text-slate-500">No quiz attempts yet.</p>
          ) : (
            <div className="attempts-list">
              {progress.attempts.map((attempt, index) => (
                <button
                  key={`${attempt.created_at}-${index}`}
                  type="button"
                  className="attempt-item attempt-item-button"
                  onClick={() => {
                    const key = `${attempt.created_at}-${index}`;
                    setOpenAttemptKey((prev) => (prev === key ? "" : key));
                  }}
                >
                  <div className="attempt-content">
                    <p className="attempt-topic">{attempt.topic}</p>
                    <p className="attempt-meta">
                      Score: {attempt.score}/{attempt.total} • Accuracy: {attempt.percentage}%
                    </p>

                    {(attempt.questions || []).length > 0 && (
                      <p className="attempt-toggle-text">
                        {openAttemptKey === `${attempt.created_at}-${index}`
                          ? "Hide Questions ▲"
                          : "View Questions ▼"}
                      </p>
                    )}

                    {(attempt.questions || []).length > 0 && openAttemptKey === `${attempt.created_at}-${index}` && (
                      <div className="attempt-questions">
                        <p className="attempt-questions-title">Questions</p>
                        <ul>
                          {attempt.questions.map((item, qIndex) => (
                            <li key={`${attempt.created_at}-${qIndex}`}>
                              <span>{item.question}</span>
                              <span className={item.is_correct ? "attempt-pill success" : "attempt-pill error"}>
                                {item.is_correct ? "Correct" : "Wrong"}
                              </span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                  <p className="attempt-time">{new Date(attempt.created_at).toLocaleString()}</p>
                </button>
              ))}
            </div>
          )}
        </section>
      </div>
    </AppShell>
  );
}

export default ProgressPage;
