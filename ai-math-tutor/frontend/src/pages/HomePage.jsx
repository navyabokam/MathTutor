import { Link } from "react-router-dom";

function HomePage() {
  return (
    <div className="page-bg">
      <header className="sticky-nav navbar">
        <div className="app-container navbar-inner">
          <Link to="/" className="brand">
            MathBuddy
          </Link>
          <div className="nav-actions">
            <Link to="/login" className="btn btn-outline">
              Login
            </Link>
            <Link to="/register" className="btn btn-secondary">
              Register
            </Link>
          </div>
        </div>
      </header>

      <main className="page-section">
        <div className="app-container">
          <section className="hero">
            <div>
              <h1 className="hero-title">Learn Math with AI</h1>
              <p className="hero-subtitle">
                Step-by-step explanations, quizzes and progress tracking for CBSE students.
              </p>
              <div className="hero-actions">
                <Link to="/register" className="btn btn-primary">
                  Start Learning
                </Link>
                <Link to="/login" className="btn btn-outline">
                  Try Demo
                </Link>
              </div>
            </div>

            <div>
              <img
                className="hero-illustration"
                src="https://images.unsplash.com/photo-1588072432836-e10032774350?auto=format&fit=crop&w=900&q=80"
                alt="Student studying math"
              />
            </div>
          </section>
        </div>
      </main>
    </div>
  );
}

export default HomePage;
