import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { seededRandom } from "../../utils/deterministic";
import { palette } from "../../theme/tokens";

export interface LightCone {
  x: number;       // apex x
  topW: number;
  bottomW: number;
  height: number;
  color: string;
  opacity?: number;
}

export interface AtmosphereProps {
  embers?: number;        // count of rising sparks
  dust?: number;          // count of drifting motes
  rain?: number;          // count of diagonal rain streaks
  cones?: LightCone[];
  seed?: number;
  vignette?: number;      // 0..1 darkness at edges
}

// Deterministic particles: every position is a pure function of frame + seed.
export const AtmosphereLayer: React.FC<AtmosphereProps> = ({
  embers = 0,
  dust = 0,
  rain = 0,
  cones = [],
  seed = 1,
  vignette = 0.62,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0, mixBlendMode: "screen" }}>
        <defs>
          {cones.map((c, i) => (
            <linearGradient key={`cg${i}`} id={`cone${seed}_${i}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={c.color} stopOpacity={c.opacity ?? 0.28} />
              <stop offset="100%" stopColor={c.color} stopOpacity={0} />
            </linearGradient>
          ))}
        </defs>
        {cones.map((c, i) => (
          <polygon
            key={`cone${i}`}
            points={`${c.x - c.topW / 2},0 ${c.x + c.topW / 2},0 ${c.x + c.bottomW / 2},${c.height} ${c.x - c.bottomW / 2},${c.height}`}
            fill={`url(#cone${seed}_${i})`}
          />
        ))}
        {Array.from({ length: dust }).map((_, i) => {
          const x = (seededRandom(seed * 100 + i) * width + Math.sin(t * 0.4 + i) * 40) % width;
          const y = (seededRandom(seed * 200 + i) * height - t * 18 + height * 4) % height;
          return <circle key={`d${i}`} cx={x} cy={y} r={1.5 + seededRandom(i) * 2} fill="#FFE9C2" opacity={0.5} />;
        })}
        {Array.from({ length: embers }).map((_, i) => {
          const life = (seededRandom(seed * 300 + i) + t * 0.22) % 1;
          const x = seededRandom(seed * 400 + i) * width + Math.sin(t * 2 + i) * 22;
          const y = height - life * height * 0.9;
          const o = Math.max(0, 1 - life) * 0.9;
          return <circle key={`e${i}`} cx={x} cy={y} r={2 + seededRandom(i + 7) * 2.5} fill={i % 2 ? palette.fire.mid : "#FFD166"} opacity={o} />;
        })}
        {Array.from({ length: rain }).map((_, i) => {
          const speed = 1400 + (i % 3) * 500;
          const x = (seededRandom(seed * 500 + i) * (width + 400) - 200 + t * speed * 0.25) % (width + 400) - 200;
          const y = ((seededRandom(seed * 600 + i) * height) + t * speed) % (height + 200) - 100;
          return (
            <line key={`r${i}`} x1={x} y1={y} x2={x - 14} y2={y + 52} stroke="#CFE6FF" strokeWidth={1.4} opacity={0.35} />
          );
        })}
      </svg>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(5,4,8,${vignette}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};
