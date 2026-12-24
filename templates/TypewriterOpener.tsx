import React from "react";
import { useCurrentFrame } from "remotion";
import { PALETTE, ramp } from "./motion";

interface TypewriterOpenerProps {
  eyebrow?: string;
  headline: string;
  subline: string;
  accentBadge?: string;
}

export const TypewriterOpener: React.FC<TypewriterOpenerProps> = ({
  eyebrow = "AI 实测前瞻",
  headline,
  subline,
  accentBadge,
}) => {
  const frame = useCurrentFrame();
  // Frame-0 invariant: at least first 6 chars + badge are ALWAYS visible on frame 0 (zero empty intro).
  const minVisible = Math.min(headline.length, 6);
  const shownCount = Math.max(minVisible, Math.min(headline.length, Math.floor(minVisible + frame * 0.85)));
  const subP = ramp(frame, 4, 18);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 28, padding: "48px 42px", background: PALETTE.bg, borderRadius: 20, border: `2px solid ${PALETTE.line}`, borderTop: `10px solid ${PALETTE.accent}` }}>
      <div style={{ display: "flex", alignItems: "center", gap: 12, fontSize: 26, fontWeight: 700, color: PALETTE.muted }}>
        <span style={{ width: 12, height: 12, borderRadius: 2, background: PALETTE.accent, display: "inline-block" }} />
        <span>{eyebrow}</span>
        {accentBadge ? (
          <span style={{ marginLeft: "auto", background: PALETTE.accentSoft, color: PALETTE.accent, padding: "6px 14px", borderRadius: 999, fontSize: 22 }}>
            {accentBadge}
          </span>
        ) : null}
      </div>
      <div style={{ fontSize: 78, fontWeight: 900, lineHeight: 1.18, color: PALETTE.ink, letterSpacing: "-0.025em" }}>
        {headline.slice(0, shownCount)}
      </div>
      <div style={{ fontSize: 32, lineHeight: 1.5, color: PALETTE.muted, opacity: 0.4 + 0.6 * subP, transform: `translateY(${(1 - subP) * 18}px)` }}>
        {subline}
      </div>
    </div>
  );
};
