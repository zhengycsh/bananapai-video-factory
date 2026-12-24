import React from "react";
import { interpolate, useCurrentFrame } from "remotion";

/**
 * GeoMap3DPro — Natural Earth 110m Public Domain 3D Tilted Flat World Map starter (MIT).
 * Consume `assets/countries-110m.json` via `topojson-client` + `d3-geo` (`geoNaturalEarth1`).
 * Never draw crude cartoon polygons to fake country borders.
 */
export interface MapHighlight {
  isoNumeric: string;
  label: string;
  color?: string;
}

export interface GeoMap3DProProps {
  title: string;
  subtitle?: string;
  highlights: MapHighlight[];
  svgPaths: Array<{ id: string; d: string; highlighted?: boolean; color?: string }>;
  durationFrames?: number;
}

export const GeoMap3DPro: React.FC<GeoMap3DProProps> = ({
  title,
  subtitle = "Natural Earth 110m · Public Domain",
  svgPaths,
  durationFrames = 120,
}) => {
  const frame = useCurrentFrame();
  const tilt = interpolate(frame, [0, 32], [52, 42], { extrapolateRight: "clamp" });
  const zoom = interpolate(frame, [0, durationFrames], [0.96, 1.05], { extrapolateRight: "clamp" });

  return (
    <div
      style={{
        width: "100%",
        height: "100%",
        background: "#FFFFFF",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "180px 84px 440px",
        fontFamily: "PingFang SC, Microsoft YaHei, sans-serif",
      }}
    >
      <div style={{ textAlign: "center", marginBottom: 42 }}>
        <div style={{ fontSize: 56, fontWeight: 900, color: "#111827", letterSpacing: -1 }}>{title}</div>
        <div style={{ fontSize: 24, color: "#6B7280", marginTop: 10 }}>{subtitle}</div>
      </div>
      <div
        style={{
          width: "100%",
          perspective: 1400,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <svg
          viewBox="0 0 960 500"
          style={{
            width: "100%",
            height: "auto",
            transform: `rotateX(${tilt}deg) scale(${zoom})`,
            transformStyle: "preserve-3d",
            filter: "drop-shadow(0 28px 28px rgba(17,24,39,0.14))",
          }}
        >
          {svgPaths.map((p) => (
            <path
              key={p.id}
              d={p.d}
              fill={p.highlighted ? p.color || "#DC2626" : "#E5E7EB"}
              stroke="#FFFFFF"
              strokeWidth={p.highlighted ? 1.2 : 0.6}
            />
          ))}
        </svg>
      </div>
    </div>
  );
};
