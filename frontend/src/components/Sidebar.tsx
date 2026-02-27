"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";

const navItems = [
    { href: "/", label: "Home", icon: "✦" },
    { href: "/dashboard", label: "Dashboard", icon: "◉" },
    { href: "/analyze", label: "Analyze", icon: "⬡" },
    { href: "/policies", label: "Policies", icon: "◈" },
    { href: "/audit", label: "Audit Log", icon: "◓" },
];

export default function Sidebar() {
    const pathname = usePathname();

    return (
        <motion.nav
            initial={{ x: -80, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            transition={{ duration: 0.6, ease: [0.16, 1, 0.3, 1] }}
            className="fixed left-0 top-0 h-full w-[220px] z-50 flex flex-col"
            style={{
                background: "rgba(250, 248, 244, 0.85)",
                backdropFilter: "blur(24px)",
                borderRight: "1px solid rgba(212, 196, 168, 0.3)",
            }}
        >
            <div className="p-6 pb-2">
                <Link href="/" className="block group">
                    <h1 className="text-2xl font-bold font-display text-charcoal transition-all duration-300 group-hover:tracking-wide">
                        Triage AI
                    </h1>
                    <p className="text-[10px] text-taupe mt-1 tracking-[0.2em] uppercase transition-all duration-300 group-hover:text-espresso">
                        Governance Engine
                    </p>
                </Link>
            </div>

            <div className="flex-1 px-3 py-6 space-y-1">
                {navItems.map((item) => {
                    const isActive = pathname === item.href;
                    return (
                        <Link key={item.href} href={item.href}>
                            <motion.div
                                whileHover={{ x: 4, transition: { duration: 0.2 } }}
                                className={`relative flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-300 ${isActive
                                    ? "text-charcoal bg-white/70 border border-warm/30 shadow-soft"
                                    : "text-mocha hover:text-charcoal hover:bg-white/40"
                                    }`}
                            >
                                {isActive && (
                                    <motion.div
                                        layoutId="activeTab"
                                        className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-6 rounded-r-full bg-charcoal"
                                        transition={{ type: "spring", bounce: 0.2, duration: 0.5 }}
                                    />
                                )}
                                <span className="text-base">{item.icon}</span>
                                <span>{item.label}</span>
                            </motion.div>
                        </Link>
                    );
                })}
            </div>

            <div className="p-4 border-t border-warm/20">
                <div className="glass-card p-3 text-center">
                    <p className="text-[10px] text-taupe uppercase tracking-[0.15em]">Enterprise AI</p>
                    <p className="text-xs text-espresso mt-1 font-semibold">v1.0.0</p>
                </div>
            </div>
        </motion.nav>
    );
}
