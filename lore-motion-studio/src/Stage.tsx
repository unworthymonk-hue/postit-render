import React from "react";
import { AbsoluteFill } from "remotion";

/**
 * Every reference set, character, prop, map and SVG HUD element returns a bare <g>.
 * A <g> only draws inside an <svg>, so all vector content must live inside this stage.
 * HTML overlays (LocationBadge, SeriesWatermark, OpaqueChapterCard) stay outside it.
 */
export const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill>
    <svg
      width={1920}
      height={1080}
      viewBox="0 0 1920 1080"
      style={{ position: "absolute", left: 0, top: 0, overflow: "hidden" }}
    >
      {children}
    </svg>
  </AbsoluteFill>
);
