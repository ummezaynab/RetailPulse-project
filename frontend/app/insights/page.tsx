 "use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { getInsights, getReportUrl } from "../../lib/api";
import { Download } from "lucide-react";
import Link from "next/link";

export default function InsightsPage() {
  const [insights, setInsights] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getInsights()
      .then((r) => setInsights(r.data.insights))
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  // Helper to turn **bold** text into actual bold HTML
  const formatText = (text: string) => {
    return text.split("**").map((part, index) => 
      index % 2 === 1 ? <strong key={index} className="text-cyan font-bold">{part}</strong> : part
    );
  };

  return (
    <main className="min-h-screen p-8 bg-bg text-white">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold mb-2 glow-text">BUSINESS INSIGHTS</h1>
            <p className="text-gray-500">AI-generated intelligence from your data</p>
          </div>
          <div className="flex gap-3">
            <a href={getReportUrl()} download className="flex items-center gap-2 px-5 py-3 bg-gradient-to-r from-violet to-cyan rounded-lg font-semibold text-black hover:scale-105 transition-transform">
              <Download className="w-4 h-4" />
              EXPORT PDF
            </a>
            <Link href="/command" className="px-4 py-3 glass rounded-lg text-sm hover:bg-violet/20 transition flex items-center">
              ← Back
            </Link>
          </div>
        </div>

        {loading ? (
          <div className="text-center py-20 text-gray-500">Generating insights...</div>
        ) : (
          <div className="space-y-4">
            {insights.map((ins, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                className="glass rounded-2xl p-6"
              >
                <div className="flex items-start gap-4">
                  {/* INVISIBLE SPACER: Keeps the text perfectly aligned where the icons used to be */}
                  <div className="w-12 flex-shrink-0" />
                  
                  <div>
                    <div className="text-xs text-violet mb-2 font-bold tracking-wider uppercase">
                      {ins.type} INSIGHT
                    </div>
                    <p className="text-lg text-gray-200 leading-relaxed">
                      {formatText(ins.text)}
                    </p>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}