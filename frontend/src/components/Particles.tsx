"use client";

import { Particles as ShadcnParticles } from "@/components/ui/particles";

export default function Particles() {
    return (
        <div className="fixed inset-0 z-0 pointer-events-none">
            <ShadcnParticles
                className="w-full h-full"
                quantity={200}
                staticity={50}
                ease={50}
                size={0.6}
                color="#B8A892"
                vx={0}
                vy={0}
            />
        </div>
    );
}
