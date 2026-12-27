import { useEffect, useState } from "react";

type ApiStatus = "checking" | "online" | "unavailable";

export default function App() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>("checking");

  useEffect(() => {
    let active = true;
    fetch("/health")
      .then((response) => {
        if (!response.ok) throw new Error("API unavailable");
        return response.json();
      })
      .then(() => active && setApiStatus("online"))
      .catch(() => active && setApiStatus("unavailable"));
    return () => { active = false; };
  }, []);

  return (
    <main className="page-shell">
      <nav className="topbar">
        <a className="brand" href="/" aria-label="Family Finance Tracker home">
          <span className="brand-mark">F</span>
          <span>family<span className="brand-light">finance</span></span>
        </a>
        <span className="status-pill">
          <span className={`status-dot ${apiStatus}`} />
          API {apiStatus}
        </span>
      </nav>

      <section className="hero">
        <div className="eyebrow">PERSONAL FINANCE, WITH ROOM FOR FAMILY</div>
        <h1>Know where your money goes.<br /><span>Keep what matters private.</span></h1>
        <p className="hero-copy">
          A simple place to understand your finances, manage shared family
          expenses, and keep your personal workspace yours.
        </p>

        <div className="workspace-grid">
          <article className="workspace-card personal-card">
            <div className="card-icon">↗</div>
            <div className="card-label">YOUR SPACE</div>
            <h2>Personal</h2>
            <p>Your individual income, expenses and plans. Private by design.</p>
            <span className="card-foot">PRIVATE WORKSPACE <span>↗</span></span>
          </article>
          <article className="workspace-card family-card">
            <div className="card-icon">⌂</div>
            <div className="card-label">TOGETHER</div>
            <h2>Family</h2>
            <p>Shared expenses, household budgets and a clear family picture.</p>
            <span className="card-foot">SHARED WORKSPACE <span>↗</span></span>
          </article>
        </div>

        <div className="principles">
          <div><span>01</span> Private personal records</div>
          <div><span>02</span> Clear shared finances</div>
          <div><span>03</span> Free and open source</div>
        </div>
      </section>
      <footer>
        <span>Built for clarity, not complexity.</span>
        <span>Open source · No ads · No paid tiers</span>
      </footer>
    </main>
  );
}
