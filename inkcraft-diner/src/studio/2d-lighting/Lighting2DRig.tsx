import React, { useId } from 'react';
import { useCurrentFrame } from 'remotion';

export type Lighting2DMood =
  | 'rainy_street_noir'
  | 'warm_diner_night'
  | 'fluorescent_kitchen'
  | 'cozy_lamp_interior'
  | 'midnight_bedroom_screen'
  | 'golden_classroom'
  | 'crimson_tension'
  | 'stormy_alley';

export interface PracticalCone2D {
  x: number;
  y: number;
  spreadBottom: number;
  length: number;
  color: string;
  opacity?: number;
  flicker?: boolean;
}

export interface FloorLightPool2D {
  cx: number;
  cy: number;
  rx: number;
  ry: number;
  color: string;
  opacity?: number;
}

const MOOD_VEIL: Record<Lighting2DMood, { veilColor: string; veilOpacity: number; gradeColor: string }> = {
  rainy_street_noir: { veilColor: '#121B30', veilOpacity: 0.64, gradeColor: '#1D2F52' },
  warm_diner_night: { veilColor: '#21171C', veilOpacity: 0.50, gradeColor: '#4A2B1D' },
  fluorescent_kitchen: { veilColor: '#2E3B3E', veilOpacity: 0.20, gradeColor: '#CFE8F0' },
  cozy_lamp_interior: { veilColor: '#1F1824', veilOpacity: 0.54, gradeColor: '#4A3422' },
  midnight_bedroom_screen: { veilColor: '#0E1324', veilOpacity: 0.68, gradeColor: '#17364F' },
  golden_classroom: { veilColor: '#3B2E1E', veilOpacity: 0.18, gradeColor: '#FFE5B4' },
  crimson_tension: { veilColor: '#380A10', veilOpacity: 0.60, gradeColor: '#66141C' },
  stormy_alley: { veilColor: '#111A26', veilOpacity: 0.62, gradeColor: '#25384F' },
};

export const Lighting2DRig: React.FC<{
  mood: Lighting2DMood;
  cones?: PracticalCone2D[];
  pools?: FloorLightPool2D[];
  width?: number;
  height?: number;
}> = ({ mood, cones = [], pools = [], width = 1080, height = 1920 }) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const cfg = MOOD_VEIL[mood];

  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 40 }}>
      {/* Layer 1: Unified Multiply Darkness Veil */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: cfg.veilColor,
          opacity: cfg.veilOpacity,
          mixBlendMode: 'multiply',
        }}
      />

      {/* Layer 2: Volumetric Screen Light Cones & Elliptical Surface Pools */}
      <svg
        viewBox={`0 0 ${width} ${height}`}
        width="100%"
        height="100%"
        preserveAspectRatio="xMidYMid slice"
        style={{ position: 'absolute', inset: 0, mixBlendMode: 'screen' }}
      >
        <defs>
          {cones.map((c, idx) => (
            <linearGradient key={`cg-${idx}`} id={`cone-${uid}-${idx}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={c.color} stopOpacity={c.opacity ?? 0.58} />
              <stop offset="65%" stopColor={c.color} stopOpacity={(c.opacity ?? 0.58) * 0.25} />
              <stop offset="100%" stopColor={c.color} stopOpacity={0} />
            </linearGradient>
          ))}
          {pools.map((p, idx) => (
            <radialGradient key={`pg-${idx}`} id={`pool-${uid}-${idx}`} cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor={p.color} stopOpacity={p.opacity ?? 0.52} />
              <stop offset="55%" stopColor={p.color} stopOpacity={(p.opacity ?? 0.52) * 0.24} />
              <stop offset="100%" stopColor={p.color} stopOpacity={0} />
            </radialGradient>
          ))}
        </defs>

        {cones.map((c, idx) => {
          const flick = c.flicker ? 0.88 + Math.sin(frame * 1.7 + idx) * 0.08 : 1;
          return (
            <polygon
              key={`c-${idx}`}
              points={`${c.x - 28},${c.y} ${c.x + 28},${c.y} ${c.x + c.spreadBottom * 0.5},${c.y + c.length} ${c.x - c.spreadBottom * 0.5},${c.y + c.length}`}
              fill={`url(#cone-${uid}-${idx})`}
              opacity={flick}
            />
          );
        })}

        {pools.map((p, idx) => (
          <ellipse
            key={`p-${idx}`}
            cx={p.cx}
            cy={p.cy}
            rx={p.rx}
            ry={p.ry}
            fill={`url(#pool-${uid}-${idx})`}
          />
        ))}
      </svg>

      {/* Layer 3: Subtle Soft-Light Cinema Color Grade */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: cfg.gradeColor,
          opacity: 0.14,
          mixBlendMode: 'soft-light',
        }}
      />
    </div>
  );
};
