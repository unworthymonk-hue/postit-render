import {Easing} from 'remotion';

export const FPS = 30;
export const clamp01 = (t: number) => Math.min(1, Math.max(0, t));
export const mix = (a: number, b: number, t: number) => a + (b - a) * t;

export const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);
export const easeIn = Easing.bezier(0.55, 0, 1, 0.45);

/** 0..1 progress of frame f between a and b with easing. */
export const seg = (
  f: number,
  a: number,
  b: number,
  ease: (t: number) => number = easeInOut
) => ease(clamp01((f - a) / (b - a)));

/** Deterministic pseudo-random in [0,1). Replaces Math.random (renders must be repeatable). */
export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};

/** Exponentially damped oscillation used for impact shakes. */
export const damped = (t: number, amp: number, k = 0.35, freq = 1.7) =>
  t < 0 ? 0 : amp * Math.exp(-t * k) * Math.cos(t * freq);

/**
 * Two-bone IK. Angles are returned in the rig's rotate() convention:
 * rotate(0) points straight down, positive = clockwise (limb swings backward when facing right).
 * bend = +1 keeps the elbow below the shoulder->target line.
 */
export function twoBone(
  sx: number,
  sy: number,
  tx: number,
  ty: number,
  l1: number,
  l2: number,
  bend = 1
) {
  const dx = tx - sx;
  const dy = ty - sy;
  const d = Math.hypot(dx, dy);
  const dd = Math.min(l1 + l2 - 0.01, Math.max(Math.abs(l1 - l2) + 0.01, d));
  const base = Math.atan2(dy, dx);
  const cosA = (l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd);
  const A = Math.acos(Math.min(1, Math.max(-1, cosA)));
  const a1 = base + bend * A;
  const ex = sx + l1 * Math.cos(a1);
  const ey = sy + l1 * Math.sin(a1);
  const a2 = Math.atan2(ty - ey, tx - ex);
  const U = (a1 * 180) / Math.PI - 90;
  const F = (a2 * 180) / Math.PI - 90 - U;
  return {U, F};
}
