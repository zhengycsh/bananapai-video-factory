import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

interface BentoItem {
  head: string;
  body: string;
  triggerFrame?: number;
}

export const BentoChecklist: React.FC<{ title: string; items: BentoItem[] }> = ({ title, items }) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ background: PALETTE.bg, borderRadius: 20, padding: "48px 42px", border: `2px solid ${PALETTE.line}`, display: "flex", flexDirection: "column", gap: 26 }}>
      <div style={{ fontSize: 48, fontWeight: 900, color: PALETTE.ink }}>{title}</div>
      {items.slice(0, 3).map((it, i) => {
        const p = ramp(frame, it.triggerFrame ?? i * 14, 14);
        return (
          <div key={i} style={{ borderTop: `1.5px solid ${PALETTE.line}`, paddingTop: 22, opacity: 0.25 + 0.75 * p, transform: `translateX(${(1 - p) * 24}px)` }}>
            <div style={{ fontSize: 32, fontWeight: 800, color: PALETTE.ink, marginBottom: 8 }}>
              <span style={{ color: PALETTE.accent, marginRight: 12 }}>0{i + 1}</span>
              {it.head}
            </div>
            <div style={{ fontSize: 26, color: PALETTE.muted, lineHeight: 1.5 }}>{it.body}</div>
          </div>
        );
      })}
    </div>
  );
};
