import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

interface BarRow {
  label: string;
  valueLabel: string;
  pct: number;
  highlight?: boolean;
}

export const ProgressBarCompare: React.FC<{ title: string; source: string; rows: BarRow[] }> = ({
  title,
  source,
  rows,
}) => {
  const frame = useCurrentFrame();
  return (
    <div style={{ background: PALETTE.bg, borderRadius: 20, padding: "46px 42px", border: `2px solid ${PALETTE.line}`, display: "flex", flexDirection: "column", gap: 28 }}>
      <div style={{ fontSize: 46, fontWeight: 900, color: PALETTE.ink }}>{title}</div>
      {rows.map((row, idx) => {
        const p = ramp(frame, idx * 8, 22);
        const w = Math.max(4, Math.min(100, row.pct)) * p;
        return (
          <div key={idx} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 26, fontWeight: 700, color: row.highlight ? PALETTE.accent : PALETTE.ink }}>
              <span>{row.label}</span>
              <span style={{ fontVariantNumeric: "tabular-nums" }}>{row.valueLabel}</span>
            </div>
            <div style={{ height: 22, background: PALETTE.surface, borderRadius: 999, border: `1px solid ${PALETTE.line}`, overflow: "hidden" }}>
              <div style={{ height: "100%", width: `${w}%`, background: row.highlight ? PALETTE.accent : "#71717A", borderRadius: 999 }} />
            </div>
          </div>
        );
      })}
      <div style={{ fontSize: 22, color: PALETTE.muted, borderTop: `1px solid ${PALETTE.line}`, paddingTop: 14 }}>{source}</div>
    </div>
  );
};
