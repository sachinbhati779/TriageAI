"use client";

import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";

// ─── API Types ───
interface AuditLogEntry {
    id: number;
    ticket_id: number;
    rule_id: number | null;
    rule_name: string;
    original_severity: string | null;
    overridden_severity: string | null;
    original_category: string | null;
    overridden_category: string | null;
    triggered_at: string;
    created_at: string;
}

interface PaginatedAuditResponse {
    logs: AuditLogEntry[];
    total: number;
    page: int;
    page_size: number;
    total_pages: number;
}

// ─── API Fetch Helper ───
async function fetchAuditLogs(page: number, ticketId?: string): Promise<PaginatedAuditResponse> {
    const params = new URLSearchParams({ page: page.toString(), page_size: "10" });
    if (ticketId) params.append("ticket_id", ticketId);

    const res = await fetch(`http://localhost:8000/api/audit-log?${params.toString()}`);
    if (!res.ok) throw new Error("Failed to fetch audit logs");
    return res.json();
}

// ─── Badge Component ───
function SevBadge({ sev, original }: { sev: string | null; original?: boolean }) {
    if (!sev) return <span className="text-taupe italic">N/A</span>;
    const baseClasses = "px-2 py-0.5 rounded text-xs font-semibold whitespace-nowrap";
    const bgClasses = sev === "Sev-1" ? "bg-[#F5E0E0] text-[#9C3D3D] border border-[#E8C4C4]" :
        sev === "Sev-2" ? "bg-[#F5EDE0] text-[#7D6B3D] border border-[#E8D8C4]" :
            "bg-[#E0F0E4] text-[#3D6B4A] border border-[#C4DEC8]";

    return (
        <span className={`${baseClasses} ${bgClasses} ${original ? 'opacity-60 line-through' : ''}`}>
            {sev}
        </span>
    );
}

// ─── Main Page ───
export default function AuditLogPage() {
    const [logs, setLogs] = useState<AuditLogEntry[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [currentPage, setCurrentPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);
    const [ticketFilter, setTicketFilter] = useState("");
    const [totalCount, setTotalCount] = useState(0);

    const loadData = async (page: number, filter: string) => {
        setLoading(true);
        setError(null);
        try {
            const data = await fetchAuditLogs(page, filter);
            setLogs(data.logs);
            setTotalPages(data.total_pages);
            setTotalCount(data.total);
            setCurrentPage(data.page);
        } catch (err: any) {
            setError(err.message || "Failed to load audit logs");
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        const timer = setTimeout(() => {
            loadData(1, ticketFilter);
        }, 500); // debounce input
        return () => clearTimeout(timer);
    }, [ticketFilter]);

    const handlePageChange = (newPage: number) => {
        if (newPage >= 1 && newPage <= totalPages) {
            loadData(newPage, ticketFilter);
        }
    };

    return (
        <div className="p-8 max-w-6xl mx-auto min-h-screen">
            <motion.div initial={{ opacity: 0, y: -20 }} animate={{ opacity: 1, y: 0 }} className="mb-8 flex justify-between items-end">
                <div>
                    <h1 className="text-3xl font-bold gradient-text font-display">Rule Override Audit Log</h1>
                    <p className="text-sm text-mocha mt-1">Track automatic policy enforcement and AI overrides.</p>
                </div>
                <div className="flex items-center gap-3">
                    <span className="text-xs text-taupe font-semibold tracking-wider uppercase">Filter by Ticket ID</span>
                    <input
                        type="number"
                        placeholder="e.g. 102"
                        className="bg-white/50 border border-sand rounded-lg px-3 py-1.5 text-sm w-32 focus:outline-none focus:ring-2 focus:ring-mocha/20"
                        value={ticketFilter}
                        onChange={(e) => setTicketFilter(e.target.value)}
                    />
                </div>
            </motion.div>

            {error ? (
                <div className="p-4 rounded-xl border border-[#9C3D3D]/20 bg-[#F5E0E0]/50 text-[#9C3D3D] text-sm">
                    {error}
                </div>
            ) : (
                <div className="glass-card overflow-hidden">
                    <div className="overflow-x-auto">
                        <table className="w-full text-left border-collapse">
                            <thead>
                                <tr className="border-b border-sand/50 bg-white/20">
                                    <th className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider">Time</th>
                                    <th className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider">Ticket</th>
                                    <th className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider">Rule Triggered</th>
                                    <th className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider">Severity Shift</th>
                                    <th className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider">Category Shift</th>
                                </tr>
                            </thead>
                            <tbody>
                                <AnimatePresence mode="wait">
                                    {loading ? (
                                        <motion.tr key="loading" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                                            <td colSpan={5} className="p-8 text-center text-mocha">
                                                <div className="flex flex-col items-center justify-center gap-3">
                                                    <svg className="animate-spin h-6 w-6 text-mocha/50" viewBox="0 0 24 24"><circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" /><path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" /></svg>
                                                    <span className="text-sm">Loading audit logs...</span>
                                                </div>
                                            </td>
                                        </motion.tr>
                                    ) : logs.length === 0 ? (
                                        <motion.tr key="empty" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
                                            <td colSpan={5} className="p-8 text-center text-taupe text-sm">No audit logs found.</td>
                                        </motion.tr>
                                    ) : (
                                        logs.map((log) => (
                                            <motion.tr key={log.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="border-b border-sand/30 hover:bg-white/30 transition-colors">
                                                <td className="p-4 text-xs text-taupe whitespace-nowrap">
                                                    {new Date(log.triggered_at).toLocaleString()}
                                                </td>
                                                <td className="p-4 text-sm font-medium text-charcoal">
                                                    #{log.ticket_id}
                                                </td>
                                                <td className="p-4 text-sm text-mocha">
                                                    {log.rule_name}
                                                </td>
                                                <td className="p-4">
                                                    <div className="flex items-center gap-2">
                                                        <SevBadge sev={log.original_severity} original={true} />
                                                        <span className="text-taupe">→</span>
                                                        <SevBadge sev={log.overridden_severity || log.original_severity} />
                                                    </div>
                                                </td>
                                                <td className="p-4">
                                                    <div className="flex items-center gap-2 text-sm">
                                                        <span className="text-taupe line-through">{log.original_category}</span>
                                                        <span className="text-taupe">→</span>
                                                        <span className="font-medium text-charcoal">{log.overridden_category || log.original_category}</span>
                                                    </div>
                                                </td>
                                            </motion.tr>
                                        ))
                                    )}
                                </AnimatePresence>
                            </tbody>
                        </table>
                    </div>

                    {/* Pagination */}
                    <div className="p-4 border-t border-sand/50 bg-white/10 flex items-center justify-between">
                        <span className="text-xs text-taupe">
                            Showing {logs.length} of {totalCount} overrides
                        </span>
                        <div className="flex gap-2">
                            <button
                                onClick={() => handlePageChange(currentPage - 1)}
                                disabled={currentPage === 1 || loading}
                                className="px-3 py-1.5 rounded-lg border border-sand bg-white/50 text-mocha text-sm disabled:opacity-50 hover:bg-white disabled:hover:bg-white/50 transition-colors"
                            >
                                Previous
                            </button>
                            <div className="px-3 py-1.5 rounded-lg border border-sand bg-white/20 text-charcoal text-sm font-medium">
                                Page {currentPage} of {totalPages || 1}
                            </div>
                            <button
                                onClick={() => handlePageChange(currentPage + 1)}
                                disabled={currentPage === totalPages || loading || totalPages === 0}
                                className="px-3 py-1.5 rounded-lg border border-sand bg-white/50 text-mocha text-sm disabled:opacity-50 hover:bg-white disabled:hover:bg-white/50 transition-colors"
                            >
                                Next
                            </button>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}
