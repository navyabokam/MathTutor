import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../lib/api";
import { saveStudent } from "../lib/auth";

function LoginPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState({ student_id: "", password: "" });
  const [error, setError] = useState("");

  const onSubmit = async (event) => {
    event.preventDefault();
    setError("");

    try {
      const { data } = await api.post("/login", form);
      if (!data.success) {
        setError(data.message || "Login failed.");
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
        <p className="auth-subtext">Login to continue your fun math journey.</p>

        <div className="form-grid">
          <input
            className="input"
            placeholder="Student ID"
            value={form.student_id}
            onChange={(e) => setForm((prev) => ({ ...prev, student_id: e.target.value }))}
          />
          <input
            className="input"
            type="password"
            placeholder="Password"
            value={form.password}
            onChange={(e) => setForm((prev) => ({ ...prev, password: e.target.value }))}
          />
        </div>

        {error && <p className="error-text">{error}</p>}

        <button className="btn btn-primary btn-block">
          Login
        </button>

        <p className="muted-link link-row">
          New student? <Link to="/register">Register</Link>
        </p>
        <p className="muted-link link-row-small">
          <Link to="/">← Back to Home</Link>
        </p>
      </form>
    </div>
  );
}

export default LoginPage;
