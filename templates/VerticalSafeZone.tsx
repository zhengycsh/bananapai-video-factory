import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";

/**
 * Drop-in 9:16 (1440x2560 true 2K) WeChat Channels Safe-Zone wrapper.
 * Logical coordinates: 1080x1920 scaled by 1.3333x.
 * - Top forbidden bar: 0-152px
 * - Bottom caption/UI bar: 1515-1920px
 * - Right interaction rail: x > 930px
 * - Frame 0 MUST render full cover headline immediately (zero black/empty intro frames).
 */
export const SAFE_ZONE_LOGICAL = {
  width: 1080,
  height: 1920,
  capsuleTop: 162,
  cardTop: 254,
  cardBottom: 1332,
  subtitleTop: 1372,
  leftMargin: 64,
  rightMargin: 158,
} as const;

interface VerticalSafeZoneProps {
  chapterLabel?: string;
  subtitleText?: string;
  coverHeadline?: string;
  children: React.ReactNode;
}

export const VerticalSafeZone: React.FC<VerticalSafeZoneProps> = ({
  chapterLabel,
  subtitleText,
  coverHeadline,
  children,
}) => {
  const frame = useCurrentFrame();
  const scale = 1440 / 1080;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0F17", overflow: "hidden" }}>
      <div
        style={{
          width: SAFE_ZONE_LOGICAL.width,
          height: SAFE_ZONE_LOGICAL.height,
          transform: `scale(${scale})`,
          transformOrigin: "top left",
          position: "relative",
        }}
      >
        {chapterLabel ? (
          <div
            style={{
              position: "absolute",
              top: SAFE_ZONE_LOGICAL.capsuleTop,
              left: SAFE_ZONE_LOGICAL.leftMargin,
              padding: "8px 18px",
              borderRadius: 999,
              backgroundColor: "rgba(255,255,255,0.92)",
              color: "#111827",
              fontSize: 24,
              fontWeight: 700,
            }}
          >
            {chapterLabel}
          </div>
        ) : null}

        <div
          style={{
            position: "absolute",
            top: SAFE_ZONE_LOGICAL.cardTop,
            left: SAFE_ZONE_LOGICAL.leftMargin,
            right: SAFE_ZONE_LOGICAL.rightMargin,
            height: SAFE_ZONE_LOGICAL.cardBottom - SAFE_ZONE_LOGICAL.cardTop,
            display: "flex",
            flexDirection: "column",
            justifyContent: "center",
          }}
        >
          {frame === 0 && coverHeadline ? (
            <div style={{ fontSize: 82, fontWeight: 900, lineHeight: 1.15, color: "#FFFFFF" }}>
              {coverHeadline}
            </div>
          ) : (
            children
          )}
        </div>

        {subtitleText ? (
          <div
            style={{
              position: "absolute",
              top: SAFE_ZONE_LOGICAL.subtitleTop,
              left: SAFE_ZONE_LOGICAL.leftMargin,
              right: SAFE_ZONE_LOGICAL.rightMargin,
              fontSize: 34,
              fontWeight: 700,
              lineHeight: 1.38,
              color: "#FFFFFF",
              textAlign: "center",
            }}
          >
            {subtitleText}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};
