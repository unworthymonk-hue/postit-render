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

/**
 * 3-Pass Optical Bloom Halo (World-Space SVG component — render INSIDE ParallaxPlane2D!)
 */
export const BloomHalo2D: React.FC<{
  cx: number;
  cy: number;
  radius?: number;
  color?: string;
  intensity?: number;
  flicker?: boolean;
}> = ({ cx, cy, radius = 90, color = '#FFB85C', intensity = 0.85, flicker = false }) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const f = flicker ? 0.88 + Math.sin(frame * 1.8) * 0.1 : 1;

  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={intensity * f}>
      <defs>
        <radialGradient id={`bh-${uid}`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#FFF9EB" stopOpacity={0.92} />
          <stop offset="22%" stopColor={color} stopOpacity={0.62} />
          <stop offset="58%" stopColor={color} stopOpacity={0.22} />
          <stop offset="100%" stopColor={color} stopOpacity={0} />
        </radialGradient>
      </defs>
      <circle cx={cx} cy={cy} r={radius * 1.45} fill={`url(#bh-${uid})`} />
      <circle cx={cx} cy={cy} r={radius * 0.55} fill={`url(#bh-${uid})`} opacity={0.75} />
    </g>
  );
};

/**
 * Gaussian-Feathered Soft Volumetric Light Shaft (ZERO hard laser edges!)
 * Render INSIDE the same ParallaxPlane2D as its lamp/streetlamp so zooms stay 100% locked.
 */
export const SoftVolumetricBeam2D: React.FC<{
  x: number;
  y: number;
  topWidth?: number;
  bottomWidth?: number;
  length?: number;
  color?: string;
  opacity?: number;
  blurStdDev?: number;
  flicker?: boolean;
}> = ({
  x,
  y,
  topWidth = 64,
  bottomWidth = 520,
  length = 760,
  color = '#FFBE6B',
  opacity = 0.44,
  blurStdDev = 26,
  flicker = false,
}) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const f = flicker ? 0.9 + Math.sin(frame * 1.6) * 0.08 : 1;

  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={opacity * f}>
      <defs>
        <filter id={`vb-blur-${uid}`} x="-40%" y="-20%" width="180%" height="140%">
          <feGaussianBlur stdDeviation={blurStdDev} />
        </filter>
        <linearGradient id={`vb-grad-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#FFF4D8" stopOpacity={0.95} />
          <stop offset="28%" stopColor={color} stopOpacity={0.52} />
          <stop offset="72%" stopColor={color} stopOpacity={0.14} />
          <stop offset="100%" stopColor={color} stopOpacity={0} />
        </linearGradient>
      </defs>
      <polygon
        points={`${x - topWidth * 0.5},${y} ${x + topWidth * 0.5},${y} ${x + bottomWidth * 0.5},${y + length} ${x - bottomWidth * 0.5},${y + length}`}
        fill={`url(#vb-grad-${uid})`}
        filter={`url(#vb-blur-${uid})`}
      />
    </g>
  );
};

/**
 * Blurred Elliptical Floor / Tabletop / Wet-Asphalt Light Pool (World-Space!)
 */
export const SurfaceReflectionPool2D: React.FC<{
  cx: number;
  cy: number;
  rx: number;
  ry: number;
  color?: string;
  opacity?: number;
  blurStdDev?: number;
}> = ({ cx, cy, rx, ry, color = '#FFBE6B', opacity = 0.42, blurStdDev = 14 }) => {
  const uid = useId().replace(/:/g, '');
  return (
    <g style={{ mixBlendMode: 'screen' }} opacity={opacity}>
      <defs>
        <filter id={`rp-blur-${uid}`} x="-40%" y="-40%" width="180%" height="180%">
          <feGaussianBlur stdDeviation={blurStdDev} />
        </filter>
        <radialGradient id={`rp-grad-${uid}`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#FFF4DC" stopOpacity={0.85} />
          <stop offset="50%" stopColor={color} stopOpacity={0.42} />
          <stop offset="100%" stopColor={color} stopOpacity={0} />
        </radialGradient>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={`url(#rp-grad-${uid})`} filter={`url(#rp-blur-${uid})`} />
    </g>
  );
};

const POST_GRADE_PRESETS: Record<
  Lighting2DMood,
  { multiplyColor: string; multiplyOpacity: number; gradeTint: string; vignetteStrength: number }
> = {
  rainy_street_noir: { multiplyColor: '#131D34', multiplyOpacity: 0.38, gradeTint: '#1C3054', vignetteStrength: 0.54 },
  warm_diner_night: { multiplyColor: '#23161B', multiplyOpacity: 0.34, gradeTint: '#4D2B1A', vignetteStrength: 0.50 },
  fluorescent_kitchen: { multiplyColor: '#29383B', multiplyOpacity: 0.14, gradeTint: '#CBEAF2', vignetteStrength: 0.28 },
  cozy_lamp_interior: { multiplyColor: '#1E1624', multiplyOpacity: 0.38, gradeTint: '#4D3520', vignetteStrength: 0.48 },
  midnight_bedroom_screen: { multiplyColor: '#0E1426', multiplyOpacity: 0.46, gradeTint: '#163854', vignetteStrength: 0.58 },
  golden_classroom: { multiplyColor: '#3A2B1C', multiplyOpacity: 0.14, gradeTint: '#FFE2A8', vignetteStrength: 0.26 },
  crimson_tension: { multiplyColor: '#4A0A12', multiplyOpacity: 0.52, gradeTint: '#801420', vignetteStrength: 0.62 },
  stormy_alley: { multiplyColor: '#101A28', multiplyOpacity: 0.42, gradeTint: '#243A52', vignetteStrength: 0.55 },
};

/**
 * Screen-Space Cinema Post-Grade, Radial Vignette & Subtle Cohesion Veil
 */
export const CinemaPostGrade2D: React.FC<{ mood: Lighting2DMood }> = ({ mood }) => {
  const cfg = POST_GRADE_PRESETS[mood];
  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 70 }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: cfg.multiplyColor,
          opacity: cfg.multiplyOpacity,
          mixBlendMode: 'multiply',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundColor: cfg.gradeTint,
          opacity: 0.14,
          mixBlendMode: 'soft-light',
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: `radial-gradient(circle at 50% 48%, transparent 48%, rgba(5, 4, 12, ${cfg.vignetteStrength}) 100%)`,
        }}
      />
    </div>
  );
};
