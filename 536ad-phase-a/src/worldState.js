export const FPS = 30,
  TOTAL_FRAMES = timeline.end,
  YAW = bible.layouts.lane.axis;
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
import { timeline } from "./edit.js";
import { bible } from "./presets.js";
import { PRESETS } from "./presets.js";
export { timeline };
export const indoor = (shot) => ["hearth", "granary"].includes(shot.set);
export const shotAt = (f) =>
  timeline.shots.find((s) => f >= s.start && f < s.end);
export const ground = (shot, x, z) =>
  indoor(shot) ? 0 : getTerrainHeight(x, z);
export const sizeOf = (name) => bible.characters[name]?.scale ?? 1;
export const stepLength = (s) =>
  s.motif === "drag" ? 0.29 : s.actor === "Livia" ? 0.32 : 0.466;
export function gait(s, f) {
  let length = stepLength(s),
    start = -length * s.steps * 0.5,
    d = s.strideFrames,
    elapsed = Math.max(0, f - s.start),
    n = Math.min(s.steps, Math.floor(elapsed / d)),
    phase = n === s.steps ? 0 : (elapsed % d) / d;
  let at = (k) => start + k * length - (k === s.steps ? 0.14 : 0);
  let p = at(n),
    from = at(n - 1),
    to = at(n + 1),
    u = smooth(0.055, 0.997, phase);
  let feet = [
    { s: p, lift: 0 },
    { s: mix(from, to, u), lift: 0.092 * sin(PI * u) },
  ];
  if (n % 2) feet.reverse();
  let root = mix(
    (from + p) * 0.5,
    (p + to) * 0.5,
    n === s.steps - 1 ? phase * (1 + phase - phase * phase) : phase,
  );
  return {
    feet,
    root,
    swing:
      cos((n + phase) * PI) * (1 - smooth(s.steps - 0.72, s.steps, n + phase)),
    travel: sin(phase * PI),
  };
}
export function markers() {
  const events = [];
  for (const s of timeline.shots) {
    const add = (frame, type, more = {}) =>
      events.push({
        frame,
        seconds: frame / FPS,
        type,
        act: s.act,
        shot: s.title,
        ...more,
      });
    for (let k = 0; k <= s.steps; k++) {
      const frame = s.start + k * s.strideFrames,
        foot = gait(s, frame).feet[k % 2],
        { x, z } = lane(foot.s);
      add(frame, "heel_strike", {
        side: k % 2 ? "far" : "near",
        x,
        z,
        y: ground(s, x, z),
        actor: s.actor,
      });
    }
    for (let f of s.impacts) add(f, "door_impact");
    if (s.gust) add(s.start + 36, "wind_gust");
  }
  return events.sort((a, b) => a.frame - b.frame);
}
export const events = markers();
const weatherKeys = Object.keys(PRESETS.ASH_VEIL);
function colorBlend(a, b, u) {
  let x = parseInt(a.slice(1), 16),
    y = parseInt(b.slice(1), 16);
  return (
    "#" +
    [16, 8, 0]
      .map((k) =>
        Math.round(mix((x >> k) & 255, (y >> k) & 255, u))
          .toString(16)
          .padStart(2, "0"),
      )
      .join("")
  );
}
export class WorldState {
  constructor() {
    this.override = "AUTO";
    // Integrate once to avoid multiplying a changing velocity by global time.
    this.falls = new Float64Array(TOTAL_FRAMES);
    for (let f = 1; f < TOTAL_FRAMES; f++)
      this.falls[f] = this.falls[f - 1] + this.weather(f).fall / FPS;
  }
  weather(frame) {
    let s = shotAt(Math.max(0, frame)),
      p = PRESETS[this.override] || PRESETS[s.weatherPreset];
    if (this.override !== "AUTO" || !s.start) return p;
    let a = PRESETS[shotAt(s.start - 1).weatherPreset],
      u = smooth(0, 36, frame - s.start);
    if (
      a === p ||
      u === 1 ||
      indoor(s) !== indoor(shotAt(s.start - 1)) ||
      !["S20", "S45", "S92"].includes(s.id)
    )
      return p;
    let q = {};
    for (let k of weatherKeys)
      q[k] =
        typeof p[k] === "string"
          ? colorBlend(a[k], p[k], u)
          : mix(a[k], p[k], u);
    q.color = parseInt(
      colorBlend(
        "#" + a.color.toString(16).padStart(6, "0"),
        "#" + p.color.toString(16).padStart(6, "0"),
        u,
      ).slice(1),
      16,
    );
    q.amount = Math.round(q.amount);
    return q;
  }
  windVector(f) {
    let t = f / FPS,
      s = shotAt(Math.max(0, f)),
      w = this.weather(f).wind;
    if (s.gust) w += 0.88 * exp(-(((f - s.start - 36) / 14) ** 2));
    return {
      x:
        s.scene.wind[0] *
        w *
        (0.82 + 0.21 * sin(2 * t) + 0.16 * sin(5 * t + 0.9)),
      z: w * s.scene.wind[1] * (1 + 0.22 * sin(1.75 * t)),
    };
  }
  sample(frame) {
    let shot = shotAt(frame),
      local = frame - shot.start,
      t = frame / FPS,
      p = this.weather(frame),
      u = Math.min(1, local / (shot.activity - 1));
    let flicker = 0.91 + 0.079 * sin(t * 13) + 0.065 * sin(21 * t + 0.21);
    let hearth = {
      x: -1.25,
      y: 0.72,
      z: 0.85,
      power: (indoor(shot) ? 4.2 : 0.06) * flicker,
    };
    const angle = shot.scene.angle,
      farewell = shot.motif === "shadow" ? smooth(0.04, 0.42, u) : 1;
    const sun = {
      color: p.sun,
      power:
        p.key *
        (1 - p.dim * (shot.id === "S20" ? smooth(0, 1, u) : 1)) *
        shot.scene.level *
        (indoor(shot) ? 0.75 : 1) *
        (0.09 + 0.91 * farewell),
      angle,
    };
    return {
      frame,
      fall: this.override === "AUTO" ? this.falls[frame] : p.fall * t,
      poseFrame: frame - (frame % 2),
      shot,
      local,
      t,
      u,
      p,
      hearth,
      sun,
      fade: u,
      wind: this.windVector(frame),
      weather: this.override === "AUTO" ? shot.weatherPreset : this.override,
      world: this,
    };
  }
}
