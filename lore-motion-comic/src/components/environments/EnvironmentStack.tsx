import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { palette } from "../../theme/tokens";
import { seededRandom } from "../../utils/deterministic";

export type EnvPreset = "burningRowhouse" | "coldStreet" | "warmInterior";

export interface EnvironmentProps {
  preset: EnvPreset;
  cameraX?: number;
  bgBlurPx?: number;       // 0 wide, 6-10 close-up bokeh
  flashIntensity?: number; // 0..1 fire pulse
}

// Four depth planes with parallax factors from the forensic spec.
// L0 0.15x, L1 0.35x, L2 0.65x, L3 1.15x (foreground occluders above characters).
export const EnvironmentStack: React.FC<EnvironmentProps> = ({ preset, cameraX = 0, bgBlurPx = 0, flashIntensity = 0 }) => {
  const frame = useCurrentFrame();
  const flicker = 0.85 + Math.sin(frame * 0.9) * 0.08 + seededRandom(frame) * 0.07;
  const blur = bgBlurPx > 0 ? `blur(${bgBlurPx}px)` : "none";

  const sky = preset === "warmInterior"
    ? ["#2A1A10", "#4A2C18"]
    : preset === "coldStreet"
      ? [palette.nightSky[0], palette.nightSky[2]]
      : ["#1A0E0A", "#3A1A10"];

  return (
    <AbsoluteFill style={{ background: sky[0] }}>
      <AbsoluteFill style={{ transform: `translateX(${cameraX * 0.15}px)`, filter: blur }}>
        <svg width="1920" height="1080" viewBox="0 0 1920 1080">
          <defs>
            <linearGradient id={`sky-${preset}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={sky[0]} />
              <stop offset="100%" stopColor={sky[1]} />
            </linearGradient>
          </defs>
          <rect width="1920" height="1080" fill={`url(#sky-${preset})`} />
          {preset === "burningRowhouse" && (
            <circle cx="1480" cy="200" r="90" fill="#F3E3B8" opacity={0.25} />
          )}
        </svg>
      </AbsoluteFill>

      {/* L1 far horizon, 0.35x */}
      <AbsoluteFill style={{ transform: `translateX(${cameraX * 0.35}px)`, filter: blur }}>
        <svg width="1920" height="1080" viewBox="0 0 1920 1080">
          <path d="M0 700 L140 600 L260 660 L420 560 L560 640 L740 580 L900 650 L1060 590 L1240 670 L1400 600 L1560 660 L1720 580 L1920 650 L1920 1080 L0 1080 Z" fill="#1B1420" opacity={0.85} />
          {preset !== "warmInterior" && Array.from({ length: 28 }).map((_, i) => (
            <rect key={i} x={40 + i * 66} y={640 + (i % 4) * 16} width="10" height="14" fill="#FFB067" opacity={0.25 + seededRandom(i) * 0.3} />
          ))}
        </svg>
      </AbsoluteFill>

      {/* L2 midground set, 0.65x */}
      <AbsoluteFill style={{ transform: `translateX(${cameraX * 0.65}px)`, filter: blur }}>
        <svg width="1920" height="1080" viewBox="0 0 1920 1080">
          {preset === "burningRowhouse" && (
            <g>
              <rect x="380" y="260" width="380" height="640" fill="#4A1E14" stroke="#12100E" strokeWidth={2.5} />
              {[0, 1, 2].map((r) => [0, 1].map((c) => (
                <rect key={`${r}${c}`} x={420 + c * 160} y={310 + r * 170} width="90" height="110"
                  fill={`rgba(255,${120 + r * 30},40,${(0.7 + flicker * 0.3).toFixed(2)})`} stroke="#12100E" strokeWidth={1.75} />
              )))}
              <path d="M360 260 L570 200 L780 260 Z" fill="#2A1A14" stroke="#12100E" strokeWidth={2.5} />
              <rect x="800" y="380" width="260" height="520" fill="#3B2118" stroke="#12100E" strokeWidth={2.5} />
              <rect x="840" y="430" width="70" height="90" fill={`rgba(255,160,60,${flicker.toFixed(2)})`} stroke="#12100E" strokeWidth={1.75} />
            </g>
          )}
          {preset === "coldStreet" && (
            <g>
              <rect x="0" y="820" width="1920" height="260" fill="#0E1624" />
              <rect x="1500" y="260" width="10" height="560" fill="#1B2432" />
              <circle cx="1505" cy="260" r="26" fill="#BFE6FF" opacity={0.9} />
              <polygon points="1480,280 1530,280 1700,820 1310,820" fill="#7DD3FC" opacity={0.08} />
            </g>
          )}
          {preset === "warmInterior" && (
            <g>
              <rect x="0" y="0" width="1920" height="1080" fill="#2E1C12" />
              <rect x="180" y="200" width="320" height="260" fill="#1F130C" stroke="#12100E" strokeWidth={2.5} />
              <rect x="1260" y="180" width="420" height="300" fill="#3F2516" stroke="#12100E" strokeWidth={2.5} />
              <circle cx="1450" cy="200" r="60" fill="#F59E0B" opacity={0.6} />
            </g>
          )}
        </svg>
      </AbsoluteFill>

      {/* L3 foreground occluders, 1.15x, drawn above characters by the scene */}
      <AbsoluteFill style={{ transform: `translateX(${cameraX * 1.15}px)`, filter: blur, pointerEvents: "none" }}>
        <svg width="1920" height="1080" viewBox="0 0 1920 1080">
          {Array.from({ length: 16 }).map((_, i) => (
            <path key={i} d={`M${i * 130 - 20} 1080 Q${i * 130 + 10} ${980 - seededRandom(i) * 60} ${i * 130 + 30} 1080 Z`} fill="#050406" opacity={0.7} />
          ))}
        </svg>
      </AbsoluteFill>

      {preset === "burningRowhouse" && flashIntensity > 0 && (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 60% 60%, rgba(255,122,26,${flashIntensity * 0.25}), transparent 60%)`, mixBlendMode: "screen" }} />
      )}
    </AbsoluteFill>
  );
};
