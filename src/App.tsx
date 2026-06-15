import {
  Activity,
  Building2,
  Check,
  Clock,
  Database,
  ExternalLink,
  Filter,
  RefreshCw,
  Search,
  Send,
  Target,
  Users,
  X
} from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import {
  fetchActivation,
  fetchCompanies,
  fetchCompany,
  fetchLatestRun,
  postFeedback,
  refreshPipeline
} from "./api";
import type { ActivationItem, Company, CompanyDetail, PipelineRun } from "./types";

type FeedbackAction = "accepted" | "rejected" | "snoozed" | "note";

const scoreKeys = [
  ["fit_score", "Fit"],
  ["momentum_score", "Momentum"],
  ["timing_score", "Timing"],
  ["relationship_score", "Relationship"],
  ["data_confidence", "Confidence"]
] as const;

function App() {
  const [companies, setCompanies] = useState<Company[]>([]);
  const [activation, setActivation] = useState<ActivationItem[]>([]);
  const [run, setRun] = useState<PipelineRun | null>(null);
  const [selectedId, setSelectedId] = useState<string>("");
  const [selected, setSelected] = useState<CompanyDetail | null>(null);
  const [search, setSearch] = useState("");
  const [niche, setNiche] = useState("");
  const [minScore, setMinScore] = useState(60);
  const [note, setNote] = useState("");
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const loadShell = async () => {
    setError("");
    const [companyRows, activationRows, latestRun] = await Promise.all([
      fetchCompanies({ search, niche, minScore }),
      fetchActivation(),
      fetchLatestRun()
    ]);
    setCompanies(companyRows);
    setActivation(activationRows);
    setRun(latestRun);
    if (!selectedId && companyRows[0]) {
      setSelectedId(companyRows[0].id);
    }
  };

  useEffect(() => {
    setLoading(true);
    loadShell()
      .catch((err: Error) => setError(err.message))
      .finally(() => setLoading(false));
  }, [search, niche, minScore]);

  useEffect(() => {
    if (!selectedId) return;
    setDetailLoading(true);
    fetchCompany(selectedId)
      .then(setSelected)
      .catch((err: Error) => setError(err.message))
      .finally(() => setDetailLoading(false));
  }, [selectedId]);

  const niches = useMemo(
    () => Array.from(new Set(companies.map((company) => company.sub_niche))).sort(),
    [companies]
  );

  const handleRefresh = async () => {
    setRefreshing(true);
    setError("");
    try {
      const result = await refreshPipeline();
      setRun(result.latest_run);
      await loadShell();
    } catch (err) {
      setError((err as Error).message);
    } finally {
      setRefreshing(false);
    }
  };

  const handleFeedback = async (action: FeedbackAction) => {
    if (!selected) return;
    setError("");
    try {
      await postFeedback({
        company_id: selected.id,
        action,
        note,
        actor: "Telescope partner"
      });
      setNote("");
      const [detail, activationRows] = await Promise.all([fetchCompany(selected.id), fetchActivation()]);
      setSelected(detail);
      setActivation(activationRows);
    } catch (err) {
      setError((err as Error).message);
    }
  };

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand-lockup">
          <div className="brand-mark" aria-hidden="true">
            <Target size={22} />
          </div>
          <div>
            <h1>Telescope Construction GTM Engine</h1>
            <p>USA construction-tech sourcing cockpit</p>
          </div>
        </div>
        <button className="icon-button primary" onClick={handleRefresh} title="Refresh pipeline">
          <RefreshCw size={18} className={refreshing ? "spin" : ""} />
          <span>Refresh</span>
        </button>
      </header>

      <section className="status-strip" aria-label="Pipeline status">
        <StatusPill icon={<Database size={17} />} label="Source" value={run?.source ?? "seed"} />
        <StatusPill icon={<Activity size={17} />} label="Run" value={run?.status ?? "pending"} />
        <StatusPill icon={<Building2 size={17} />} label="Companies" value={String(companies.length)} />
        <StatusPill icon={<Clock size={17} />} label="Updated" value={formatDate(run?.finished_at ?? run?.started_at)} />
      </section>

      {error ? <div className="error-band">{error}</div> : null}

      <main className="workspace">
        <aside className="list-pane">
          <div className="filters">
            <label className="search-box">
              <Search size={17} />
              <input
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search startups"
              />
            </label>
            <label className="select-box">
              <Filter size={17} />
              <select value={niche} onChange={(event) => setNiche(event.target.value)}>
                <option value="">All niches</option>
                {niches.map((item) => (
                  <option key={item} value={item}>
                    {titleCase(item)}
                  </option>
                ))}
              </select>
            </label>
            <label className="slider-box">
              <span>{minScore}+</span>
              <input
                type="range"
                min="0"
                max="95"
                step="5"
                value={minScore}
                onChange={(event) => setMinScore(Number(event.target.value))}
              />
            </label>
          </div>

          <div className="company-list">
            {loading ? (
              <div className="empty-state">Loading deal graph</div>
            ) : companies.length ? (
              companies.map((company) => (
                <button
                  className={`company-row ${selectedId === company.id ? "selected" : ""}`}
                  key={company.id}
                  onClick={() => setSelectedId(company.id)}
                >
                  <div className="row-main">
                    <span className="company-name">{company.name}</span>
                    <span className="muted">{titleCase(company.sub_niche)}</span>
                  </div>
                  <div className="row-score">
                    <ScoreRing score={company.priority_score} />
                  </div>
                  <div className="row-meta">
                    <span>{company.stage}</span>
                    <span>{company.employee_count ?? "-"} employees</span>
                    <span>{company.mutual_connections} mutuals</span>
                  </div>
                </button>
              ))
            ) : (
              <div className="empty-state">No companies match filters</div>
            )}
          </div>
        </aside>

        <section className="detail-pane">
          {detailLoading || !selected ? (
            <div className="empty-state tall">Loading company brief</div>
          ) : (
            <CompanyDetailView
              company={selected}
              note={note}
              setNote={setNote}
              onFeedback={handleFeedback}
            />
          )}
        </section>

        <aside className="activation-pane">
          <div className="pane-heading">
            <h2>Activation Queue</h2>
            <span>{activation.length}</span>
          </div>
          <div className="activation-list">
            {activation.map((item) => (
              <button
                key={item.id}
                className={`activation-row ${selectedId === item.company_id ? "selected" : ""}`}
                onClick={() => setSelectedId(item.company_id)}
              >
                <div>
                  <strong>{item.name}</strong>
                  <span>{item.assigned_partner}</span>
                </div>
                <ScoreBadge score={item.score} />
              </button>
            ))}
          </div>
        </aside>
      </main>
    </div>
  );
}

function CompanyDetailView({
  company,
  note,
  setNote,
  onFeedback
}: {
  company: CompanyDetail;
  note: string;
  setNote: (value: string) => void;
  onFeedback: (action: FeedbackAction) => void;
}) {
  return (
    <>
      <div className="detail-header">
        <div>
          <div className="eyebrow">{company.stage} / {titleCase(company.sub_niche)}</div>
          <h2>{company.name}</h2>
          <p>{company.description}</p>
        </div>
        <a className="icon-link" href={company.website_url} target="_blank" rel="noreferrer" title="Open company site">
          <ExternalLink size={18} />
          <span>{company.root_domain}</span>
        </a>
      </div>

      <section className="score-panel">
        <div className="score-hero">
          <ScoreRing score={company.priority_score} large />
          <div>
            <h3>{scoreLabel(company.priority_score)}</h3>
            <p>{company.buyer}</p>
          </div>
        </div>
        <div className="score-grid">
          {scoreKeys.map(([key, label]) => (
            <ScoreBar key={key} label={label} score={company[key]} />
          ))}
        </div>
      </section>

      <section className="split-grid">
        <div className="panel-section">
          <div className="section-heading">
            <Clock size={18} />
            <h3>Why Now</h3>
          </div>
          <ul className="clean-list">
            {company.why_now.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
          <div className="tag-row">
            {company.flags.map((flag) => (
              <span key={flag}>{flag}</span>
            ))}
          </div>
        </div>

        <div className="panel-section">
          <div className="section-heading">
            <Users size={18} />
            <h3>Founders</h3>
          </div>
          {company.founders.map((founder) => (
            <div className="founder-row" key={founder.id}>
              <strong>{founder.name}</strong>
              <span>{founder.title}</span>
              <p>{founder.background}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="panel-section">
        <div className="section-heading">
          <Activity size={18} />
          <h3>Signal Timeline</h3>
        </div>
        <div className="timeline">
          {company.signals.map((signal) => (
            <a
              className="timeline-row"
              key={signal.id}
              href={signal.evidence_url}
              target="_blank"
              rel="noreferrer"
            >
              <div className="date-chip">{formatShortDate(signal.signal_date)}</div>
              <div>
                <strong>{signal.title}</strong>
                <p>{signal.summary}</p>
              </div>
              <ScoreBadge score={signal.strength * 100} />
            </a>
          ))}
        </div>
      </section>

      <section className="panel-section">
        <div className="section-heading">
          <Send size={18} />
          <h3>Partner Brief</h3>
        </div>
        <p className="brief-text">{company.activation?.founder_brief ?? "Activation brief will appear after scoring."}</p>
        {company.activation ? (
          <div className="activation-status">
            <span>Status</span>
            <strong>{titleCase(company.activation.status)}</strong>
            <span>Owner</span>
            <strong>{company.activation.assigned_partner}</strong>
          </div>
        ) : null}
        <pre className="outreach-draft">{company.activation?.outreach_draft ?? ""}</pre>
        <div className="feedback-row">
          <textarea
            value={note}
            onChange={(event) => setNote(event.target.value)}
            placeholder="Partner note"
          />
          <div className="feedback-actions">
            <button className="icon-button success" onClick={() => onFeedback("accepted")} title="Accept">
              <Check size={18} />
            </button>
            <button className="icon-button warning" onClick={() => onFeedback("snoozed")} title="Snooze">
              <Clock size={18} />
            </button>
            <button className="icon-button danger" onClick={() => onFeedback("rejected")} title="Reject">
              <X size={18} />
            </button>
          </div>
        </div>
        {company.feedback.length ? (
          <div className="feedback-log">
            {company.feedback.map((item) => (
              <div key={item.id}>
                <strong>{titleCase(item.action)}</strong>
                <span>{item.actor}</span>
                <p>{item.note || "No note"}</p>
              </div>
            ))}
          </div>
        ) : null}
      </section>
    </>
  );
}

function StatusPill({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return (
    <div className="status-pill">
      {icon}
      <span>{label}</span>
      <strong>{value || "-"}</strong>
    </div>
  );
}

function ScoreRing({ score, large = false }: { score: number; large?: boolean }) {
  const normalized = Math.max(0, Math.min(100, score));
  return (
    <div
      className={`score-ring ${large ? "large" : ""}`}
      style={{ "--score": `${normalized * 3.6}deg` } as React.CSSProperties}
      aria-label={`Score ${Math.round(score)}`}
    >
      <span>{Math.round(score)}</span>
    </div>
  );
}

function ScoreBadge({ score }: { score: number }) {
  return <span className="score-badge">{Math.round(score)}</span>;
}

function ScoreBar({ label, score }: { label: string; score: number }) {
  return (
    <div className="score-bar">
      <div>
        <span>{label}</span>
        <strong>{Math.round(score)}</strong>
      </div>
      <progress value={score} max="100" />
    </div>
  );
}

function scoreLabel(score: number) {
  if (score >= 88) return "Partner-ready";
  if (score >= 80) return "Research now";
  if (score >= 70) return "Monitor closely";
  return "Backlog";
}

function titleCase(value: string) {
  return value.replace(/\b\w/g, (match) => match.toUpperCase());
}

function formatDate(value?: string) {
  if (!value) return "-";
  return new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", hour: "numeric" }).format(
    new Date(value)
  );
}

function formatShortDate(value: string) {
  return new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric" }).format(new Date(value));
}

export default App;
