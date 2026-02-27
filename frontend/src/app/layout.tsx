import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";
import Particles from "@/components/Particles";

export const metadata: Metadata = {
  title: "Triage AI — Enterprise Customer Triage Engine",
  description:
    "AI-powered operational governance engine that enforces enterprise policy intelligence and SLA governance through adaptive rule reasoning.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="antialiased grain-overlay">
        <Particles />
        <Sidebar />
        <main className="ml-[220px] min-h-screen relative z-10">
          {children}
        </main>
      </body>
    </html>
  );
}
