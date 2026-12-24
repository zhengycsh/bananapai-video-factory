import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

export const QuoteOutroCard: React.FC<{ quote: string; cta: string }> = ({ quote, cta }) => {
  const frame = useCurrentFrame();
  const p = ramp(frame, 0, 20);
  return (
    <div style={{ background: PALETTE.bg, borderRadius: 20, padding: "58px 46px", border: `2px solid ${PALETTE.line}`, display: "flex", flexDirection: "column", gap: 38 }}>
      <div style={{ borderLeft: `10px solid ${PALETTE.accent}`, paddingLeft: 32, fontSize: 44, fontWeight: 800, lineHeight: 1.48, color: PALETTE.ink, opacity: 0.3 + 0.7 * p }}>
        {quote}
      </div>
      <div style={{ background: PALETTE.surface, border: `1.5px solid ${PALETTE.line}`, borderRadius: 12, padding: "24px 28px", fontSize: 27, fontWeight: 700, color: PALETTE.ink }}>
        {cta}
      </div>
    </div>
  );
};
