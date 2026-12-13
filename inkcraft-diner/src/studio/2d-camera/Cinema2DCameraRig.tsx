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
  transformOrigin: string;
}

const Camera2DContext = createContext<CameraState>({
  panX: 0,
  panY: 0,
  zoom: 1,
  rotateDeg: 0,
  shakeX: 0,
  shakeY: 0,
  transformOrigin: '50% 50%',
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
  transformOrigin?: string;
  handheldStrength?: number;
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

  if (handheldStrength > 0) {
    panX += Math.sin(t * 1.9) * 2.2 * handheldStrength;
    panY += Math.cos(t * 1.45) * 1.8 * handheldStrength;
    rotateDeg += Math.sin(t * 1.1) * 0.2 * handheldStrength;
  }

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
    <Camera2DContext.Provider value={{ panX, panY, zoom, rotateDeg, shakeX, shakeY, transformOrigin }}>
      <div
        style={{
          position: 'relative',
          width: '100%',
          height: '100%',
          overflow: 'hidden',
          backgroundColor: '#07080E',
        }}
      >
        {children}
      </div>
    </Camera2DContext.Provider>
  );
};

export const ParallaxPlane2D: React.FC<{
  depth?: number;
  blurPx?: number;
  children: React.ReactNode;
}> = ({ depth = 1.0, blurPx = 0, children }) => {
  const cam = useContext(Camera2DContext);
  const dx = (cam.panX + cam.shakeX) * depth;
  const dy = (cam.panY + cam.shakeY) * depth;
  const planeZoom = 1 + (cam.zoom - 1) * (0.55 + 0.45 * depth);

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        transformOrigin: cam.transformOrigin,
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

export const FastForegroundWipe2D: React.FC<{
  startFrame: number;
  durationFrames?: number;
  direction?: 'left' | 'right';
  color?: string;
}> = ({ startFrame, durationFrames = 7, direction = 'left', color = '#08090F' }) => {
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
