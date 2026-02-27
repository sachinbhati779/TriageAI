"use client";

import { motion } from "framer-motion";
import Link from "next/link";

const features = [
  { icon: "🧠", title: "AI Classification", desc: "Classifies tickets into Problem, Query, or Improvement using intelligent NLP analysis." },
  { icon: "⚡", title: "Severity Assignment", desc: "Multi-signal severity scoring combining sentiment, keywords, and policy rules." },
  { icon: "📜", title: "Policy Intelligence", desc: "Upload enterprise SOPs and enforce policy-driven triage overrides automatically." },
  { icon: "🎯", title: "Smart Routing", desc: "Routes tickets to the correct department based on context and urgency." },
  { icon: "📊", title: "SLA Governance", desc: "Real-time SLA monitoring with breach prediction and escalation alerts." },
  { icon: "🔐", title: "Enterprise Security", desc: "JWT authentication, role-based access, and secure data handling." },
];

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.08, delayChildren: 0.3 } },
};

const item = {
  hidden: { y: 24, opacity: 0 },
  show: { y: 0, opacity: 1, transition: { duration: 0.5, ease: [0.16, 1, 0.3, 1] } },
};

export default function HomePage() {
  return (
    <div className="min-h-screen px-8 py-12">
      {/* Hero */}
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        className="text-center max-w-4xl mx-auto mb-20 pt-8"
      >
        <motion.span
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="inline-block px-4 py-2 rounded-full text-[11px] font-medium tracking-[0.2em] uppercase border border-warm/40 text-mocha bg-white/50 mb-8"
        >
          Enterprise AI Platform
        </motion.span>

        <h1 className="text-5xl md:text-7xl font-extrabold leading-tight mb-6 font-display">
          <span className="gradient-text">Intelligent</span>
          <br />
          <span className="text-charcoal">Customer Triage</span>
        </h1>

        <p className="text-lg text-mocha max-w-2xl mx-auto mb-8 leading-relaxed">
          An AI-powered operational governance engine that automates customer
          input classification, severity assignment, and enterprise policy
          enforcement.
        </p>

        {/* Differentiation Statement */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.4 }}
          className="glass-card p-6 max-w-2xl mx-auto mb-10"
        >
          <p className="text-sm text-espresso italic leading-relaxed serif">
            &ldquo;Unlike generic ticketing AI, this system enforces enterprise
            policy intelligence and SLA governance through adaptive rule
            reasoning.&rdquo;
          </p>
        </motion.div>

        <div className="flex gap-4 justify-center">
          <Link href="/dashboard">
            <motion.button whileHover={{ scale: 1.05, y: -2 }} whileTap={{ scale: 0.95 }} className="glow-button text-base px-8 py-3">
              View Dashboard →
            </motion.button>
          </Link>
          <Link href="/analyze">
            <motion.button whileHover={{ scale: 1.05, y: -2 }} whileTap={{ scale: 0.95 }} className="btn-outline text-base px-8 py-3">
              Analyze Ticket
            </motion.button>
          </Link>
        </div>
      </motion.div>

      {/* Features Grid */}
      <motion.div variants={container} initial="hidden" animate="show" className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5 max-w-6xl mx-auto mb-20">
        {features.map((f, i) => (
          <motion.div key={i} variants={item} whileHover={{ y: -5, transition: { duration: 0.3 } }} className="glass-card p-6 cursor-default group">
            <div className="text-3xl mb-4 transition-transform duration-300 group-hover:scale-110">{f.icon}</div>
            <h3 className="text-lg font-semibold text-charcoal mb-2 transition-colors duration-300 group-hover:text-espresso">{f.title}</h3>
            <p className="text-sm text-mocha leading-relaxed">{f.desc}</p>
          </motion.div>
        ))}
      </motion.div>

      {/* How It Works */}
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.6, duration: 0.6 }}
        className="max-w-4xl mx-auto text-center mb-16"
      >
        <h2 className="text-3xl font-bold gradient-text mb-10 font-display">How It Works</h2>
        <div className="flex flex-wrap justify-center gap-3">
          {["Customer Input", "→", "AI Classification", "→", "Sentiment Analysis", "→", "Policy Engine", "→", "Severity + Routing", "→", "SLA Monitoring"].map((step, i) =>
            step === "→" ? (
              <span key={i} className="text-taupe text-2xl font-light self-center">→</span>
            ) : (
              <motion.div key={i} whileHover={{ scale: 1.06, y: -2 }} className="glass-card px-5 py-3 text-sm font-medium text-charcoal cursor-default">
                {step}
              </motion.div>
            )
          )}
        </div>
      </motion.div>

      {/* Footer */}
      <div className="text-center pb-10">
        <p className="text-xs text-taupe">Triage AI © 2026 — Enterprise Customer Governance Platform</p>
      </div>
    </div>
  );
}
