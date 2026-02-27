"use client";

import { useState, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";

// ─── Types ───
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
    page: number;
    page_size: number;
    total_pages: number;
}

// ─── API ───
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetchAuditLogs(
    page: number,
    ticketId?: string,
    fromDate?: string,
    toDate?: string
): Promise<PaginatedAuditResponse> {
    const params = new URLSearchParams({ page: page.toString(), page_size: "12" });
    if (ticketId) params.append("ticket_id", ticketId);
    if (fromDate) params.append("from_date", fromDate);
    if (toDate) params.append("to_date", toDate);

    const res = await fetch(`${API_BASE}/api/audit-log?${params.toString()}`);
    if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: "Network error" }));
        throw new Error(err.detail || `Failed: ${res.status}`);
    }
    return res.json();
}

// ─── Severity Badge ───
function SevBadge({ sev, muted }: { sev: string | null; muted?: boolean }) {
    if (!sev) return <span className="text-taupe italic text-xs">—</span>;

    const colorMap: Record<string, string> = {
        "Sev-1": "sev-1",
        "Sev-2": "sev-2",
        "Sev-3": "sev-3",
    };

    return (
        <span
            className={`inline-flex items-center px-2.5 py-0.5 rounded-lg text-[11px] font-semibold tracking-wide ${colorMap[sev] || ""
                } ${muted ? "opacity-40 line-through" : ""}`}
        >
            {sev}
        </span>
    );
}

// ─── Shimmer Row ───
function ShimmerRow() {
    return (
        <tr>
            {[...Array(5)].map((_, i) => (
                <td key={i} className="p-4">
                    <div className="h-4 rounded-lg shimmer" />
                </td>
            ))}
        </tr>
    );
}

// ─── Arrow Icon ───
function ArrowIcon() {
    return (
        <svg width="14" height="14" viewBox="0 0 16 16" fill="none" className="text-mocha flex-shrink-0">
            <path
                d="M3 8h10m0 0L9.5 4.5M13 8l-3.5 3.5"
                stroke="currentColor"
                strokeWidth="1.5"
                strokeLinecap="round"
                strokeLinejoin="round"
            />
        </svg>
    );
}

// ─── Filter Input ───
function FilterInput({
    label,
    type,
    placeholder,
    value,
    onChange,
}: {
    label: string;
    type: string;
    placeholder: string;
    value: string;
    onChange: (v: string) => void;
}) {
    return (
        <div className="flex flex-col gap-1.5">
            <label className="text-[10px] uppercase tracking-[0.15em] text-taupe font-semibold">
                {label}
            </label>
            <input
                type={type}
                placeholder={placeholder}
                value={value}
                onChange={(e) => onChange(e.target.value)}
                className="bg-white/50 border border-sand rounded-xl px-3 py-2 text-sm text-charcoal placeholder:text-taupe/60 focus:outline-none focus:ring-2 focus:ring-mocha/20 focus:border-warm transition-all duration-300 w-36"
            />
        </div>
    );
}

// ─── Main Page ───
export default function AuditLogPage() {
    const [logs, setLogs] = useState<AuditLogEntry[]>([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [currentPage, setCurrentPage] = useState(1);
    const [totalPages, setTotalPages] = useState(1);
    const [totalCount, setTotalCount] = useState(0);

    // Filters
    const [ticketFilter, setTicketFilter] = useState("");
    const [fromDate, setFromDate] = useState("");
    const [toDate, setToDate] = useState("");

    const loadData = useCallback(
        async (page: number) => {
            setLoading(true);
            setError(null);
            try {
                const data = await fetchAuditLogs(page, ticketFilter, fromDate, toDate);
                setLogs(data.logs);
                setTotalPages(data.total_pages);
                setTotalCount(data.total);
                setCurrentPage(data.page);
            } catch (err: unknown) {
                const message = err instanceof Error ? err.message : "Failed to load audit logs";
                setError(message);
            } finally {
                setLoading(false);
            }
        },
        [ticketFilter, fromDate, toDate]
    );

    useEffect(() => {
        const timer = setTimeout(() => {
            loadData(1);
        }, 400);
        return () => clearTimeout(timer);
    }, [loadData]);

    const handlePageChange = (newPage: number) => {
        if (newPage >= 1 && newPage <= totalPages) {
            loadData(newPage);
        }
    };

    return (
        <div className="p-8 max-w-6xl mx-auto min-h-screen">
            {/* ── Header ── */}
            <motion.div
                initial={{ opacity: 0, y: -20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
                className="mb-8"
            >
                <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-6">
                    <div>
                        <h1 className="text-3xl font-bold gradient-text font-display">
                            Rule Override Audit Log
                        </h1>
                        <p className="text-sm text-mocha mt-1">
                            Track automatic policy enforcement and AI overrides.
                        </p>
                    </div>

                    {/* ── Filters ── */}
                    <motion.div
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: 0.15, duration: 0.5 }}
                        className="flex flex-wrap items-end gap-3"
                    >
                        <FilterInput
                            label="Ticket ID"
                            type="number"
                            placeholder="e.g. 102"
                            value={ticketFilter}
                            onChange={setTicketFilter}
                        />
                        <FilterInput
                            label="From Date"
                            type="date"
                            placeholder=""
                            value={fromDate}
                            onChange={setFromDate}
                        />
                        <FilterInput
                            label="To Date"
                            type="date"
                            placeholder=""
                            value={toDate}
                            onChange={setToDate}
                        />
                        <AnimatePresence>
                            {(ticketFilter || fromDate || toDate) && (
                                <motion.button
                                    initial={{ opacity: 0, scale: 0.8 }}
                                    animate={{ opacity: 1, scale: 1 }}
                                    exit={{ opacity: 0, scale: 0.8 }}
                                    onClick={() => {
                                        setTicketFilter("");
                                        setFromDate("");
                                        setToDate("");
                                    }}
                                    className="px-3 py-2 rounded-xl text-xs font-medium text-espresso border border-warm bg-white/40 hover:bg-white/70 transition-all duration-300 mb-0.5"
                                >
                                    Clear
                                </motion.button>
                            )}
                        </AnimatePresence>
                    </motion.div>
                </div>

                {/* ── Stats bar ── */}
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    transition={{ delay: 0.25, duration: 0.5 }}
                    className="mt-6 flex gap-3 flex-wrap"
                >
                    {[
                        { label: "Total Overrides", value: totalCount },
                        { label: "Page", value: `${currentPage} / ${totalPages}` },
                    ].map((stat) => (
                        <div key={stat.label} className="glass-card px-4 py-2.5 flex items-center gap-3">
                            <span className="text-xs text-taupe">{stat.label}</span>
                            <span className="text-sm font-semibold text-charcoal">{stat.value}</span>
                        </div>
                    ))}
                </motion.div>
            </motion.div>

            {/* ── Error ── */}
            <AnimatePresence>
                {error && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="mb-6 p-4 rounded-xl border border-[#9C3D3D]/20 bg-[#F5E0E0]/50 text-[#9C3D3D] text-sm"
                    >
                        {error}
                    </motion.div>
                )}
            </AnimatePresence>

            {/* ── Table ── */}
            <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2, duration: 0.6 }}
                className="glass-card overflow-hidden"
            >
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead>
                            <tr className="border-b border-sand/50 bg-white/20">
                                {["Time", "Ticket", "Rule Triggered", "Severity Shift", "Category Shift"].map(
                                    (col) => (
                                        <th
                                            key={col}
                                            className="p-4 text-xs font-semibold text-espresso uppercase tracking-wider"
                                        >
                                            {col}
                                        </th>
                                    )
                                )}
                            </tr>
                        </thead>
                        <tbody>
                            <AnimatePresence mode="wait">
                                {loading ? (
                                    <>
                                        {[...Array(5)].map((_, i) => (
                                            <ShimmerRow key={`shimmer-${i}`} />
                                        ))}
                                    </>
                                ) : logs.length === 0 ? (
                                    <motion.tr
                                        key="empty"
                                        initial={{ opacity: 0 }}
                                        animate={{ opacity: 1 }}
                                        exit={{ opacity: 0 }}
                                    >
                                        <td colSpan={5} className="p-12 text-center">
                                            <div className="flex flex-col items-center gap-2">
                                                <span className="text-3xl opacity-20">◓</span>
                                                <p className="text-taupe text-sm">No audit log entries found.</p>
                                                <p className="text-taupe/60 text-xs">
                                                    Overrides will appear here when policy rules modify ticket triage results.
                                                </p>
                                            </div>
                                        </td>
                                    </motion.tr>
                                ) : (
                                    logs.map((log, idx) => (
                                        <motion.tr
                                            key={log.id}
                                            initial={{ opacity: 0, y: 8 }}
                                            animate={{ opacity: 1, y: 0 }}
                                            transition={{
                                                delay: idx * 0.04,
                                                duration: 0.4,
                                                ease: [0.16, 1, 0.3, 1],
                                            }}
                                            className="border-b border-sand/30 hover:bg-white/30 transition-colors duration-300"
                                        >
                                            {/* Timestamp */}
                                            <td className="p-4 text-xs text-taupe whitespace-nowrap">
                                                {new Date(log.triggered_at).toLocaleString("en-US", {
                                                    month: "short",
                                                    day: "numeric",
                                                    hour: "2-digit",
                                                    minute: "2-digit",
                                                })}
                                            </td>

                                            {/* Ticket ID */}
                                            <td className="p-4 text-sm font-medium text-charcoal">#{log.ticket_id}</td>

                                            {/* Rule Name */}
                                            <td className="p-4 text-sm text-mocha max-w-[280px]">
                                                <div className="truncate">{log.rule_name}</div>
                                            </td>

                                            {/* Severity Shift */}
                                            <td className="p-4">
                                                <div className="flex items-center gap-2">
                                                    <SevBadge sev={log.original_severity} muted />
                                                    <ArrowIcon />
                                                    <SevBadge sev={log.overridden_severity || log.original_severity} />
                                                </div>
                                            </td>

                                            {/* Category Shift */}
                                            <td className="p-4">
                                                <div className="flex items-center gap-2 text-sm">
                                                    <span className="text-taupe line-through text-xs">
                                                        {log.original_category || "—"}
                                                    </span>
                                                    <ArrowIcon />
                                                    <span className="font-medium text-charcoal text-xs">
                                                        {log.overridden_category || log.original_category || "—"}
                                                    </span>
                                                </div>
                                            </td>
                                        </motion.tr>
                                    ))
                                )}
                            </AnimatePresence>
                        </tbody>
                    </table>
                </div>

                {/* ── Pagination ── */}
                <div className="p-4 border-t border-sand/50 bg-white/10 flex items-center justify-between">
                    <span className="text-xs text-taupe">
                        Showing <span className="font-semibold text-mocha">{logs.length}</span> of{" "}
                        <span className="font-semibold text-mocha">{totalCount}</span> overrides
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
            </motion.div>
        </div>
    );
}
