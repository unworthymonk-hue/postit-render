// Shared, deterministic world state. Every animated element reads from here.
export const FPS = 30;
export const TOTAL_FRAMES = 150;
export const HEARTH_POS = [-3.1, 0.6, -3.4];

const WIND_PHASE = 1.3;
// Sun direction (from the scene toward the sun). Side-lit: roughly 90 degrees off the camera's forward axis.
const SUN_RAW = [-0.9, 0.42, -0.36];
const SUN_LEN = Math.hypot(SUN_RAW[0], SUN_RAW[1], SUN_RAW[2]);
export const SUN_DIR = SUN_RAW.map((v) => v / SUN_LEN);

export function clamp(v, a, b) { return Math.min(b, Math.max(a, v)); }
export function lerp(a, b, t) { return a + (b - a) * t; }
export function smooth01(t) { const x = clamp(t, 0, 1); return x * x * (3 - 2 * x); }

// Seeded PRNG (mulberry32): same seed, same sequence, every run.
export function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(x, y, s) {
  let h = (x * 374761393 + y * 668265263 + s * 982451653) | 0;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}

export function valueNoise(x, y, seed = 0) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi, seed), b = hash2(xi + 1, yi, seed);
  const c = hash2(xi, yi + 1, seed), d = hash2(xi + 1, yi + 1, seed);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

export function fbm(x, y, seed = 0, octaves = 4) {
  let s = 0, amp = 0.5, f = 1;
  for (let i = 0; i < octaves; i++) {
    s += amp * valueNoise(x * f, y * f, seed + i);
    f *= 2;
    amp *= 0.5;
  }
  return s;
}

// Wind velocity at a frame. Every system (grass, cloak, ash, mist) samples this one function.
export function windVector(frame) {
  const t = frame / FPS;
  const vx = 0.8 + 0.5 * Math.sin(0.7 * t + WIND_PHASE) + 0.2 * Math.sin(1.9 * t);
  const vz = 0.15 * Math.cos(0.5 * t);
  return [vx, 0, vz];
}

// Closed-form integral of windVector: how far the gusts have carried things by a frame.
export function windDisplacement(frame) {
  const t = frame / FPS;
  const x = 0.8 * t
    - (0.5 / 0.7) * (Math.cos(0.7 * t + WIND_PHASE) - Math.cos(WIND_PHASE))
    - (0.2 / 1.9) * (Math.cos(1.9 * t) - 1);
  const z = (0.15 / 0.5) * Math.sin(0.5 * t);
  return [x, 0, z];
}

export const WorldState = {
  frame: 0,
  seed: 536,
  sun: { dir: SUN_DIR, color: [0.8, 0.85, 0.95], intensity: 1.7 },
  hearth: { pos: HEARTH_POS, color: [1, 0.55, 0.22], intensity: 0 },
  weather: 'ASH_VEIL',
  events: [], // precomputed gait events: footsteps and breath exhales
  windVector(frame = this.frame) { return windVector(frame); },
  windDisplacement(frame = this.frame) { return windDisplacement(frame); },
};
