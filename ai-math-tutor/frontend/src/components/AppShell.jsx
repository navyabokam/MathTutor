import { Link, useLocation, useNavigate } from "react-router-dom";
import { clearStudent, getStudent } from "../lib/auth";

const navItems = [
  { to: "/dashboard", label: "📘 Learning" },
  { to: "/chat", label: "🤖 Tutor" },
  { to: "/trig-lab", label: "📐 Trig Lab" },
  { to: "/quiz", label: "📝 Quiz" },
  { to: "/progress", label: "📊 Progress" },
];

function AppShell({ children }) {
  const location = useLocation();
  const navigate = useNavigate();
  const student = getStudent();

  return (
    <div className="ed-shell shell-root">
      <div className="blob-layer">
        <div className="blob one" />
        <div className="blob two" />
        <div className="blob three" />
      </div>
      <header className="shell-header">
        <div className="app-container shell-header-row">
          <div>
            <h1 className="shell-brand">AI Math Tutor</h1>
            <p className="shell-sub">CBSE Classes 6-10</p>
          </div>
          <div className="shell-student">
            <div className="shell-student-name">{student?.name}</div>
            <div className="shell-student-grade">Grade {student?.grade}</div>
          </div>
        </div>
        <nav className="app-container shell-nav">
          {navItems.map((item) => {
            const active = location.pathname === item.to;
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`shell-link ${active ? "active" : "inactive"}`}
              >
                {item.label}
              </Link>
            );
          })}
          <button
            type="button"
            className="btn btn-primary shell-logout"
            onClick={() => {
              clearStudent();
              navigate("/login");
            }}
          >
            Logout
          </button>
        </nav>
      </header>

      <main className="shell-main">{children}</main>
    </div>
  );
}

export default AppShell;
