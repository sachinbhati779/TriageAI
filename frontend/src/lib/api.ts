/**
 * API client for Triage AI backend
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface TicketAnalysis {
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

export interface TicketItem {
    id: number;
    text: string;
    category: string;
    severity: string;
    sentiment_score: number;
    routed_to: string;
    policy_triggered: string | null;
    confidence: number;
    status: string;
    sla_deadline: string | null;
    created_at: string | null;
}

export interface DashboardMetrics {
    total_tickets: number;
    sev1_count: number;
    sev2_count: number;
    sev3_count: number;
    sla_risk_percentage: number;
    at_risk_tickets: number;
    categories: {
        Problem: number;
        Query: number;
        Request: number;
        Improvement: number;
        Praise: number;
        Spam: number;
    };
}

export interface TrendData {
    trend: Array<{
        date: string;
        total: number;
        sev1: number;
    }>;
}

export interface PolicyItem {
    id: number;
    rule_condition: string;
    rule_action: string;
    priority: number;
    is_active: boolean;
}

async function apiFetch(path: string, options?: RequestInit) {
    const res = await fetch(`${API_BASE}${path}`, {
        ...options,
        headers: {
            "Content-Type": "application/json",
            ...options?.headers,
        },
    });
    if (!res.ok) {
        throw new Error(`API Error: ${res.status} ${res.statusText}`);
    }
    return res.json();
}

export const api = {
    analyzeTicket: (text: string): Promise<TicketAnalysis> =>
        apiFetch("/api/analyze-ticket", {
            method: "POST",
            body: JSON.stringify({ text }),
        }),

    getTickets: (params?: { severity?: string; category?: string; limit?: number }): Promise<TicketItem[]> => {
        const qs = new URLSearchParams();
        if (params?.severity) qs.set("severity", params.severity);
        if (params?.category) qs.set("category", params.category);
        if (params?.limit) qs.set("limit", String(params.limit));
        return apiFetch(`/api/tickets?${qs.toString()}`);
    },

    getDashboardMetrics: (): Promise<DashboardMetrics> =>
        apiFetch("/api/dashboard-metrics"),

    getTrend: (): Promise<TrendData> =>
        apiFetch("/api/dashboard/trend"),

    getRecentTickets: (limit = 10): Promise<TicketItem[]> =>
        apiFetch(`/api/dashboard/recent-tickets?limit=${limit}`),

    getPolicies: (): Promise<PolicyItem[]> =>
        apiFetch("/api/policies"),

    createPolicy: (data: { rule_condition: string; rule_action: string; priority: number }): Promise<PolicyItem> =>
        apiFetch("/api/policies", {
            method: "POST",
            body: JSON.stringify(data),
        }),

    deletePolicy: (id: number) =>
        apiFetch(`/api/policies/${id}`, { method: "DELETE" }),

    uploadPolicy: async (file: File) => {
        const formData = new FormData();
        formData.append("file", file);
        const res = await fetch(`${API_BASE}/api/upload-policy`, {
            method: "POST",
            body: formData,
        });
        return res.json();
    },

    simulateTicket: (): Promise<TicketAnalysis> =>
        apiFetch("/api/demo/simulate", { method: "POST" }),
};
