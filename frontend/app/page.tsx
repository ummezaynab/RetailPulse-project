 "use client";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles } from "lucide-react";
import Link from "next/link";

export default function Home() {
  return (
    <main className="min-h-screen relative overflow-hidden flex items-center justify-center bg-bg text-white">
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-violet/20 rounded-full blur-3xl animate-pulse" />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-cyan/20 rounded-full blur-3xl animate-pulse" />

      <div className="relative z-10 text-center px-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8 }}
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 glass rounded-full mb-8">
            <Sparkles className="w-4 h-4 text-violet" />
            <span className="text-sm text-gray-300">AI-Powered Retail Intelligence</span>
          </div>

          <h1 className="text-6xl md:text-8xl font-bold tracking-tight mb-6 glow-text">
            RETAIL<span className="text-violet">PULSE</span>
          </h1>

          <p className="text-2xl md:text-4xl font-light text-gray-300 mb-4">
            See the demand<br />before it happens.
          </p>

          <p className="text-lg text-gray-500 max-w-2xl mx-auto mb-12">
            AI-powered retail intelligence for modern skincare businesses.
            Transform historical sales into future demand.
          </p>

          <Link
            href="/command"
            className="inline-flex items-center gap-3 px-8 py-4 bg-gradient-to-r from-violet to-cyan rounded-full font-semibold hover:scale-105 transition-transform text-black"
          >
            ENTER INTELLIGENCE
            <ArrowRight className="w-5 h-5" />
          </Link>
        </motion.div>
      </div>
    </main>
  );
}