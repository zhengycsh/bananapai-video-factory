import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

interface BigNumberImpactProps {
  eyebrow?: string;
  label: string;
  targetNumber: number;
  prefix?: string;
  suffix?: string;
  decimals?: number;
  barRatio?: number;
  sourceNote: string;
  triggerFrame?: number;
}

/**
 * BigNumberImpact v4.0 — Economist / Keynote editorial hero metric.
 * Uses alabaster paper ground, tight serif tabular numerals, hairline rules, and a proportional track bar.
 */
export const BigNumberImpact: React.FC<BigNumberImpactProps> = ({
  eyebrow = "KEY FINDING",
  label,
  targetNumber,
  prefix = "",
  suffix = "%",
  decimals = 1,
  barRatio = 0.78,
  sourceNote,
  triggerFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({
    frame: Math.max(0, frame - triggerFrame),
    fps,
    config: { damping: 18, stiffness: 110, mass: 0.9 },
  });
  const current = (targetNumber * p).toFixed(decimals);
  const fillW = interpolate(p, [0, 1], [0, Math.max(0, Math.min(1, barRatio)) * 100]);

  return (
    <div
      style={{
        background: "#FAF9F6",
        borderTop: "3px solid #0F1115",
        borderBottom: "1.5px solid #E5E2DC",
        padding: "56px 52px 46px",
        display: "flex",
        flexDirection: "column",
        gap: 24,
        fontFamily: "PingFang SC, HarmonyOS Sans SC, Microsoft YaHei, sans-serif",
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
        <span style={{ width: 28, height: 3, background: "#C81E1E", display: "inline-block" }} />
        <span style={{ fontFamily: "ui-monospace, Consolas, monospace", fontSize: 20, fontWeight: 700, letterSpacing: "0.14em", color: "#C81E1E" }}>
          {eyebrow}
        </span>
      </div>
      <div style={{ fontSize: 34, fontWeight: 700, color: "#3F3F46", lineHeight: 1.3 }}>{label}</div>
      <div
        style={{
          fontFamily: "Georgia, Noto Serif SC, serif",
          fontSize: 148,
          fontWeight: 900,
          color: "#0F1115",
          lineHeight: 0.96,
          fontVariantNumeric: "tabular-nums",
          letterSpacing: "-0.04em",
        }}
      >
        {prefix}{current}{suffix}
      </div>
      <div style={{ width: "100%", height: 10, background: "#E5E2DC", borderRadius: 99, overflow: "hidden" }}>
        <div style={{ width: `${fillW}%`, height: "100%", background: "#C81E1E", borderRadius: 99 }} />
      </div>
      <div style={{ fontSize: 22, color: "#71717A", letterSpacing: "0.02em" }}>
        Source · {sourceNote}
      </div>
    </div>
  );
};
