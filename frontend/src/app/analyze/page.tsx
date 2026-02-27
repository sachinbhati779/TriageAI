"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

// ─── Types ───
interface AnalysisResult {
    id?: number;
    category: string;
    severity: string;
    sentiment_score: number;
    sentiment: string;
    routed_to: string;
    policy_triggered: string | null;
    confidence: number;
    reason: string;
}

// ─── Confidence Bar ───
function ConfidenceBar({ value }: { value: number }) {
    const pct = Math.round(value * 100);
    const color = pct >= 80 ? "#3D6B4A" : pct >= 60 ? "#7D6B3D" : "#9C3D3D";
    return (
        <div>
            <div className="flex justify-between text-xs mb-1.5">
                <span className="text-mocha">Confidence</span>
                <span className="font-medium" style={{ color }}>{pct}%</span>
            </div>
            <div className="w-full h-2.5 rounded-full bg-sand/40">
                <motion.div initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 1.2, ease: [0.16, 1, 0.3, 1] }}
                    className="h-full rounded-full" style={{ background: color }} />
            </div>
        </div>
    );
}

// ─── Sentiment Gauge ───
function SentimentGauge({ score }: { score: number }) {
    const pct = ((score + 1) / 2) * 100;
    const label = score <= -0.5 ? "Very Negative" : score <= -0.2 ? "Negative" : score <= 0.2 ? "Neutral" : score <= 0.5 ? "Positive" : "Very Positive";
    const color = score <= -0.5 ? "#9C3D3D" : score <= -0.2 ? "#7D6B3D" : score <= 0.2 ? "#8B7D6B" : "#3D6B4A";
    return (
        <div>
            <div className="flex justify-between text-xs mb-1.5">
                <span className="text-mocha">Sentiment</span>
                <span className="font-medium" style={{ color }}>{score.toFixed(2)} — {label}</span>
            </div>
            <div className="w-full h-2.5 rounded-full bg-sand/40">
                <motion.div initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 1.2, ease: [0.16, 1, 0.3, 1] }}
                    className="h-full rounded-full" style={{ background: color }} />
            </div>
        </div>
    );
}

// ─── Category Icon Helper ───
function getCategoryIcon(cat: string) {
    switch (cat) {
        case "Problem": return "🔴";
        case "Query": return "💬";
        case "Request": return "📩";
        case "Improvement": return "💡";
        case "Praise": return "⭐";
        case "Spam": return "🚫";
        default: return "📋";
    }
}

// ─── Main Page ───
export default function AnalyzePage() {
    const [message, setMessage] = useState("");
    const [result, setResult] = useState<AnalysisResult | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const analyzeMessage = async () => {
        if (!message.trim()) return;

        setLoading(true);
        setError("");
        setResult(null);

        console.log("[Triage AI] Sending to backend:", message);

        try {
            const response = await fetch("http://localhost:8000/api/analyze-ticket", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: message }),
            });

            console.log("[Triage AI] Response status:", response.status);

            if (!response.ok) {
                const errText = await response.text();
                console.error("[Triage AI] Backend error:", errText);
                setError(`Backend error (${response.status}): ${errText}`);
                setLoading(false);
                return;
            }

            const data: AnalysisResult = await response.json();
            console.log("[Triage AI] Result:", data);
            setResult(data);
        } catch (err: unknown) {
            const errMsg = err instanceof Error ? err.message : "Unknown error";
            console.error("[Triage AI] Fetch failed:", errMsg);
            setError(`Connection failed: ${errMsg}. Make sure the backend is running on port 8000.`);
        }

        setLoading(false);
    };

    const sevClass = result?.severity === "Sev-1" ? "sev-1" : result?.severity === "Sev-2" ? "sev-2" : "sev-3";

    return (
        <div className="p-8 max-w-4xl mx-auto">
            {/* Header */}
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-8">
                <h1 className="text-3xl font-bold gradient-text font-display">Ticket Analysis</h1>
                <p className="text-sm text-mocha mt-1">Submit customer text for AI-powered classification and routing</p>
            </motion.div>

            {/* Input Card */}
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6 mb-6">
                <textarea
                    value={message}
                    onChange={(e) => setMessage(e.target.value)}
                    rows={5}
                    placeholder="Enter customer message here..."
                    className="w-full bg-white/50 border border-sand rounded-xl p-4 text-sm text-charcoal placeholder:text-taupe focus:outline-none focus:border-mocha/40 focus:ring-2 focus:ring-mocha/10 transition-all duration-300 resize-none"
                />
                <div className="flex items-center justify-between mt-4">
                    <span className="text-xs text-taupe">{message.length} characters</span>
                    <motion.button
                        whileHover={{ scale: 1.03 }}
                        whileTap={{ scale: 0.97 }}
                        onClick={analyzeMessage}
                        disabled={!message.trim() || loading}
                        className="glow-button px-8 py-3 disabled:opacity-40 disabled:cursor-not-allowed"
                    >
                        {loading ? (
                            <span className="flex items-center gap-2">
                                <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" /></svg>
                                Analyzing...
                            </span>
                        ) : "⬡ Analyze Ticket"}
                    </motion.button>
                </div>
            </motion.div>

            {/* Error Display */}
            {error && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="p-4 rounded-xl border border-[#9C3D3D]/20 bg-[#F5E0E0]/50 text-[#9C3D3D] text-sm mb-6">
                    ❌ {error}
                </motion.div>
            )}

            {/* Results */}
            <AnimatePresence>
                {result && (
                    <motion.div initial={{ opacity: 0, y: 30 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }} className="space-y-4">
                        <h2 className="text-xl font-semibold text-charcoal">Analysis Results</h2>

                        {/* Category + Severity Row */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.1 }} whileHover={{ y: -3 }} className="glass-card p-5 group">
                                <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Category</p>
                                <div className="flex items-center gap-3">
                                    <span className="text-2xl transition-transform duration-300 group-hover:scale-110">{getCategoryIcon(result.category)}</span>
                                    <span className="text-xl font-bold text-charcoal">{result.category}</span>
                                </div>
                            </motion.div>

                            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.15 }} whileHover={{ y: -3 }}
                                className={`glass-card p-5 group ${result.severity === "Sev-1" ? "escalation-glow" : ""}`}>
                                <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Severity</p>
                                <div className="flex items-center gap-3">
                                    <span className={`${sevClass} px-3 py-1 rounded-full text-sm font-bold`}>{result.severity}</span>
                                    {result.severity === "Sev-1" && <span className="text-xs text-[#9C3D3D] animate-pulse">⚠ SLA: 4 hours</span>}
                                    {result.severity === "Sev-2" && <span className="text-xs text-[#7D6B3D]">SLA: 24 hours</span>}
                                    {result.severity === "Sev-3" && <span className="text-xs text-[#3D6B4A]">SLA: 72 hours</span>}
                                </div>
                            </motion.div>
                        </div>

                        {/* Routed Team + Sentiment Row */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                            <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.2 }} whileHover={{ y: -3 }} className="glass-card p-5 group">
                                <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Routed Team</p>
                                <p className="text-lg font-semibold text-espresso">{result.routed_to}</p>
                            </motion.div>

                            <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.25 }} whileHover={{ y: -3 }} className="glass-card p-5 group">
                                <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Sentiment</p>
                                <p className="text-lg font-semibold" style={{ color: result.sentiment === "negative" ? "#9C3D3D" : result.sentiment === "positive" ? "#3D6B4A" : "#8B7D6B" }}>
                                    {result.sentiment === "positive" ? "😊" : result.sentiment === "negative" ? "😠" : "😐"} {result.sentiment?.charAt(0).toUpperCase() + result.sentiment?.slice(1)}
                                </p>
                            </motion.div>
                        </div>

                        {/* Policy Triggered */}
                        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.28 }} className="glass-card p-5">
                            <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Policy Triggered</p>
                            <p className="text-sm text-charcoal">{result.policy_triggered || "No policy override applied"}</p>
                        </motion.div>

                        {/* Reason */}
                        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="glass-card p-5">
                            <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-2">Reason</p>
                            <p className="text-sm text-charcoal leading-relaxed">{result.reason}</p>
                        </motion.div>

                        {/* Gauges */}
                        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }} className="glass-card p-6 space-y-5">
                            <SentimentGauge score={result.sentiment_score} />
                            <ConfidenceBar value={result.confidence} />
                        </motion.div>

                        {/* Raw JSON (collapsible) */}
                        <motion.details initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }} className="glass-card p-5 cursor-pointer">
                            <summary className="text-xs text-taupe uppercase tracking-[0.15em]">Raw JSON Output</summary>
                            <pre className="mt-3 text-xs text-mocha bg-white/40 p-4 rounded-lg overflow-auto whitespace-pre-wrap">
                                {JSON.stringify(result, null, 2)}
                            </pre>
                        </motion.details>
                    </motion.div>
                )}
            </AnimatePresence>

            {/* Example Prompts */}
            {!result && !loading && (
                <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className="mt-8">
                    <p className="text-xs text-taupe uppercase tracking-[0.15em] mb-3">Try these examples</p>
                    <div className="space-y-2">
                        {[
                            "My refund has been pending for 15 days. This is completely unacceptable!",
                            "How do I track my order #78234?",
                            "Can you please cancel my subscription and process a refund?",
                            "I think adding a wishlist feature would be really helpful.",
                            "I love your app! The customer support team was fantastic.",
                            "URGENT: My credit card info may have been compromised on your site!",
                        ].map((example, i) => (
                            <motion.button key={i} whileHover={{ x: 6, backgroundColor: "rgba(255,255,255,0.6)" }} onClick={() => setMessage(example)}
                                className="block w-full text-left p-3.5 rounded-xl bg-white/30 text-sm text-mocha hover:text-charcoal transition-all duration-300 border border-transparent hover:border-warm/30">
                                &ldquo;{example}&rdquo;
                            </motion.button>
                        ))}
                    </div>
                </motion.div>
            )}
        </div>
    );
}
