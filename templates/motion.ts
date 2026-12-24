import { Easing, interpolate } from "remotion";

export const CINEMA_EASE = Easing.bezier(0.22, 1, 0.36, 1);

export function ramp(frame: number, start: number, duration = 16): number {
  return interpolate(frame, [start, start + Math.max(1, duration)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: CINEMA_EASE,
  });
}

export const PALETTE = {
  bg: "#FFFFFF",
  surface: "#F8FAFC",
  ink: "#111827",
  muted: "#6B7280",
  line: "#E5E7EB",
  accent: "#DC2626",
  accentSoft: "#FEF2F2",
} as const;
