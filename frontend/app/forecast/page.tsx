"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { Cpu, Check, TrendingUp, TrendingDown, Play, Download, Sparkles, RefreshCw, ImageOff } from "lucide-react";
import "./forecast.css";

const API = "http://localhost:8000/api";
const CATEGORIES = ["Face Wash", "Moisturizers", "Serums", "Sunscreens", "Cleansers", "Toners", "Face Masks"];
const STAGES = [
  "Analyzing historical data",
  "Engineering time-series features",
  "Training Prophet · Holt-Winters · XGBoost",
  "Comparing MAE / RMSE / MAPE",
  "Selecting best model",
  "Rendering five visual views",
];
const VIEWS = [
  { kind: "line", title: "Line chart", note: "History flowing into the winning model's prediction", wide: true },
  { kind: "bar", title: "Bar chart", note: "Weekly volume — actual weeks vs forecast weeks" },
  { kind: "donut", title: "Pie / donut chart", note: "Which weekdays carry the demand" },
  { kind: "heatmap", title: "Seaborn heatmap", note: "Month × weekday intensity of demand" },
  { kind: "area", title: "Area chart", note: "Cumulative units building across the horizon" },
];

function ChartCard({ kind, title, note, wide, category, horizon, runId, delay }: {
  kind: string; title: string; note: string; wide?: boolean;
  category: string; horizon: number; runId: number; delay: number;
}) {
  const [nonce, setNonce] = useState(0);
  const [status, setStatus] = useState<"loading" | "ok" | "err">("loading");
  const src = `${API}/visuals/forecast/${kind}?category=${encodeURIComponent(category)}&horizon=${horizon}&v=${runId}-${nonce}`;

  const download = async () => {
    const r = await fetch(src);
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `retailpulse_${kind}_${category.replace(/\s+/g, "_")}.png`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <figure className={`fc-card fc-fig${wide ? " wide" : ""}`} style={{ animationDelay: `${delay}s` }}>
      <div className="fc-imgwrap">
        {status === "loading" && <div className="fc-skel" />}
        {status === "err" ? (
          <div className="fc-err">
            <ImageOff size={24} />
            Chart engine not reachable — restart the backend after adding the visuals router.
            <button className="fc-btn fc-btn-p" style={{ padding: "8px 14px", fontSize: 12 }}
              onClick={() => { setStatus("loading"); setNonce(n => n + 1); }}>
              <RefreshCw size={13} /> Retry
            </button>
          </div>
        ) : (
          <img key={src} src={src} alt={title}
            onLoad={() => setStatus("ok")} onError={() => setStatus("err")} />
        )}
      </div>
      <figcaption className="fc-cap">
        <div>
          <div className="fc-cap-t">{title}</div>
          <div className="fc-cap-n">{note}</div>
        </div>
        <button className="fc-dl" onClick={download} disabled={status !== "ok"}>
          <Download size={13} /> PNG
        </button>
      </figcaption>
    </figure>
  );
}

export default function ForecastPage() {
  const [category, setCategory] = useState("Serums");
  const [horizon, setHorizon] = useState(30);
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [stage, setStage] = useState(-1);
  const [runId, setRunId] = useState(0);
  const started = useRef(false);

  const run = async () => {
    setLoading(true); setError(null); setData(null);
    for (let i = 0; i < STAGES.length; i++) {
      setStage(i);
      await new Promise(r => setTimeout(r, 500));
    }
    try {
      const res = await fetch(`${API}/visuals/forecast-data?category=${encodeURIComponent(category)}&horizon=${horizon}`);
      if (!res.ok) throw new Error(await res.text());
      setData(await res.json());
      setRunId(r => r + 1);
    } catch {
      setError("Cannot reach the forecast engine. Make sure uvicorn is running on port 8000 and the visuals router is registered in main.py.");
    }
    setLoading(false); setStage(-1);
  };

  useEffect(() => {
    if (started.current) return;
    started.current = true;
    run();
  }, []);

  const rising = data ? data.total_forecast / horizon > data.historical_avg : false;
  const bestMape = data?.model_metrics?.[data.best_model]?.MAPE;

  return (
    <div className="fc-wrap">
      <header className="fc-bar">
        <Link href="/" className="fc-brand">
          <span className="fc-mark"><Sparkles size={14} /></span>
          Retail<em>Pulse</em>
        </Link>
        <nav className="fc-links">
          <Link href="/command">Overview</Link>
          <Link href="/forecast" className="on">Forecast</Link>
          <Link href="/alerts">Alerts</Link>
          <Link href="/insights">Insights</Link>
          <Link href="/analytics">Analytics</Link>
        </nav>
      </header>

      <main className="fc-page">
        <div className="fc-head">
          <div className="fc-eyebrow">Prediction engine</div>
          <h1 className="fc-title">Demand Forecast</h1>
          <p className="fc-sub">
            Three models compete on a hidden test window; the lowest MAPE wins.
            The winning forecast is then rendered five ways with matplotlib + seaborn.
          </p>
        </div>

        <div className="fc-card fc-controls">
          <div className="fc-field">
            <label>Category</label>
            <select className="fc-select" value={category} onChange={e => setCategory(e.target.value)}>
              {CATEGORIES.map(c => <option key={c}>{c}</option>)}
            </select>
          </div>
          <div className="fc-field">
            <label>Forecast period</label>
            <select className="fc-select" value={horizon} onChange={e => setHorizon(Number(e.target.value))}>
              <option value={7}>7 days</option>
              <option value={14}>14 days</option>
              <option value={30}>30 days</option>
              <option value={60}>60 days</option>
            </select>
          </div>
          <button className="fc-btn fc-btn-p" onClick={run} disabled={loading}>
            <Play size={15} /> {loading ? "Analyzing…" : "Run forecast"}
          </button>
        </div>

        {loading && (
          <div className="fc-card fc-stage">
            <div className="fc-stage-head"><span className="fc-spin" /><Cpu size={15} /> AI ENGINE RUNNING</div>
            <div className="fc-stages">
              {STAGES.map((s, i) => (
                <div key={s} className={`fc-st${i < stage ? " done" : i === stage ? " now" : ""}`}>
                  <span className="fc-dot">{i < stage && <Check size={11} />}</span>{s}
                </div>
              ))}
            </div>
          </div>
        )}

        {error && !loading && (
          <div className="fc-card fc-error">
            <p>{error}</p>
            <button className="fc-btn fc-btn-p" onClick={run}><RefreshCw size={14} /> Retry</button>
          </div>
        )}

        {data && !loading && (
          <>
            <div className="fc-trio">
              <div className="fc-card fc-stat v">
                <div className="fc-stat-l">Best model</div>
                <div className="fc-stat-v" style={{ color: "#5636A8" }}>{data.best_model}</div>
                <div className="fc-stat-f">MAPE {bestMape != null ? `${bestMape}%` : "—"} on hidden test window</div>
              </div>
              <div className="fc-card fc-stat t" style={{ animationDelay: ".08s" }}>
                <div className="fc-stat-l">{horizon}-day forecast</div>
                <div className="fc-stat-v" style={{ color: "#0E7490" }}>
                  {Math.round(data.total_forecast).toLocaleString("en-IN")}
                </div>
                <div className="fc-stat-f">units predicted for {category}</div>
              </div>
              <div className={`fc-card fc-stat ${rising ? "g" : "r"}`} style={{ animationDelay: ".16s" }}>
                <div className="fc-stat-l">Demand trend</div>
                <div className="fc-stat-v" style={{ color: rising ? "#15803D" : "#E11D48" }}>
                  {rising ? <TrendingUp size={26} /> : <TrendingDown size={26} />}
                  {rising ? "Higher" : "Lower"}
                </div>
                <div className="fc-stat-f">vs historical avg of {data.historical_avg}/day</div>
              </div>
            </div>

            <div className="fc-sec">
              <h2>Five views of the same forecast</h2>
              <span>rendered live by matplotlib + seaborn · every view downloadable</span>
            </div>
            <div className="fc-grid">
              {VIEWS.map((v, i) => (
                <ChartCard key={v.kind} kind={v.kind} title={v.title} note={v.note} wide={v.wide}
                  category={category} horizon={horizon} runId={runId} delay={i * 0.06} />
              ))}
            </div>

            <div className="fc-sec">
              <h2>Model Lab</h2>
              <span>lower error = better</span>
            </div>
            <div className="fc-card">
              <div className="fc-models">
                {Object.entries(data.model_metrics).map(([name, m]: any) => {
                  if (!m) return (
                    <div key={name} className="fc-model skip">
                      <h3>{name}</h3>
                      <div style={{ fontSize: 13, color: "#5F6B7A", fontWeight: 600 }}>
                        No metrics — model skipped for this series.
                      </div>
                    </div>
                  );
                  return (
                    <div key={name} className={`fc-model${name === data.best_model ? " best" : ""}`}>
                      <h3>{name}</h3>
                      <div className="fc-mrow"><span>MAE</span><span>{m.MAE}</span></div>
                      <div className="fc-mrow"><span>RMSE</span><span>{m.RMSE}</span></div>
                      <div className="fc-mrow"><span>MAPE</span><span style={{ color: "#0E7490" }}>{m.MAPE}%</span></div>
                      {name === data.best_model && (
                        <span className="fc-best"><Check size={13} /> BEST MODEL SELECTED</span>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          </>
        )}

        <p className="fc-note">RetailPulse · Prophet × Holt-Winters × XGBoost · visuals rendered server-side in the Butter &amp; Slate palette</p>
      </main>
    </div>
  );
}