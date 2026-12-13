import React, { createContext, useContext } from 'react';
import { useCurrentFrame, useVideoConfig, interpolate, Easing } from 'remotion';

export type Camera2DPreset =
  | 'establishing_pan'
  | 'tracking_follow'
  | 'dialogue_drift'
  | 'slow_push_in'
  | 'crane_tilt'
  | 'dutch_tension';

interface CameraState {
  panX: number;
  panY: number;
  zoom: number;
  rotateDeg: number;
  shakeX: number;
  shakeY: number;
}

const Camera2DContext = createContext<CameraState>({
  panX: 0,
  panY: 0,
  zoom: 1,
  rotateDeg: 0,
  shakeX: 0,
  shakeY: 0,
});

export interface Cinema2DCameraRigProps {
  preset?: Camera2DPreset;
  durationInFrames: number;
  fromX?: number;
  toX?: number;
  fromY?: number;
  toY?: number;
  fromZoom?: number;
  toZoom?: number;
  /** Optional focal center X/Y as percentages (e.g. '50% 42%') */
  transformOrigin?: string;
  /** Subtle living handheld drift strength (0 = tripod, 1 = subtle handheld) */
  handheldStrength?: number;
  /** Exact local frames where damped impact shake triggers (e.g. table slam) */
  impactFrames?: number[];
  impactStrength?: number;
  children: React.ReactNode;
}

export const Cinema2DCameraRig: React.FC<Cinema2DCameraRigProps> = ({
  preset = 'dialogue_drift',
  durationInFrames,
  fromX = 0,
  toX = 0,
  fromY = 0,
  toY = 0,
  fromZoom = 1.0,
  toZoom = 1.08,
  transformOrigin = '50% 50%',
  handheldStrength = 0.65,
  impactFrames = [],
  impactStrength = 14,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;

  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: preset === 'crane_tilt' ? Easing.inOut(Easing.cubic) : Easing.out(Easing.quad),
  });

  let panX = interpolate(progress, [0, 1], [fromX, toX]);
  let panY = interpolate(progress, [0, 1], [fromY, toY]);
  let zoom = interpolate(progress, [0, 1], [fromZoom, toZoom]);
  let rotateDeg = preset === 'dutch_tension' ? interpolate(progress, [0, 1], [0, 3.2]) : 0;

  // Living micro-handheld breathing (deterministic sinusoids)
  if (handheldStrength > 0) {
    panX += Math.sin(t * 1.9) * 2.4 * handheldStrength;
    panY += Math.cos(t * 1.45) * 2.0 * handheldStrength;
    rotateDeg += Math.sin(t * 1.1) * 0.22 * handheldStrength;
  }

  // Damped exponential impact shake
  let shakeX = 0;
  let shakeY = 0;
  for (const impF of impactFrames) {
    const dt = frame - impF;
    if (dt >= 0 && dt <= 10) {
      const decay = Math.exp(-dt * 0.42);
      shakeX += Math.sin(dt * 2.9) * impactStrength * decay;
      shakeY += Math.cos(dt * 3.7) * impactStrength * 0.75 * decay;
    }
  }

  return (
    <Camera2DContext.Provider value={{ panX, panY, zoom, rotateDeg, shakeX, shakeY }}>
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          overflow: 'hidden',
          backgroundColor: '#0A0B10',
          transformOrigin,
        }}
      >
        {children}
      </div>
    </Camera2DContext.Provider>
  );
};

/**
 * Multi-Plane Parallax Layer Container
 * depth: 0.15 (sky), 0.55 (architecture), 0.85 (props), 1.0 (characters), 1.35 (foreground)
 */
export const ParallaxPlane2D: React.FC<{
  depth?: number;
  blurPx?: number;
  children: React.ReactNode;
}> = ({ depth = 1.0, blurPx = 0, children }) => {
  const cam = useContext(Camera2DContext);
  const dx = (cam.panX + cam.shakeX) * depth;
  const dy = (cam.panY + cam.shakeY) * depth;
  const planeZoom = 1 + (cam.zoom - 1) * (0.45 + 0.55 * depth);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        transform: `translate3d(${dx}px, ${dy}px, 0) scale(${planeZoom}) rotate(${cam.rotateDeg}deg)`,
        filter: blurPx > 0 ? `blur(${blurPx}px)` : undefined,
        willChange: 'transform',
        pointerEvents: 'none',
      }}
    >
      {children}
    </div>
  );
};

/**
 * Fast 6-8 Frame Foreground Occluder Wipe (zero sluggish black stalls!)
 */
export const FastForegroundWipe2D: React.FC<{
  startFrame: number;
  durationFrames?: number;
  direction?: 'left' | 'right';
  color?: string;
}> = ({ startFrame, durationFrames = 7, direction = 'left', color = '#090A10' }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame || frame > startFrame + durationFrames) return null;

  const p = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.quad),
  });
  const translateX = direction === 'left' ? interpolate(p, [0, 1], [110, -110]) : interpolate(p, [0, 1], [-110, 110]);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        zIndex: 90,
        transform: `translateX(${translateX}%) skewX(-6deg)`,
        background: `linear-gradient(90deg, transparent 0%, ${color} 15%, ${color} 85%, transparent 100%)`,
      }}
    />
  );
};
