import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

interface BigNumberImpactProps {
  label: string;
  targetNumber: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  sourceNote: string;
  triggerFrame?: number;
}

export const BigNumberImpact: React.FC<BigNumberImpactProps> = ({
  label,
  targetNumber,
  prefix = "",
  suffix = "%",
  decimals = 1,
  sourceNote,
  triggerFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const p = ramp(frame, triggerFrame, 24);
  const current = (targetNumber * p).toFixed(decimals);

  return (
    <div style={{ background: PALETTE.bg, border: `2px solid ${PALETTE.line}`, borderLeft: `12px solid ${PALETTE.accent}`, borderRadius: 18, padding: "54px 48px", display: "flex", flexDirection: "column", gap: 22 }}>
      <div style={{ fontSize: 30, fontWeight: 700, color: PALETTE.muted }}>{label}</div>
      <div style={{ fontSize: 132, fontWeight: 900, color: PALETTE.accent, lineHeight: 1, fontVariantNumeric: "tabular-nums", letterSpacing: "-0.04em" }}>
        {prefix}{current}{suffix}
      </div>
      <div style={{ fontSize: 26, color: PALETTE.ink, borderTop: `1.5px solid ${PALETTE.line}`, paddingTop: 20 }}>
        来源：{sourceNote}
      </div>
    </div>
  );
};
