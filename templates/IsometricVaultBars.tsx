import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface VaultBarDatum {
  label: string;
  value: number;
  highlight?: boolean;
}

interface IsometricVaultBarsProps {
  title: string;
  unit?: string;
  deltaNote?: string;
  bars: VaultBarDatum[];
}

/**
 * IsometricVaultBars v4.0 — True 3-face SVG isometric extruded bars (top / left / shaded right).
 */
export const IsometricVaultBars: React.FC<IsometricVaultBarsProps> = ({
  title,
  unit = "t",
  deltaNote = "",
  bars,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const maxV = Math.max(1, ...bars.map((b) => b.value));
  const bw = 96;
  const dx = 34;
  const dy = 20;
  const baseY = 500;
  const maxH = 310;
  const startX = 120;
  const stepX = 190;

  return (
    <div style={{ background: "#FAF9F6", padding: "48px 42px", fontFamily: "PingFang SC, Microsoft YaHei, sans-serif" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 20 }}>
        <div style={{ fontSize: 42, fontWeight: 900, color: "#0F1115" }}>{title}</div>
        {deltaNote ? <div style={{ fontFamily: "ui-monospace, Consolas, monospace", fontSize: 24, fontWeight: 800, color: "#C81E1E" }}>{deltaNote}</div> : null}
      </div>
      <svg viewBox="0 0 920 560" style={{ width: "100%", height: "auto" }}>
        {[0.25, 0.5, 0.75, 1].map((g) => (
          <line key={g} x1={60} y1={baseY - maxH * g} x2={870} y2={baseY - maxH * g} stroke="#E5E2DC" strokeDasharray="5 6" strokeWidth={1.5} />
        ))}
        <line x1={60} y1={baseY} x2={870} y2={baseY} stroke="#0F1115" strokeWidth={2} />
        {bars.slice(0, 4).map((b, i) => {
          const p = spring({ frame: Math.max(0, frame - i * 5), fps, config: { damping: 16, stiffness: 120 } });
          const h = Math.max(6, (b.value / maxV) * maxH * p);
          const x = startX + i * stepX;
          const yTop = baseY - h;
          const cFront = b.highlight ? "#C81E1E" : "#18181B";
          const cTop = b.highlight ? "#EF4444" : "#3F3F46";
          const cSide = b.highlight ? "#991B1B" : "#09090B";
          return (
            <g key={b.label}>
              <ellipse cx={x + bw / 2 + dx / 2} cy={baseY + 8} rx={bw * 0.65} ry={10} fill="rgba(15,17,21,0.08)" />
              <polygon points={`${x},${yTop} ${x + bw},${yTop} ${x + bw},${baseY} ${x},${baseY}`} fill={cFront} />
              <polygon points={`${x},${yTop} ${x + dx},${yTop - dy} ${x + bw + dx},${yTop - dy} ${x + bw},${yTop}`} fill={cTop} />
              <polygon points={`${x + bw},${yTop} ${x + bw + dx},${yTop - dy} ${x + bw + dx},${baseY - dy} ${x + bw},${baseY}`} fill={cSide} />
              <text x={x + bw / 2 + dx / 2} y={yTop - dy - 16} textAnchor="middle" fontFamily="Georgia, serif" fontSize={28} fontWeight={800} fill={b.highlight ? "#C81E1E" : "#0F1115"}>
                {Math.round(b.value * p)}{unit}
              </text>
              <text x={x + bw / 2} y={baseY + 42} textAnchor="middle" fontSize={24} fontWeight={700} fill="#52525B">
                {b.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
};
