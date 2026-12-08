"use client";
import { useEffect, useState, useRef } from "react";
import { motion } from "framer-motion";
import { getDashboard } from "../../lib/api";
import { TrendingUp, Package, DollarSign, Zap, Brain, AlertTriangle } from "lucide-react";
import Link from "next/link";

export default function Command() {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const hasFetched = useRef(false);

  useEffect(() => {
    if (hasFetched.current) return;
    hasFetched.current = true;

    getDashboard()
      .then((r) => setData(r.data))
      .catch((err) => {
        console.error(err);
        setError("Cannot connect to Backend! Make sure 'uvicorn' is running in your other terminal on port 8000.");
      });
  }, []);

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center text-red-400 p-10 text-center bg-bg">
        {error}
      </div>
    );
  }

  if (!data) {
    return (
      <div className="min-h-screen flex items-center justify-center text-white bg-bg">
        Loading intelligence...
      </div>
    );
  }

  const kpis = [
    { label: "TOTAL REVENUE", value: `₹${(data.metrics.total_revenue / 100000).toFixed(1)}L`, icon: DollarSign, color: "text-violet" },
    { label: "UNITS SOLD", value: data.metrics.total_units.toLocaleString(), icon: Package, color: "text-cyan" },
    { label: "AVG DAILY DEMAND", value: data.metrics.avg_daily_demand.toLocaleString(), icon: TrendingUp, color: "text-glow" },
    { label: "TOP CATEGORY", value: data.metrics.top_category.toUpperCase(), icon: Zap, color: "text-violet" },
    { label: "PRODUCTS", value: data.metrics.n_products, icon: Brain, color: "text-cyan" },
    { label: "CATEGORIES", value: data.metrics.n_categories, icon: AlertTriangle, color: "text-glow" },
  ];

  return (
    <main className="min-h-screen p-8 bg-bg text-white">
      <div className="max-w-7xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold mb-2 glow-text">COMMAND CENTER</h1>
            <p className="text-gray-500">Real-time retail intelligence overview</p>
          </div>
          <Link href="/" className="px-4 py-2 glass rounded-lg text-sm hover:bg-violet/20 transition">
            ← Back to Home
          </Link>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-8">
          {kpis.map((k, i) => (
            <motion.div
              key={k.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass rounded-2xl p-5"
            >
              <k.icon className={`w-5 h-5 ${k.color} mb-3`} />
              <div className="text-xs text-gray-500 mb-1">{k.label}</div>
              <div className="text-xl font-bold">{k.value}</div>
            </motion.div>
          ))}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[
            { href: "/forecast", label: "Demand Forecast", desc: "AI predictions" },
            { href: "/alerts", label: "Demand Alerts", desc: "Risk signals" },
            { href: "/insights", label: "Business Insights", desc: "Actionable intel" },
            { href: "http://localhost:8000/api/report", label: "Export Report", desc: "Download PDF" },
          ].map((nav, i) => (
            <motion.div
              key={nav.label}
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.5 + i * 0.1 }}
            >
              <a
                href={nav.href}
                className="glass rounded-2xl p-6 block hover:border-violet/50 transition border border-transparent"
              >
                <div className="text-lg font-semibold mb-1 text-white">{nav.label}</div>
                <div className="text-sm text-gray-500">{nav.desc}</div>
              </a>
            </motion.div>
          ))}
        </div>
      </div>
    </main>
  );
}