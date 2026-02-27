"use client";

import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { api, PolicyItem } from "@/lib/api";

export default function PoliciesPage() {
    const [policies, setPolicies] = useState<PolicyItem[]>([]);
    const [loading, setLoading] = useState(true);
    const [showForm, setShowForm] = useState(false);
    const [condition, setCondition] = useState("");
    const [action, setAction] = useState("");
    const [priority, setPriority] = useState(5);
    const [uploadResult, setUploadResult] = useState<{ message: string; rules: { rule_condition: string; rule_action: string }[] } | null>(null);
    const [uploading, setUploading] = useState(false);

    const fetchPolicies = useCallback(async () => {
        try { setPolicies(await api.getPolicies()); } catch (e) { console.error(e); }
        finally { setLoading(false); }
    }, []);

    useEffect(() => { fetchPolicies(); }, [fetchPolicies]);

    const handleCreate = async () => {
        if (!condition.trim() || !action.trim()) return;
        try { await api.createPolicy({ rule_condition: condition, rule_action: action, priority }); setCondition(""); setAction(""); setPriority(5); setShowForm(false); await fetchPolicies(); }
        catch (e) { console.error(e); }
    };

    const handleDelete = async (id: number) => {
        try { await api.deletePolicy(id); await fetchPolicies(); } catch (e) { console.error(e); }
    };

    const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
        const file = e.target.files?.[0];
        if (!file) return;
        setUploading(true); setUploadResult(null);
        try { const result = await api.uploadPolicy(file); setUploadResult(result); await fetchPolicies(); }
        catch (err) { console.error(err); }
        finally { setUploading(false); }
    };

    const priorityColor = (p: number) => p >= 8 ? "#9C3D3D" : p >= 5 ? "#7D6B3D" : "#3D6B4A";

    return (
        <div className="p-8 max-w-5xl mx-auto">
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-3xl font-bold gradient-text font-display">Policy Management</h1>
                    <p className="text-sm text-mocha mt-1">Enterprise policy rules for triage overrides</p>
                </div>
                <motion.button whileTap={{ scale: 0.95 }} whileHover={{ scale: 1.03 }} onClick={() => setShowForm(!showForm)}
                    className="glow-button px-5 py-2.5 text-sm">
                    {showForm ? "Cancel" : "+ New Rule"}
                </motion.button>
            </motion.div>

            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6 mb-6">
                <h3 className="text-lg font-semibold text-charcoal mb-3">Upload Policy Document</h3>
                <p className="text-xs text-mocha mb-4">Upload a PDF or text file with enterprise SOP rules for AI extraction.</p>
                <label className="block">
                    <motion.div whileHover={{ borderColor: "#B8A892", backgroundColor: "rgba(255,255,255,0.5)" }}
                        className="flex items-center justify-center w-full h-32 rounded-xl border-2 border-dashed border-warm/40 transition-all duration-300 cursor-pointer">
                        <div className="text-center">
                            {uploading ? (
                                <div className="flex items-center gap-2 text-espresso">
                                    <svg className="animate-spin h-5 w-5" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" /></svg>
                                    Extracting rules...
                                </div>
                            ) : (<><p className="text-sm text-mocha">📄 Drop a PDF or text file here</p><p className="text-xs text-taupe mt-1">or click to browse</p></>)}
                        </div>
                    </motion.div>
                    <input type="file" accept=".pdf,.txt,.text" onChange={handleUpload} className="hidden" />
                </label>
            </motion.div>

            <AnimatePresence>
                {uploadResult && (
                    <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }}
                        className="glass-card p-5 mb-6 border border-[#3D6B4A]/20">
                        <p className="text-sm text-[#3D6B4A] mb-3">✓ {uploadResult.message}</p>
                        {uploadResult.rules.length > 0 && (
                            <div className="space-y-2">
                                <p className="text-xs text-taupe uppercase tracking-[0.15em]">Extracted Rules</p>
                                {uploadResult.rules.map((r, i) => (
                                    <div key={i} className="flex gap-3 text-xs p-2.5 rounded-lg bg-white/40">
                                        <span className="text-espresso font-medium">IF {r.rule_condition}</span>
                                        <span className="text-taupe">→</span>
                                        <span className="text-charcoal">{r.rule_action}</span>
                                    </div>
                                ))}
                            </div>
                        )}
                    </motion.div>
                )}
            </AnimatePresence>

            <AnimatePresence>
                {showForm && (
                    <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }}
                        className="glass-card p-6 mb-6">
                        <h3 className="text-lg font-semibold text-charcoal mb-4">Create Manual Rule</h3>
                        <div className="space-y-4">
                            <div>
                                <label className="text-xs text-taupe uppercase tracking-[0.15em] block mb-1.5">Condition</label>
                                <input value={condition} onChange={(e) => setCondition(e.target.value)} placeholder='"refund AND pending" or "fraud OR scam"'
                                    className="w-full bg-transparent border border-sand rounded-xl p-3 text-sm text-charcoal placeholder:text-taupe focus:outline-none focus:border-mocha/40 transition-all" />
                            </div>
                            <div>
                                <label className="text-xs text-taupe uppercase tracking-[0.15em] block mb-1.5">Action</label>
                                <input value={action} onChange={(e) => setAction(e.target.value)} placeholder='"Sev-1 — Escalate to Finance Department"'
                                    className="w-full bg-transparent border border-sand rounded-xl p-3 text-sm text-charcoal placeholder:text-taupe focus:outline-none focus:border-mocha/40 transition-all" />
                            </div>
                            <div>
                                <label className="text-xs text-taupe uppercase tracking-[0.15em] block mb-1.5">Priority (1-10)</label>
                                <input type="number" min={1} max={10} value={priority} onChange={(e) => setPriority(Number(e.target.value))}
                                    className="w-32 bg-transparent border border-sand rounded-xl p-3 text-sm text-charcoal focus:outline-none focus:border-mocha/40 transition-all" />
                            </div>
                            <motion.button whileTap={{ scale: 0.97 }} whileHover={{ scale: 1.02 }} onClick={handleCreate} className="glow-button px-6 py-2.5 text-sm">
                                Create Rule
                            </motion.button>
                        </div>
                    </motion.div>
                )}
            </AnimatePresence>

            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6">
                <h3 className="text-lg font-semibold text-charcoal mb-4">Active Policy Rules ({policies.length})</h3>
                {loading ? (
                    <div className="space-y-3">{[1, 2, 3].map((i) => <div key={i} className="shimmer h-16 rounded-xl" />)}</div>
                ) : policies.length === 0 ? (
                    <p className="text-sm text-mocha text-center py-10">No policy rules configured yet</p>
                ) : (
                    <div className="space-y-2.5">
                        {policies.map((p, i) => (
                            <motion.div key={p.id} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: i * 0.04 }}
                                whileHover={{ x: 4, backgroundColor: "rgba(255,255,255,0.6)" }}
                                className="flex items-center gap-4 p-4 rounded-xl bg-white/30 transition-all duration-300 group cursor-default">
                                <div className="w-8 h-8 rounded-lg flex items-center justify-center text-xs font-bold transition-all duration-300 group-hover:scale-110"
                                    style={{ background: `${priorityColor(p.priority)}12`, color: priorityColor(p.priority), border: `1px solid ${priorityColor(p.priority)}25` }}>
                                    {p.priority}
                                </div>
                                <div className="flex-1 min-w-0">
                                    <p className="text-sm text-espresso">IF <span className="text-charcoal font-medium">{p.rule_condition}</span></p>
                                    <p className="text-xs text-mocha mt-0.5">THEN → {p.rule_action}</p>
                                </div>
                                <button onClick={() => handleDelete(p.id)}
                                    className="opacity-0 group-hover:opacity-100 text-xs text-[#9C3D3D] hover:text-charcoal transition-all duration-300 px-3 py-1 rounded-lg hover:bg-[#F5E0E0]/50">
                                    Remove
                                </button>
                            </motion.div>
                        ))}
                    </div>
                )}
            </motion.div>
        </div>
    );
}
