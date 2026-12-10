export const INK = '#1b110f';
export const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => { const c = clamp(t); return c * c * (3 - 2 * c); };
/** eased 0..1 progress of frame f between frames a and b */
export const prog = (f: number, a: number, b: number) => ease((f - a) / (b - a));
/** keyframes: [[frame, value], ...] */
export const key = (f: number, k: [number, number][]) => {
  if (f <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++)
    if (f <= k[i][0]) return lerp(k[i - 1][1], k[i][1], prog(f, k[i - 1][0], k[i][0]));
  return k[k.length - 1][1];
};
/** deterministic pseudo-random 0..1 */
export const rand = (i: number) => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
export type P = [number, number];
/** two-bone IK. returns [joint, end] */
export const ik = (s: P, t: P, a: number, b: number, sign: number): [P, P] => {
  const dx = t[0] - s[0], dy = t[1] - s[1];
  const d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + 0.5, a + b - 0.5);
  const base = Math.atan2(dy, dx);
  const ang = base + sign * Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  return [[s[0] + a * Math.cos(ang), s[1] + a * Math.sin(ang)], [s[0] + d * Math.cos(base), s[1] + d * Math.sin(base)]];
};
/** tapered capsule path between two joints, with rounded caps */
export const capsule = (p: P, q: P, r1: number, r2: number) => {
  const th = Math.atan2(q[1] - p[1], q[0] - p[0]);
  const be = Math.acos(clamp((r1 - r2) / Math.max(1, Math.hypot(q[0] - p[0], q[1] - p[1])), -1, 1));
  const at = (c: P, r: number, a: number) => `${(c[0] + r * Math.cos(a)).toFixed(1)} ${(c[1] + r * Math.sin(a)).toFixed(1)}`;
  return `M${at(p, r1, th + be)} L${at(q, r2, th + be)} A${r2} ${r2} 0 ${2 * be > Math.PI ? 1 : 0} 0 ${at(q, r2, th - be)} L${at(p, r1, th - be)} A${r1} ${r1} 0 ${2 * be < Math.PI ? 1 : 0} 0 ${at(p, r1, th + be)}Z`;
};
