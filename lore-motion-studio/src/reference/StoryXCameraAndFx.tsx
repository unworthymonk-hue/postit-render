import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

/**
 * Pure deterministic PRNG (NEVER use Math.random() inside Remotion components)
 */
export function seededRandom(seed: number): number {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
}

/**
 * Damped XY Impact Camera Shake Calculator
 */
export function computeImpactShake(
  frame: number,
  impactFrames: number[],
  intensity = 10
): { x: number; y: number } {
  let sx = 0;
  let sy = 0;
  for (const impactFrame of impactFrames) {
    const t = frame - impactFrame;
    if (t >= 0 && t <= 12) {
      const decay = Math.exp(-t * 0.35);
      sx += decay * Math.sin(t * 2.9) * intensity;
      sy += decay * Math.cos(t * 3.7) * intensity;
    }
  }
  return { x: sx, y: sy };
}

/**
 * Living Camera Wrapper: Continuous Ken Burns + Pan + Impact Shake
 */
export const CameraRig: React.FC<{
  durationInFrames: number;
  zoomFrom?: number;
  zoomTo?: number;
  panXFrom?: number;
  panXTo?: number;
  panYFrom?: number;
  panYTo?: number;
  impactFrames?: number[];
  shakeIntensity?: number;
  children: React.ReactNode;
}> = ({
  durationInFrames,
  zoomFrom = 1.0,
  zoomTo = 1.05,
  panXFrom = 0,
  panXTo = 0,
  panYFrom = 0,
  panYTo = 0,
  impactFrames = [],
  shakeIntensity = 9,
  children,
}) => {
  const frame = useCurrentFrame();
  const zoom = interpolate(frame, [0, durationInFrames], [zoomFrom, zoomTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const panX = interpolate(frame, [0, durationInFrames], [panXFrom, panXTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const panY = interpolate(frame, [0, durationInFrames], [panYFrom, panYTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const shake = computeImpactShake(frame, impactFrames, shakeIntensity);

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          width: "100%",
          height: "100%",
          transform: `translate3d(${panX + shake.x}px, ${panY + shake.y}px, 0) scale(${zoom})`,
          transformOrigin: "50% 50%",
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};

/**
 * Deterministic Atmospheric Layer: Rain, Embers, Dust, Billowing Smoke + Soft Vignette
 */
export const AtmosphereLayer: React.FC<{
  mode?: "none" | "rain" | "embers" | "dust";
  vignetteStrength?: number;
}> = ({ mode = "dust", vignetteStrength = 0.56 }) => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg viewBox="0 0 1920 1080" width="100%" height="100%">
        {mode === "rain" &&
          Array.from({ length: 65 }).map((_, i) => {
            const baseX = seededRandom(i * 11 + 1) * 2100;
            const speed = 28 + seededRandom(i * 17 + 2) * 18;
            const y = ((seededRandom(i * 23 + 3) * 1200 + frame * speed) % 1220) - 70;
            const x = baseX - y * 0.26;
            const len = 36 + seededRandom(i * 31 + 4) * 30;
            return (
              <line
                key={i}
                x1={x}
                y1={y}
                x2={x - len * 0.26}
                y2={y + len}
                stroke="#CBD5E1"
                strokeWidth={1.6}
                opacity={0.36}
                strokeLinecap="round"
              />
            );
          })}

        {mode === "embers" &&
          Array.from({ length: 40 }).map((_, i) => {
            const baseX = seededRandom(i * 13 + 7) * 1920;
            const speed = 3.2 + seededRandom(i * 19 + 5) * 4.5;
            const y = 1120 - ((seededRandom(i * 29 + 9) * 1150 + frame * speed) % 1180);
            const sway = Math.sin(frame * 0.08 + i) * 24;
            const r = 1.8 + seededRandom(i * 37 + 1) * 2.8;
            return (
              <circle
                key={i}
                cx={baseX + sway}
                cy={y}
                r={r}
                fill={i % 2 === 0 ? "#F59E0B" : "#EA580C"}
                opacity={0.72}
              />
            );
          })}

        {mode === "dust" &&
          Array.from({ length: 28 }).map((_, i) => {
            const x = (seededRandom(i * 41 + 3) * 1920 + frame * 0.45) % 1920;
            const y =
              seededRandom(i * 53 + 7) * 1080 + Math.sin(frame * 0.04 + i) * 14;
            const r = 1.4 + seededRandom(i * 61 + 2) * 2.2;
            return (
              <circle key={i} cx={x} cy={y} r={r} fill="#F5EEDB" opacity={0.22} />
            );
          })}
      </svg>

      {/* Master Soft Radial Vignette */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 54%, rgba(8,8,10,${vignetteStrength}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
