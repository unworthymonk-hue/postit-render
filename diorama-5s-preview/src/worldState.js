export const FPS = 30,
  TOTAL_FRAMES = 150,
  YAW = 0.24;
export const { sin, cos, PI, abs, exp } = Math;
export function mulberry32(seed) {
  return () => {
    let t = (seed += 0x6d2b79f5);
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function smooth(a, b, x) {
  let t = Math.max(0, Math.min(1, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
}
export const mix = (a, b, u) => a + (b - a) * u;
export const lane = (s) => ({ x: s * cos(YAW), z: -s * sin(YAW) });
export const lateral = (x, z) =>
  x * sin(YAW) + z * cos(YAW) + 0.13 * sin(x * 1.6);
export const STEP = 0.0625;
export function heightSample(x, z) {
  let d = lateral(x, z),
    a = abs(d);
  return (
    0.027 * x +
    0.035 * sin(1.8 * x + z) +
    0.014 * cos(3 * x - 4 * z) +
    smooth(0.14, 1.45, a) *
      (0.23 + 0.12 * sin(x * 1.6) * cos(z) + 0.05 * sin(3 * z + x)) -
    0.071 * exp(-64 * (a - 0.59) ** 2) +
    (0.002 + 0.012 * smooth(0.12, 0.5, a)) *
      (sin(x * 21 + z * 14) + 0.53 * cos(z * 36 - x * 8))
  );
}
// The grid is split from (0,1) to (1,0). Interpolate its actual triangles.
export function getTerrainHeight(x, z) {
  let i = Math.floor(x / STEP) * STEP,
    j = Math.floor(z / STEP) * STEP,
    u = (x - i) / STEP,
    v = (z - j) / STEP;
  let b = heightSample(i + STEP, j),
    c = heightSample(i, j + STEP);
  return u + v <= 1
    ? heightSample(i, j) * (1 - u - v) + u * b + v * c
    : heightSample(i + STEP, j + STEP) * (u + v - 1) +
        (1 - v) * b +
        (1 - u) * c;
}
export function floorAt(s) {
  let { x, z } = lane(s);
  return getTerrainHeight(x, z);
}
// Feet move in alternating arcs between fixed heel anchors. The last stride shortens.
export const strikes = [
  [-16, -2.1],
  [0, -1.65],
  [15, -1.18],
  [30, -0.7],
  [45, -0.22],
  [60, 0.26],
  [75, 0.74],
  [91, 1.17],
  [110, 1.48],
];
export function stride(frame) {
  let i = 1;
  while (i < strikes.length - 1 && frame >= strikes[i + 1][0]) i++;
  let [f, s] = strikes[i],
    [next, end] = strikes[i + 1] || [150, s];
  let u = (frame - f) / (next - f),
    v = frame >= 110 ? 0 : smooth(0.04, 0.985, u),
    walk = 1 - smooth(84, 110, frame);
  let feet = [s, mix(strikes[i - 1][1], end, v)].map((d, k) => ({
    s: d,
    y: floorAt(d) + (k ? 0.108 * sin(PI * v) : 0),
  }));
  if (i % 2 === 0) feet.reverse();
  let root = mix((strikes[i - 1][1] + s) / 2, (s + end) / 2, u);
  // Match the incoming speed at frame 91, then ease to zero velocity.
  if (frame >= 91) root = mix(0.955, 1.37, u * (1.3 + 0.4 * u - 0.7 * u * u));
  if (frame >= 110) root = 1.37;
  return {
    root,
    feet,
    walk,
    swing: walk * cos((i - 1 + u) * PI),
    bounce: walk * sin(PI * u),
    origin: { ...lane(root), y: floorAt(root) },
  };
}
export class WorldState {
  constructor(preset) {
    this.preset = preset;
  }
  windVector(frame) {
    let t = frame / FPS,
      w = this.preset.wind;
    return {
      x: -w * (0.75 + 0.23 * sin(t * 2.4) + 0.17 * sin(5.2 * t + 0.4)),
      z: w * 0.23 * sin(1.75 * t + 0.8),
    };
  }
  sample(frame) {
    let t = frame / FPS,
      p = this.preset,
      u = frame / 149,
      pose = stride(frame),
      fade = smooth(35, 149, frame);
    let targetX = pose.origin.x + 0.37 + 0.12 * u,
      camX = -1.79 + 3.59 * u + 0.007 * sin(t * 2.1);
    let camZ = 5.25 - 1.21 * u,
      heading = Math.atan2(targetX - camX, camZ - pose.origin.z);
    let angle = 97 + 1.4 * sin(0.8 * t),
      az = heading + (angle * PI) / 180;
    let sun = {
      angle,
      az,
      color: p.sun,
      power: p.key * (1 - p.dim * fade),
      direction: [sin(az), 0.39, -cos(az)],
    };
    return {
      frame,
      t,
      u,
      p,
      pose,
      sun,
      wind: this.windVector(frame),
      camX,
      camZ,
      targetX,
      fade,
      heading,
    };
  }
}
