import React, { useEffect, useState } from "react";
import "./App.css";
import { predictMessage, fetchDashboard, fetchHistory } from "./api";

function App() {
  const [message, setMessage] = useState("");
  const [result, setResult] = useState(null);
  const [dashboard, setDashboard] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [pageLoading, setPageLoading] = useState(true);
  const [error, setError] = useState("");

  const formatPercent = (value) => {
    if (value === null || value === undefined || Number.isNaN(Number(value))) {
      return "0.0";
    }
    return (Number(value) * 100).toFixed(1);
  };

  const resultIsScam = result?.label?.toLowerCase() === "scam";

  const loadData = async () => {
    try {
      setError("");
      const [dashboardData, historyData] = await Promise.all([
        fetchDashboard(),
        fetchHistory(),
      ]);
      setDashboard(dashboardData);
      setHistory(historyData);
    } catch (err) {
      setError(err.message || "Failed to load dashboard data.");
    } finally {
      setPageLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSubmit = async () => {
    if (!message.trim()) {
      setError("Please enter a message first.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      const data = await predictMessage(message);
      setResult(data);
      await loadData();
    } catch (err) {
      setError(err.message || "Could not analyze message.");
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setMessage("");
    setResult(null);
    setError("");
  };

  if (pageLoading) {
    return (
      <div className="app-shell">
        <main className="main-content full-width">
          <div className="hero">
            <h1>AI Scam Message Detection System</h1>
            <p>Loading dashboard...</p>
          </div>
        </main>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand">
          <span className="brand-icon">🛡️</span>
          <span className="brand-text">AI Scam Message Detection System</span>
        </div>

        <nav className="topnav">
          <a href="#dashboard" className="active">Dashboard</a>
          <a href="#history">History</a>
          <a href="#analytics">Analytics</a>
          <a href="#documentation">Documentation</a>
        </nav>

        <div className="top-actions">
          <button className="icon-btn" type="button">🔔</button>
          <button className="icon-btn" type="button">⚙️</button>
          <div className="avatar">A</div>
        </div>
      </header>

      <aside className="sidebar">
        <div className="sidebar-header">
          <p className="sidebar-title">Security Core</p>
          <p className="sidebar-subtitle">V 2.4.0</p>
        </div>

        <nav className="sidebar-nav">
          <a href="#dashboard" className="sidebar-link active">Overview</a>
          <a href="#history" className="sidebar-link">Recent Scans</a>
          <a href="#trusted" className="sidebar-link">Trusted Sources</a>
          <a href="#logs" className="sidebar-link">Security Logs</a>
          <a href="#health" className="sidebar-link">System Health</a>
        </nav>

        <button className="new-analysis-btn" type="button">
          + New Analysis
        </button>

        <div className="sidebar-footer">
          <a href="#help" className="sidebar-link small">Help Center</a>
          <a href="#logout" className="sidebar-link small">Logout</a>
        </div>
      </aside>

      <main className="main-content" id="dashboard">
        <section className="hero">
          <h1>Dashboard Overview</h1>
          <p>Detect suspicious messages using machine learning and explainable AI.</p>
        </section>

        {error && <div className="error-banner">{error}</div>}

        <section className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon blue">💬</div>
            <p className="stat-label">Total Messages</p>
            <p className="stat-value">{dashboard?.total_messages ?? 0}</p>
          </div>

          <div className="stat-card">
            <div className="stat-icon red">⚠️</div>
            <p className="stat-label">Total Scams</p>
            <p className="stat-value">{dashboard?.total_scams ?? 0}</p>
          </div>

          <div className="stat-card">
            <div className="stat-icon soft-blue">✅</div>
            <p className="stat-label">Total Not Scam</p>
            <p className="stat-value">{dashboard?.total_not_scams ?? 0}</p>
          </div>

          <div className="stat-card">
            <div className="stat-icon orange">📈</div>
            <p className="stat-label">Avg Confidence</p>
            <p className="stat-value">{formatPercent(dashboard?.average_confidence)}%</p>
          </div>
        </section>

        <section className="content-grid">
          <div className="left-column">
            <section className="panel">
              <div className="panel-header">
                <h2>Analyze New Message</h2>
              </div>

              <div className="analysis-box">
                <textarea
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Paste SMS, email, or chat message here..."
                  rows={10}
                />
                <div className="input-note">Supports SMS, Email, and Chat formats</div>
              </div>

              <div className="button-row">
                <button
                  className="primary-btn"
                  onClick={handleSubmit}
                  disabled={loading}
                  type="button"
                >
                  {loading ? "Analyzing..." : "Detect Message"}
                </button>
                <button className="secondary-btn" onClick={handleClear} type="button">
                  Clear
                </button>
              </div>
            </section>

            <section className={`panel result-panel ${result ? (resultIsScam ? "danger" : "safe") : ""}`}>
              <div className="result-top">
                <div>
                  <span className={`badge ${result ? (resultIsScam ? "badge-danger" : "badge-safe") : "badge-neutral"}`}>
                    {result ? (resultIsScam ? "SCAM DETECTED" : "NOT SCAM") : "AWAITING RESULT"}
                  </span>
                  <h3>Analysis Result</h3>
                </div>

                <div className="confidence-box">
                  <p className={resultIsScam ? "confidence danger-text" : "confidence safe-text"}>
                    {result ? `${formatPercent(result.confidence)}% Confidence` : "0.0% Confidence"}
                  </p>
                  <div className="confidence-bar">
                    <div
                      className={`confidence-fill ${resultIsScam ? "fill-danger" : "fill-safe"}`}
                      style={{ width: result ? `${Math.min(Number(result.confidence) * 100, 100)}%` : "0%" }}
                    />
                  </div>
                </div>
              </div>

              <div className="result-body">
                <h4>Explainable AI (XAI) Reasons</h4>

                {!result ? (
                  <p className="empty-state">
                    Submit a message to see the prediction label, confidence score, and explanation.
                  </p>
                ) : (
                  <ul className="reason-list">
                    {(result.reasons || []).map((reason, index) => (
                      <li key={index} className={resultIsScam ? "reason-item danger" : "reason-item safe"}>
                        <div>
                          <p className="reason-title">{reason}</p>
                        </div>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </section>
          </div>

          <div className="right-column" id="history">
            <section className="panel history-panel">
              <div className="history-header">
                <h2>Recent History</h2>
                <a href="#history">See All</a>
              </div>

              <div className="history-list">
                {history.length === 0 ? (
                  <p className="empty-state">No history yet.</p>
                ) : (
                  history.map((item) => {
                    const isScam = item.predicted_label?.toLowerCase() === "scam";
                    return (
                      <div className="history-item" key={item.prediction_id}>
                        <div className="history-item-top">
                          <span className={isScam ? "mini-badge danger" : "mini-badge safe"}>
                            {item.predicted_label?.toUpperCase()}
                          </span>
                        </div>

                        <p className="history-message">{item.message_text}</p>

                        <div className="history-item-bottom">
                          <span>{formatPercent(item.confidence_score)}% Confidence</span>
                        </div>

                        <p className="history-explanation">{item.explanation}</p>
                      </div>
                    );
                  })
                )}
              </div>

              <div className="protect-card">
                <h4>Stay Protected</h4>
                <p>
                  Our AI models are updated regularly with evolving scam patterns and threat signals.
                </p>
              </div>
            </section>
          </div>
        </section>
      </main>
    </div>
  );
}

export default App;