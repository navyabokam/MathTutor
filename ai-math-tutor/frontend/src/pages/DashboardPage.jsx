import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import AppShell from "../components/AppShell";
import api from "../lib/api";
import { getStudent } from "../lib/auth";

function DashboardPage() {
  const student = getStudent();
  const [average, setAverage] = useState(0);

  useEffect(() => {
    async function loadSummary() {
      try {
        const { data } = await api.get(`/api/students/${student.student_id}/progress`);
        setAverage(data.average_percentage || 0);
      } catch {
        setAverage(0);
      }
    }

    if (student?.student_id) {
      loadSummary();
    }
  }, [student?.student_id]);

  return (
    <AppShell>
      <div className="dashboard-stack">
        <section className="welcome-banner">
          <h2 className="text-2xl font-bold">Welcome, {student?.name}! 👋</h2>
          <p>
            Keep learning every day. Your current average quiz score is
            <span className="ml-1 font-bold text-white">{average}%</span>.
          </p>
        </section>

        <section className="feature-grid">
          <Link to="/chat" className="card feature-card">
            <div className="text-2xl">🤖</div>
            <h3>Ask AI Tutor</h3>
            <p>Get concept explanations and step-by-step math help.</p>
          </Link>

          <Link to="/quiz" className="card feature-card">
            <div className="text-2xl">📝</div>
            <h3>Take Quiz</h3>
            <p>Practice Fractions, Algebra, Geometry and more.</p>
          </Link>

          <Link to="/progress" className="card feature-card">
            <div className="text-2xl">📊</div>
            <h3>View Progress</h3>
            <p>Track topic-wise performance with visual charts.</p>
          </Link>
        </section>
      </div>
    </AppShell>
  );
}

export default DashboardPage;
