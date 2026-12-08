"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { motion } from "framer-motion";
import { getAlerts } from "../../lib/api";
import { TrendingUp, TrendingDown, CheckCircle, Package, Search, Download } from "lucide-react";
import Link from "next/link";

const STATUS_CONFIG: any = {
  STOCKOUT_RISK: { color: "#ef4444", icon: Package, label: "STOCKOUT RISK" },
  HIGH: { color: "#ef4444", icon: TrendingUp, label: "HIGH DEMAND" },
  OVERSTOCK_RISK: { color: "#f97316", icon: Package, label: "OVERSTOCK" },
  DECLINING: { color: "#f97316", icon: TrendingDown, label: "DECLINING" },
  INCREASING: { color: "#eab308", icon: TrendingUp, label: "DEMAND RISING" },
  NORMAL: { color: "#22c55e", icon: CheckCircle, label: "STABLE" },
};
const SEVERITY: any = { STOCKOUT_RISK: 0, HIGH: 1, OVERSTOCK_RISK: 2, DECLINING: 3, INCREASING: 4, NORMAL: 5 };

export default function AlertsPage() {
  const [alerts, setAlerts] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("ALL");
  const [sort, setSort] = useState("severity");
  const hasFetched = useRef(false);

  const load = () => {
    setLoading(true);
    setError(null);
    getAlerts()
      .then((r) => setAlerts(r.data.alerts))
      .catch(() => setError("Cannot reach the backend. Start uvicorn on port 8000, then retry."))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    if (hasFetched.current) return;
    hasFetched.current = true;
    load();
  }, []);

  const counts = useMemo(() => {
    const c: any = { ALL: alerts.length };
    alerts.forEach((a) => { c[a.status] = (c[a.status] || 0) + 1; });
    return c;
  }, [alerts]);

  const visible = useMemo(() => {
    const list = alerts.filter(
      (a) =>
        (status === "ALL" || a.status === status) &&
        (a.product + " " + a.category).toLowerCase().includes(query.toLowerCase())
    );
    const by: any = {
      severity: (a: any, b: any) => (SEVERITY[a.status] ?? 9) - (SEVERITY[b.status] ?? 9) || b.change_pct - a.change_pct,
      change_desc: (a: any, b: any) => b.change_pct - a.change_pct,
      change_asc: (a: any, b: any) => a.change_pct - b.change_pct,
      forecast_desc: (a: any, b: any) => b.forecast_avg - a.forecast_avg,
      name: (a: any, b: any) => a.product.localeCompare(b.product),
    };
    return [...list].sort(by[sort] || by.severity);
  }, [alerts, query, status, sort]);

  const exportCsv = () => {
    const rows = [
      ["product", "category", "status", "change_pct", "forecast_avg_per_day"],
      ...visible.map((a) => [a.product, a.category, a.status, a.change_pct, a.forecast_avg]),
    ];
    const csv = rows.map((r) => r.map((v) => `"${String(v).replace(/"/g, '""')}"`).join(",")).join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "retailpulse_alerts.csv";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <main className="min-h-screen p-8 bg-bg text-white">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold mb-2 glow-text">DEMAND ALERTS</h1>
            <p className="text-gray-500">AI-detected demand signals & inventory risks</p>
          </div>
          <Link href="/command" className="px-4 py-2 glass rounded-lg text-sm hover:bg-violet/20 transition">
            ← Back to Command Center
          </Link>
        </div>

        <div className="glass rounded-2xl p-5 mb-6 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="relative md:col-span-1">
              <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
              <input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search product or category…"
                className="w-full bg-panel border border-violet/30 rounded-lg pl-9 pr-3 py-2 text-white placeholder:text-gray-500 focus:outline-none focus:border-violet"
              />
            </div>
            <select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              className="bg-panel border border-violet/30 rounded-lg px-3 py-2 text-white focus:outline-none focus:border-violet"
            >
              <option value="severity">Sort: Risk severity</option>
              <option value="change_desc">Sort: Biggest rise</option>
              <option value="change_asc">Sort: Biggest drop</option>
              <option value="forecast_desc">Sort: Highest forecast</option>
              <option value="name">Sort: Product A–Z</option>
            </select>
            <button
              onClick={exportCsv}
              disabled={visible.length === 0}
              className="flex items-center justify-center gap-2 bg-gradient-to-r from-violet to-cyan rounded-lg px-4 py-2 font-semibold text-black disabled:opacity-40 hover:scale-[1.02] transition-transform"
            >
              <Download className="w-4 h-4" /> EXPORT CSV
            </button>
          </div>

          <div className="flex flex-wrap gap-2">
            {["ALL", ...Object.keys(STATUS_CONFIG).filter((k) => counts[k])].map((k) => {
              const active = status === k;
              const label = k === "ALL" ? "ALL SIGNALS" : STATUS_CONFIG[k].label;
              return (
                <button
                  key={k}
                  onClick={() => setStatus(k)}
                  className="px-3 py-1.5 rounded-full text-xs font-semibold transition"
                  style={
                    active
                      ? { background: "#7C3AED", color: "#fff", border: "1px solid transparent" }
                      : { background: "transparent", color: "#C9CDD6", border: "1px solid rgba(255,255,255,0.15)" }
                  }
                >
                  {label} · {counts[k] || 0}
                </button>
              );
            })}
          </div>
          <div className="text-xs text-gray-500">{visible.length} of {alerts.length} signals shown</div>
        </div>

        {loading ? (
          <div className="text-center py-20 text-gray-500">Scanning inventory and demand…</div>
        ) : error ? (
          <div className="glass rounded-2xl p-10 text-center">
            <p className="text-red-400 mb-4">{error}</p>
            <button onClick={load} className="px-5 py-2 bg-gradient-to-r from-violet to-cyan rounded-lg font-semibold text-black">
              RETRY
            </button>
          </div>
        ) : visible.length === 0 ? (
          <div className="glass rounded-2xl p-10 text-center">
            <p className="text-gray-400 mb-4">No signals match your filters.</p>
            <button
              onClick={() => { setQuery(""); setStatus("ALL"); }}
              className="px-5 py-2 glass rounded-lg text-sm hover:bg-violet/20 transition"
            >
              Clear filters
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            {visible.map((a, i) => {
              const cfg = STATUS_CONFIG[a.status] || STATUS_CONFIG.NORMAL;
              const Icon = cfg.icon;
              return (
                <motion.div
                  key={a.product + i}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: Math.min(i * 0.04, 0.4) }}
                  className="glass rounded-xl p-5 flex items-center gap-4"
                  style={{ borderLeft: `4px solid ${cfg.color}` }}
                >
                  <div className="w-12 h-12 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${cfg.color}20` }}>
                    <Icon className="w-6 h-6" style={{ color: cfg.color }} />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-semibold text-lg">{a.product}</span>
                      <span className="text-xs text-gray-500">• {a.category}</span>
                    </div>
                    <div className="text-sm text-gray-400">
                      {cfg.label} {a.change_pct !== 0 && `• ${a.change_pct > 0 ? "+" : ""}${a.change_pct}% vs baseline`}
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-xs text-gray-500">Forecast avg</div>
                    <div className="font-bold text-lg">{a.forecast_avg}/day</div>
                  </div>
                </motion.div>
              );
            })}
          </div>
        )}
      </div>
    </main>
  );
}