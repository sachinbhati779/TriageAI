"use client";

import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
    PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip,
    ResponsiveContainer, CartesianGrid,
} from "recharts";
import { api, DashboardMetrics, TrendData, TicketItem } from "@/lib/api";

const SEV_COLORS = { "Sev-1": "#9C3D3D", "Sev-2": "#7D6B3D", "Sev-3": "#3D6B4A" };

function KPICard({ label, value, color, icon, glow }: {
    label: string; value: string | number; color: string; icon: string; glow?: boolean;
}) {
    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            whileHover={{ y: -4, transition: { duration: 0.3 } }}
            className={`glass-card p-6 group ${glow ? "escalation-glow" : ""}`}
        >
            <div className="flex items-center justify-between mb-3">
                <span className="text-2xl transition-transform duration-300 group-hover:scale-110">{icon}</span>
                <span className="text-xs font-medium px-3 py-1 rounded-full" style={{ background: `${color}15`, color, border: `1px solid ${color}25` }}>
                    {label}
                </span>
            </div>
            <div className="text-3xl font-bold" style={{ color }}>{value}</div>
        </motion.div>
    );
}

function SeverityBadge({ severity }: { severity: string }) {
    const cls = severity === "Sev-1" ? "sev-1" : severity === "Sev-2" ? "sev-2" : "sev-3";
    return <span className={`${cls} px-2.5 py-0.5 rounded-full text-xs font-semibold`}>{severity}</span>;
}

export default function DashboardPage() {
    const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
    const [trend, setTrend] = useState<TrendData | null>(null);
    const [tickets, setTickets] = useState<TicketItem[]>([]);
    const [loading, setLoading] = useState(true);
    const [demoMode, setDemoMode] = useState(false);

    const fetchData = useCallback(async () => {
        try {
            const [m, t, r] = await Promise.all([api.getDashboardMetrics(), api.getTrend(), api.getRecentTickets(12)]);
            setMetrics(m); setTrend(t); setTickets(r);
        } catch (e) { console.error(e); }
        finally { setLoading(false); }
    }, []);

    useEffect(() => { fetchData(); }, [fetchData]);

    useEffect(() => {
        if (!demoMode) return;
        const interval = setInterval(async () => {
            try { await api.simulateTicket(); await fetchData(); } catch (e) { console.error(e); }
        }, 3000);
        return () => clearInterval(interval);
    }, [demoMode, fetchData]);

    if (loading) {
        return (
            <div className="p-8 space-y-6">
                <div className="shimmer h-10 w-64 rounded-xl" />
                <div className="grid grid-cols-3 gap-6">{[1, 2, 3].map((i) => <div key={i} className="shimmer h-32 rounded-2xl" />)}</div>
                <div className="grid grid-cols-2 gap-6">{[1, 2].map((i) => <div key={i} className="shimmer h-64 rounded-2xl" />)}</div>
            </div>
        );
    }

    const pieData = metrics ? [
        { name: "Sev-1", value: metrics.sev1_count },
        { name: "Sev-2", value: metrics.sev2_count },
        { name: "Sev-3", value: metrics.sev3_count },
    ] : [];

    const barData = trend?.trend.map((d) => ({
        date: new Date(d.date).toLocaleDateString("en-US", { weekday: "short" }),
        total: d.total, sev1: d.sev1,
    })) || [];

    const sev1Tickets = tickets.filter((t) => t.severity === "Sev-1");

    return (
        <div className="p-8">
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="flex items-center justify-between mb-8">
                <div>
                    <h1 className="text-3xl font-bold gradient-text font-display">Dashboard</h1>
                    <p className="text-sm text-mocha mt-1">Real-time triage operations overview</p>
                </div>
                <motion.button whileTap={{ scale: 0.95 }} whileHover={{ scale: 1.03 }} onClick={() => setDemoMode(!demoMode)}
                    className={`px-5 py-2.5 rounded-xl text-sm font-medium transition-all duration-300 ${demoMode ? "bg-charcoal text-cream shadow-warm" : "glass-card text-mocha hover:text-charcoal"
                        }`}>
                    {demoMode ? "⚡ Demo Active" : "🔄 Demo Simulation"}
                </motion.button>
            </motion.div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                <KPICard label="Total Tickets" value={metrics?.total_tickets || 0} color="#5C4F3D" icon="📋" />
                <KPICard label="Sev-1 Critical" value={metrics?.sev1_count || 0} color="#9C3D3D" icon="🔴" glow={(metrics?.sev1_count || 0) > 0} />
                <KPICard label="SLA Breach Risk" value={`${metrics?.sla_risk_percentage || 0}%`} color={(metrics?.sla_risk_percentage || 0) > 20 ? "#9C3D3D" : "#3D6B4A"} icon="⏱️" glow={(metrics?.sla_risk_percentage || 0) > 20} />
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
                <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.2 }} className="glass-card p-6">
                    <h3 className="text-lg font-semibold text-charcoal mb-4">Severity Distribution</h3>
                    <ResponsiveContainer width="100%" height={250}>
                        <PieChart>
                            <Pie data={pieData} cx="50%" cy="50%" innerRadius={60} outerRadius={100} paddingAngle={3} dataKey="value">
                                {pieData.map((entry) => <Cell key={entry.name} fill={SEV_COLORS[entry.name as keyof typeof SEV_COLORS]} stroke="transparent" />)}
                            </Pie>
                            <Tooltip contentStyle={{ background: "#FAF8F4", border: "1px solid #E8DED0", borderRadius: "0.75rem", color: "#2C2825" }} />
                        </PieChart>
                    </ResponsiveContainer>
                    <div className="flex justify-center gap-6 mt-2">
                        {pieData.map((d) => (
                            <div key={d.name} className="flex items-center gap-2 text-xs text-mocha">
                                <div className="w-3 h-3 rounded-full" style={{ background: SEV_COLORS[d.name as keyof typeof SEV_COLORS] }} />
                                {d.name}: {d.value}
                            </div>
                        ))}
                    </div>
                </motion.div>

                <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: 0.3 }} className="glass-card p-6">
                    <h3 className="text-lg font-semibold text-charcoal mb-4">Daily Ticket Volume (7 Days)</h3>
                    <ResponsiveContainer width="100%" height={250}>
                        <BarChart data={barData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#E8DED0" />
                            <XAxis dataKey="date" stroke="#8B7D6B" fontSize={12} />
                            <YAxis stroke="#8B7D6B" fontSize={12} />
                            <Tooltip contentStyle={{ background: "#FAF8F4", border: "1px solid #E8DED0", borderRadius: "0.75rem", color: "#2C2825" }} />
                            <Bar dataKey="total" fill="#B8A892" radius={[6, 6, 0, 0]} />
                            <Bar dataKey="sev1" fill="#9C3D3D" radius={[6, 6, 0, 0]} />
                        </BarChart>
                    </ResponsiveContainer>
                </motion.div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="glass-card p-6 lg:col-span-2">
                    <div className="flex items-center justify-between mb-4">
                        <h3 className="text-lg font-semibold text-charcoal">Live Ticket Stream</h3>
                        {demoMode && (
                            <span className="flex items-center gap-1.5 text-xs text-espresso">
                                <span className="w-2 h-2 rounded-full bg-espresso animate-pulse" /> Live
                            </span>
                        )}
                    </div>
                    <div className="space-y-2.5 max-h-[340px] overflow-y-auto pr-2">
                        <AnimatePresence mode="popLayout">
                            {tickets.map((t) => (
                                <motion.div key={t.id} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 20 }}
                                    whileHover={{ x: 4, backgroundColor: "rgba(255,255,255,0.6)" }}
                                    className="flex items-center gap-4 p-3 rounded-xl bg-white/30 transition-all duration-300 cursor-default">
                                    <SeverityBadge severity={t.severity} />
                                    <div className="flex-1 min-w-0">
                                        <p className="text-sm text-charcoal truncate">{t.text}</p>
                                        <p className="text-xs text-taupe mt-0.5">{t.routed_to}</p>
                                    </div>
                                    <span className="text-xs text-mocha px-2 py-1 rounded-lg bg-sand/30">{t.category}</span>
                                </motion.div>
                            ))}
                        </AnimatePresence>
                    </div>
                </motion.div>

                <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.5 }} className="glass-card p-6">
                    <h3 className="text-lg font-semibold text-charcoal mb-4 flex items-center gap-2">
                        <span>⚠️</span> Escalations
                    </h3>
                    <div className="space-y-3">
                        {sev1Tickets.length === 0 ? (
                            <p className="text-sm text-mocha text-center py-8">No critical escalations</p>
                        ) : (
                            sev1Tickets.slice(0, 5).map((t) => (
                                <motion.div key={t.id} whileHover={{ scale: 1.01 }}
                                    className="p-3 rounded-xl border border-[#9C3D3D]/15 bg-[#F5E0E0]/30 escalation-glow cursor-default">
                                    <p className="text-xs text-charcoal truncate">{t.text}</p>
                                    <div className="flex items-center justify-between mt-2">
                                        <span className="text-[10px] text-mocha">{t.routed_to}</span>
                                        <SeverityBadge severity="Sev-1" />
                                    </div>
                                </motion.div>
                            ))
                        )}
                    </div>
                </motion.div>
            </div>
        </div>
    );
}
