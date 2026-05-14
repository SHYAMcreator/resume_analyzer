import { useEffect, useMemo, useState } from "react";
import { analyzeResume, loginUser, signupUser } from "./api";

const jobRoles = [
  "Software Engineer",
  "Data Scientist",
  "Product Manager",
  "DevOps Engineer",
  "UI/UX Designer",
  "Other",
];

function App() {
  const [activeView, setActiveView] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [user, setUser] = useState("");
  const [role, setRole] = useState(jobRoles[0]);
  const [customRole, setCustomRole] = useState("");
  const [resumeFile, setResumeFile] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem("resumeAnalyzerUser");
    if (token) {
      setUser(token);
      setActiveView("dashboard");
    }
  }, []);

  const selectedRole = useMemo(
    () => (role === "Other" ? customRole.trim() || "Professional Role" : role),
    [role, customRole],
  );

  const handleSignup = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      const response = await signupUser({ email, password });
      setMessage(response.message);
      setActiveView("login");
      setEmail("");
      setPassword("");
    } catch (error) {
      setMessage(error.message || "Signup failed.");
    }
  };

  const handleLogin = async (event) => {
    event.preventDefault();
    setMessage("");
    try {
      const response = await loginUser({ email, password });
      localStorage.setItem("resumeAnalyzerUser", response.token);
      setUser(response.token);
      setMessage("");
      setActiveView("dashboard");
      setEmail("");
      setPassword("");
    } catch (error) {
      setMessage(error.message || "Login failed.");
    }
  };

  const handleAnalyze = async (event) => {
    event.preventDefault();
    setMessage("");
    setResult(null);
    if (!resumeFile) {
      setMessage("Please upload a resume file before analyzing.");
      return;
    }
    setLoading(true);
    try {
      const response = await analyzeResume(resumeFile, selectedRole, user);
      setResult(response);
      setMessage("");
    } catch (error) {
      setMessage(error.message || "Analysis failed.");
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("resumeAnalyzerUser");
    setUser("");
    setActiveView("login");
    setResult(null);
    setMessage("");
  };

  if (activeView === "dashboard") {
    return (
      <div className="page-shell">
        <header className="topbar">
          <div>
            <h1>Resume Analyzer</h1>
            <p>Enterprise-style resume review and ATS readiness insights.</p>
          </div>
          <button className="button secondary" onClick={handleLogout}>
            Logout
          </button>
        </header>

        <main className="content-grid">
          <section className="panel card">
            <h2>Resume Upload</h2>
            <form onSubmit={handleAnalyze} className="form-grid">
              <label>
                Job role
                <select value={role} onChange={(event) => setRole(event.target.value)}>
                  {jobRoles.map((roleOption) => (
                    <option key={roleOption} value={roleOption}>
                      {roleOption}
                    </option>
                  ))}
                </select>
              </label>
              {role === "Other" && (
                <label>
                  Custom role
                  <input
                    type="text"
                    value={customRole}
                    placeholder="e.g. Cloud Security Engineer"
                    onChange={(event) => setCustomRole(event.target.value)}
                  />
                </label>
              )}
              <label>
                Resume file
                <input
                  type="file"
                  accept=".pdf,.docx,.txt"
                  onChange={(event) => setResumeFile(event.target.files[0] || null)}
                />
              </label>
              <button type="submit" className="button primary" disabled={loading}>
                {loading ? "Analyzing..." : "Analyze Resume"}
              </button>
              {message && <div className="status-message">{message}</div>}
            </form>
          </section>

          <section className="panel card results-panel">
            <h2>Analysis Results</h2>
            {result ? (
              <div className="result-grid">
                <div className="stat-card">
                  <span>ATS Score</span>
                  <strong>{result.score}</strong>
                </div>
                <div className="stat-card">
                  <span>Fit Rating</span>
                  <strong>{result.fitRating}</strong>
                </div>
                <div className="stat-card">
                  <span>Role Match</span>
                  <strong>{result.role}</strong>
                </div>
                <div className="stat-card">
                  <span>Match %</span>
                  <strong>{result.fitPercentage}%</strong>
                </div>

                <div className="analysis-block">
                  <h3>Summary</h3>
                  <p>{result.summary}</p>
                </div>
                <div className="analysis-block">
                  <h3>Suggested improvements</h3>
                  {result.suggestions.length ? (
                    <ul>
                      {result.suggestions.map((item, index) => (
                        <li key={index}>{item}</li>
                      ))}
                    </ul>
                  ) : (
                    <p>No suggestions. Your resume is looking good.</p>
                  )}
                </div>
                <div className="analysis-block">
                  <h3>Missing sections</h3>
                  {result.missingSections.length ? (
                    <p>{result.missingSections.join(", ")}</p>
                  ) : (
                    <p>All major resume sections are present.</p>
                  )}
                </div>
                <div className="analysis-block">
                  <h3>Matched keywords</h3>
                  {result.matchedKeywords.length ? (
                    <p>{result.matchedKeywords.join(", ")}</p>
                  ) : (
                    <p>No role-specific keywords detected yet.</p>
                  )}
                </div>
              </div>
            ) : (
              <p className="info-text">Upload a resume and choose a role to generate enterprise-level feedback.</p>
            )}
          </section>
        </main>
      </div>
    );
  }

  return (
    <div className="page-shell auth-shell">
      <div className="auth-card card">
        <h1>{activeView === "login" ? "Sign in" : "Create account"}</h1>
        <p>
          {activeView === "login"
            ? "Access your resume analyzer dashboard."
            : "Register your enterprise account to analyze resumes and get ATS guidance."}
        </p>
        <form onSubmit={activeView === "login" ? handleLogin : handleSignup} className="form-grid">
          <label>
            Email address
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              required
            />
          </label>
          <label>
            Password
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              required
              minLength={6}
            />
          </label>
          <button type="submit" className="button primary">
            {activeView === "login" ? "Login" : "Sign up"}
          </button>
          {message && <div className="status-message">{message}</div>}
        </form>

        <div className="switch-row">
          {activeView === "login" ? (
            <>
              <span>Need an account?</span>
              <button className="button link" onClick={() => setActiveView("signup")}>
                Sign up
              </button>
            </>
          ) : (
            <>
              <span>Already registered?</span>
              <button className="button link" onClick={() => setActiveView("login")}>
                Login
              </button>
            </>
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
