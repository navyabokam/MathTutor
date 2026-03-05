import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../lib/api";
import { saveStudent } from "../lib/auth";

function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ student_id: "", name: "", password: "", grade: 6 });
  const [error, setError] = useState("");

  const onSubmit = async (event) => {
    event.preventDefault();
    setError("");

    try {
      const { data } = await api.post("/register", form);
      if (!data.success) {
        setError(data.message || "Registration failed.");
        return;
      }
      saveStudent(data.student);
      navigate("/dashboard");
    } catch {
      setError("Could not connect to backend.");
    }
  };

  return (
    <div className="page-bg center-screen">
      <form onSubmit={onSubmit} className="auth-card">
        <h2 className="auth-title">Welcome Back 👋</h2>
        <p className="auth-subtext">Create your account to start learning.</p>

        <div className="form-grid">
          <input
            className="input"
            placeholder="Student ID"
            value={form.student_id}
            onChange={(e) => setForm((prev) => ({ ...prev, student_id: e.target.value }))}
          />
          <input
            className="input"
            placeholder="Name"
            value={form.name}
            onChange={(e) => setForm((prev) => ({ ...prev, name: e.target.value }))}
          />
          <input
            className="input"
            type="password"
            placeholder="Password"
            value={form.password}
            onChange={(e) => setForm((prev) => ({ ...prev, password: e.target.value }))}
          />
          <select
            className="input"
            value={form.grade}
            onChange={(e) => setForm((prev) => ({ ...prev, grade: Number(e.target.value) }))}
          >
            {[6, 7, 8, 9, 10].map((grade) => (
              <option key={grade} value={grade}>
                Grade {grade}
              </option>
            ))}
          </select>
        </div>

        {error && <p className="error-text">{error}</p>}

        <button className="btn btn-primary btn-block">
          Register
        </button>

        <p className="muted-link link-row">
          Already have an account? <Link to="/login">Login</Link>
        </p>
        <p className="muted-link link-row-small">
          <Link to="/">← Back to Home</Link>
        </p>
      </form>
    </div>
  );
}

export default RegisterPage;
