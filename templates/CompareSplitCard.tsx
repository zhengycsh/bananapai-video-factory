import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

interface CompareSplitCardProps {
  title: string;
  oldLabel: string;
  oldItems: string[];
  newLabel: string;
  newItems: string[];
  verdict?: string;
}

export const CompareSplitCard: React.FC<CompareSplitCardProps> = ({
  title,
  oldLabel,
  oldItems,
  newLabel,
  newItems,
  verdict,
}) => {
  const frame = useCurrentFrame();
  const pOld = ramp(frame, 0, 14);
  const pNew = ramp(frame, 10, 16);

  return (
    <div style={{ background: PALETTE.bg, borderRadius: 20, padding: "44px 40px", border: `2px solid ${PALETTE.line}`, display: "flex", flexDirection: "column", gap: 24 }}>
      <div style={{ fontSize: 48, fontWeight: 900, color: PALETTE.ink }}>{title}</div>
      <div style={{ background: PALETTE.surface, border: `1.5px solid ${PALETTE.line}`, borderRadius: 12, padding: "26px 30px", opacity: 0.35 + 0.65 * pOld }}>
        <div style={{ fontSize: 24, fontWeight: 700, color: PALETTE.muted, marginBottom: 14 }}>{oldLabel}</div>
        {oldItems.slice(0, 3).map((item, i) => (
          <div key={i} style={{ fontSize: 27, color: PALETTE.muted, lineHeight: 1.5, marginBottom: 8 }}>× {item}</div>
        ))}
      </div>
      <div style={{ background: PALETTE.bg, border: `2px solid ${PALETTE.ink}`, borderLeft: `10px solid ${PALETTE.accent}`, borderRadius: 12, padding: "26px 30px", opacity: pNew, transform: `translateY(${(1 - pNew) * 20}px)` }}>
        <div style={{ fontSize: 24, fontWeight: 800, color: PALETTE.accent, marginBottom: 14 }}>{newLabel}</div>
        {newItems.slice(0, 3).map((item, i) => (
          <div key={i} style={{ fontSize: 28, fontWeight: 700, color: PALETTE.ink, lineHeight: 1.5, marginBottom: 8 }}>✓ {item}</div>
        ))}
      </div>
      {verdict ? (
        <div style={{ background: PALETTE.accentSoft, color: PALETTE.accent, padding: "18px 24px", borderRadius: 10, fontSize: 26, fontWeight: 800, textAlign: "center" }}>
          {verdict}
        </div>
      ) : null}
    </div>
  );
};
