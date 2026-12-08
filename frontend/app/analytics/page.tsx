"use client";
import { useState } from "react";
import Link from "next/link";
import { Download, RefreshCw, ImageOff, Sparkles, BarChart3 } from "lucide-react";
import "./analytics.css";

const FIGS = [
  { file: "presentation_sheet.png", title: "Presentation sheet", note: "One-slide summary — drop straight into your PPT", wide: true },
  { file: "demand_trend.png", title: "Daily demand", note: "90-day units with 7-day smoothing" },
  { file: "forecast.png", title: "History → prediction", note: "Serums · winning model overlay" },
  { file: "model_lab.png", title: "Model Lab", note: "MAPE on the hidden test window" },
  { file: "top_products.png", title: "Top products", note: "Revenue leaders, direct-labelled" },
  { file: "risk_map.png", title: "Inventory risk map", note: "Forecast demand vs baseline change" },
  { file: "monthly.png", title: "Monthly volume", note: "Seasonality at a glance" },
];

export default function AnalyticsPage() {
  const [bust, setBust] = useState(0);
  const [failed, setFailed] = useState<Record<string, boolean>>({});
  const miss = (f: string) => setFailed((s) => ({ ...s, [f]: true }));
  const refresh = () => { setFailed({}); setBust(Date.now()); };
  const allMissing = FIGS.every((f) => failed[f.file]);
  const src = (f: string) => `/charts/${f}${bust ? `?v=${bust}` : ""}`;

  return (
    <div className="an-wrap">
      <header className="an-bar">
        <Link href="/" className="an-brand">
          <span className="an-mark"><Sparkles size={14} /></span>
          Retail<em>Pulse</em>
        </Link>
        <nav className="an-links">
          <Link href="/command">Overview</Link>
          <Link href="/forecast">Forecast</Link>
          <Link href="/alerts">Alerts</Link>
          <Link href="/insights">Insights</Link>
          <Link href="/analytics" className="on">Analytics</Link>
        </nav>
      </header>

      <main className="an-page">
        <div className="an-head">
          <div>
            <div className="an-eyebrow">Matplotlib × Seaborn</div>
            <h1 className="an-title">Presentation Analytics</h1>
            <p className="an-sub">
              Publication-grade charts rendered server-side from your live database.
              Every image below is downloadable and slide-ready.
            </p>
          </div>
          <button className="an-btn an-btn-p" onClick={refresh}>
            <RefreshCw size={15} /> Reload charts
          </button>
        </div>

        <div className="an-cmd">
          Regenerate after new data:
          <code>venv\Scripts\activate</code> → <code>python make_charts.py</code>
          (backend must be running)
        </div>

        {allMissing ? (
          <div className="an-empty">
            <ImageOff size={34} color="#8A94A0" />
            <h2>No charts generated yet</h2>
            <p>Run the chart engine once — it reads your live API and writes every PNG automatically.</p>
            <code style={{ background: "#F4EFE2", border: "1px solid #E4DCC6", borderRadius: 8, padding: "8px 14px", fontFamily: "Consolas,monospace", fontSize: 13, color: "#5636A8", fontWeight: 700 }}>
              cd backend · venv\Scripts\activate · python make_charts.py
            </code>
          </div>
        ) : (
          <div className="an-grid">
            {FIGS.map((f, i) => (
              <figure key={f.file} className={`an-fig${f.wide ? " wide" : ""}`} style={{ animationDelay: `${i * 0.06}s`, margin: 0 }}>
                {failed[f.file] ? (
                  <div className="an-miss">
                    <ImageOff size={26} />
                    Missing — run <code>python make_charts.py</code> then reload.
                  </div>
                ) : (
                  <img src={src(f.file)} alt={f.title} onError={() => miss(f.file)} />
                )}
                <figcaption className="an-cap">
                  <div>
                    <div className="an-cap-t">{f.title}</div>
                    <div className="an-cap-n">{f.note}</div>
                  </div>
                  {!failed[f.file] && (
                    <a className="an-dl" href={src(f.file)} download={f.file}>
                      <Download size={13} /> PNG
                    </a>
                  )}
                </figcaption>
              </figure>
            ))}
          </div>
        )}

        <p className="an-note">
          <BarChart3 size={12} style={{ verticalAlign: -2 }} /> Rendered with matplotlib + seaborn in the RetailPulse Butter &amp; Slate palette
        </p>
      </main>
    </div>
  );
}