import React from "react";
import { useCurrentFrame } from "remotion";

interface MacroScaleBalanceProps {
  title: string;
  leftLabel: string;
  rightLabel: string;
  /** Positive tilts right side down, negative tilts left side down (degrees) */
  targetAngleDeg?: number;
}

/**
 * MacroScaleBalance v4.0 — Architectural fulcrum scale with damped spring physics & level hanging pans.
 */
export const MacroScaleBalance: React.FC<MacroScaleBalanceProps> = ({
  title,
  leftLabel,
  rightLabel,
  targetAngleDeg = -9,
}) => {
  const frame = useCurrentFrame();
  const t = Math.max(0, frame / 30);
  const damped = targetAngleDeg * (1 - Math.exp(-3.2 * t) * Math.cos(7.5 * t));
  const rad = (damped * Math.PI) / 180;
  const cx = 440;
  const cy = 220;
  const arm = 260;
  const lx = cx - Math.cos(rad) * arm;
  const ly = cy - Math.sin(rad) * arm;
  const rx = cx + Math.cos(rad) * arm;
  const ry = cy + Math.sin(rad) * arm;

  return (
    <div style={{ background: "#FAF9F6", padding: "48px 42px", fontFamily: "PingFang SC, Microsoft YaHei, sans-serif" }}>
      <div style={{ textAlign: "center", fontSize: 42, fontWeight: 900, color: "#0F1115", marginBottom: 16 }}>{title}</div>
      <svg viewBox="0 0 880 480" style={{ width: "100%", height: "auto" }}>
        {/* Pedestal & engraved pillar */}
        <rect x={310} y={426} width={260} height={18} rx={4} fill="#0F1115" />
        <rect x={428} y={220} width={24} height={210} fill="#18181B" />
        <polygon points="440,188 468,236 412,236" fill="#C81E1E" />
        {/* Beam */}
        <line x1={lx} y1={ly} x2={rx} y2={ry} stroke="#0F1115" strokeWidth={12} strokeLinecap="round" />
        <circle cx={cx} cy={cy} r={14} fill="#FAF9F6" stroke="#0F1115" strokeWidth={5} />
        {/* Left hanging pan (stays horizontal) */}
        <line x1={lx} y1={ly} x2={lx} y2={ly + 110} stroke="#52525B" strokeWidth={3} />
        <path d={`M ${lx - 86} ${ly + 110} Q ${lx} ${ly + 148} ${lx + 86} ${ly + 110}`} fill="#FFFFFF" stroke="#0F1115" strokeWidth={4} />
        <rect x={lx - 66} y={ly + 66} width={132} height={42} rx={4} fill="#18181B" />
        <text x={lx} y={ly + 95} textAnchor="middle" fontSize={22} fontWeight={700} fill="#FFFFFF">{leftLabel}</text>
        {/* Right hanging pan (stays horizontal) */}
        <line x1={rx} y1={ry} x2={rx} y2={ry + 110} stroke="#52525B" strokeWidth={3} />
        <path d={`M ${rx - 86} ${ry + 110} Q ${rx} ${ry + 148} ${rx + 86} ${ry + 110}`} fill="#FFFFFF" stroke="#C81E1E" strokeWidth={4} />
        <rect x={rx - 66} y={ry + 66} width={132} height={42} rx={4} fill="#C81E1E" />
        <text x={rx} y={ry + 95} textAnchor="middle" fontSize={22} fontWeight={700} fill="#FFFFFF">{rightLabel}</text>
      </svg>
    </div>
  );
};
