import { Kai, KaiPose, Mouth, Warden, RimFilter, Foot } from './rig';
import { Ridge, Bridge, Rain, Mist, Layer } from './bg';
import { INK, P, clamp, key, lerp, prog, rand } from './lib';

const GROUND = 940;
const Cam = ({ cx, cy, z, depth = 1, children }: { cx: number; cy: number; z: number; depth?: number; children: React.ReactNode }) => (
  <g transform={`translate(960 540) scale(${1 + (z - 1) * depth}) translate(${-(960 + (cx - 960) * depth)} ${-(540 + (cy - 540) * depth)})`}>{children}</g>
);
const Shadow = ({ x, y = GROUND, rx }: { x: number; y?: number; rx: number }) => <ellipse cx={x} cy={y} rx={rx} ry={rx * 0.13} fill="#05070a" fillOpacity="0.45" strokeOpacity="0.45" />;
const blinkAt = (f: number, list: number[]) => list.some((b) => f >= b && f < b + 3);

/* ── walk: planted foot is fixed in world space, so it cannot slide ── */
export const STEP = 100, CYCLE = 24, SPEED = (2 * STEP) / CYCLE;
const walkFoot = (f: number, offset: number): Foot => {
  const c = f / CYCLE + offset, k = Math.floor(c), p = c - k;
  const plant = (n: number) => SPEED * CYCLE * (n - offset) + STEP / 2;
  const body = SPEED * f;
  if (p < 0.5) return { x: plant(k) - body, y: 0, a: key(p, [[0, -12], [0.12, 0], [0.38, 0], [0.5, 18]]) };
  const t = (p - 0.5) * 2;
  return { x: lerp(plant(k), plant(k + 1), prog(t, 0, 1)) - body, y: -Math.sin(Math.PI * t) * 34, a: key(t, [[0, 18], [0.5, 8], [1, -12]]) };
};

/* ── shot 1: walk and eat ── */
const eatingPose = (f: number): KaiPose => {
  const bob = 7 * Math.cos((2 * Math.PI * (f - 3)) / 12);
  const sw = Math.sin((2 * Math.PI * f) / CYCLE);
  const rest: P = [66, -240 + bob], low: P = [62, -226 + bob], mouth: P = [84, -343 + bob];
  const up = key(f, [[0, 0], [18, 0], [32, 1], [40, 1], [52, 0], [101, 0]]);
  const dip = key(f, [[15, 0], [19, 1], [23, 0]]);
  const hand: P = [lerp(rest[0], mouth[0], up) + Math.sin(Math.PI * up) * 20, lerp(rest[1], mouth[1], up) + dip * (low[1] - rest[1])];
  const chewing = f >= 40 && f < 68;
  const m: Mouth = f < 28 ? 'closed' : f < 35 ? 'wide' : f < 40 ? 'bite' : chewing ? (Math.floor((f - 40) / 4) % 2 ? 'chewB' : 'chewA') : f < 80 ? 'closed' : 'frown';
  return {
    hip: [0, -185 + bob], lean: 5, headRot: key(f, [[26, 0], [33, 5], [37, 8], [42, 0], [68, 0], [73, 6], [79, -3], [86, 0]]) + sw * 1.2,
    feet: [walkFoot(f, 0.5), walkFoot(f, 0)], hand, farHand: [14 - sw * 52, -196 + bob - Math.abs(sw) * 10],
    face: { mouth: m, blink: blinkAt(f, [52, 90]) || (f >= 56 && f < 64), px: f >= 10 && f < 24 ? 3 : 0, py: f >= 10 && f < 24 ? 5 : 0, furrow: f > 82 ? 5 : 1, lift: chewing ? 3 : 0 },
    tuft: Math.sin((2 * Math.PI * (f - 4)) / 12) * 9, pack: Math.sin((2 * Math.PI * (f - 6)) / 12) * 3, prop: f < 37 ? 'ration' : 'bitten',
  };
};

/* ── shot 2: stop, eyes lead, head follows ── */
const stopPose = (f: number): KaiPose => {
  const t = f - 102;
  const settle = prog(t, 0, 10);
  const flinch = f >= 156 ? Math.exp(-(f - 156) * 0.16) : 0;
  const bob = key(f, [[102, 0], [108, 9], [116, 2]]) + Math.sin(f / 18) * 2 + flinch * 12;
  return {
    hip: [lerp(14, -4, settle) - flinch * 10, -188 + bob], lean: key(f, [[102, 6], [110, -7], [122, -2]]) - flinch * 6,
    headRot: key(f, [[116, 0], [120, 3], [136, -17]]),
    feet: [{ x: -38, y: 0, a: 0 }, { x: lerp(58, 46, settle), y: -Math.sin(Math.PI * clamp(t / 7)) * 14, a: key(f, [[102, -16], [109, 0]]) }],
    hand: [64, -212 + bob], farHand: [-34, -192 + bob],
    face: { mouth: f < 140 ? 'closed' : f < 170 ? 'o' : 'frown', px: key(f, [[111, 0], [113, 4]]), py: key(f, [[111, 0], [113, -7]]), furrow: f < 140 ? 3 : -5, lift: key(f, [[112, 0], [118, 6], [170, 6], [184, 0]]), blink: blinkAt(f, [159, 188]) },
    tuft: Math.sin(f / 8) * 5 + flinch * 14, pack: key(f, [[102, 0], [111, 7], [120, -3], [128, 0]]), prop: 'bitten',
  };
};

/* ── shot 3: swallow, narrow eyes, speak, raise the coin ── */
export const SYLLABLES: [number, number, Mouth][] = [[214, 221, 'o'], [222, 229, 'narrow'], [230, 237, 'wide'], [238, 245, 'o'], [246, 251, 'wide'], [252, 256, 'narrow'], [258, 268, 'wide']];
const speakPose = (f: number): KaiPose => {
  const breathe = Math.sin(f / 18) * 3;
  const up = key(f, [[228, 0], [244, 1.06], [250, 1]]), dip = key(f, [[224, 0], [229, 1], [236, 0]]);
  const hand: P = [lerp(52, 112, up), lerp(-218, -306, up) + dip * 14 + breathe];
  const syl = SYLLABLES.find(([a, b]) => f >= a && f < b);
  const stress = key(f, [[236, 0], [240, 1], [246, 0], [256, 0], [260, 1], [270, 0]]);
  return {
    hip: [0, -188 + breathe * 0.5], lean: 1, headRot: key(f, [[200, -4], [204, 5], [210, -2]]) + stress * 4,
    feet: [{ x: -40, y: 0, a: 0 }, { x: 44, y: 0, a: 0 }], hand, farHand: [-30, -194 + breathe],
    face: { mouth: syl ? syl[2] : f < 214 ? 'closed' : f < 274 ? 'closed' : 'smile', lid: key(f, [[204, 0], [212, 0.55]]), furrow: 9 + stress * 3, lift: -2 + stress * 5, px: 3, blink: blinkAt(f, [200, 272, 292]) },
    tuft: Math.sin(f / 9) * 5, pack: breathe * 0.3, prop: f < 228 ? 'bitten' : 'coin',
  };
};

export const poseAt = (f: number) => (f < 102 ? eatingPose(f) : f < 198 ? stopPose(f) : speakPose(f));

const World = ({ Bg, layers, cam, f, uid }: { Bg: typeof Ridge; layers: [Layer, number][]; cam: { cx: number; cy: number; z: number }; f: number; uid: string }) => (
  <>{layers.map(([l, d]) => <Cam key={l} {...cam} depth={d}><Bg layer={l} f={f} uid={uid} /></Cam>)}</>
);
const BACK: [Layer, number][] = [['sky', 0.12], ['far', 0.3], ['mid', 0.65], ['ground', 1]];

const Shot1 = ({ f, uid }: { f: number; uid: string }) => {
  const s = 1.25, x = 600 + SPEED * f * s;
  const cam = { cx: 960 + SPEED * f * s * 0.92, cy: 540, z: 1 };
  return (
    <g>
      <World Bg={Ridge} layers={BACK} cam={cam} f={f} uid={uid} />
      <Cam {...cam}>
        <Shadow x={x} rx={95} />
        <g filter={`url(#warm${uid})`}><g transform={`translate(${x} ${GROUND}) scale(${s})`}><Kai p={eatingPose(f)} uid={uid} /></g></g>
        {f >= 37 && f < 50 && [0, 1, 2].map((i) => <circle key={i} cx={x + (96 + i * 13) * s + (f - 37) * i} cy={GROUND - 325 * s + (f - 37) ** 2 * 1.4 + i * 9} r="5" fill="#e7b366" stroke={INK} strokeWidth="2" />)}
      </Cam>
      <Cam {...cam} depth={1.25}><Ridge layer="fore" f={f} /></Cam>
      <Rain f={f} />
    </g>
  );
};

const Shot2 = ({ f, uid }: { f: number; uid: string }) => {
  const t = prog(f, 116, 154);
  const hit = f - 156;
  const k = hit >= 0 && hit < 14 ? Math.exp(-hit * 0.3) : 0;
  const cam = { cx: lerp(560, 960, t) + Math.sin(hit * 2.7) * 22 * k, cy: lerp(730, 540, t) + Math.cos(hit * 3.4) * 28 * k, z: lerp(1.65, 1, t) };
  const lift = key(f, [[140, 0], [151, 105], [153, 112], [156, 0]]);
  return (
    <g>
      <World Bg={Bridge} layers={BACK} cam={cam} f={f} uid={uid} />
      <Cam {...cam}>
        <Mist f={f} uid={uid} />
        <Shadow x={560} rx={100} /><Shadow x={1370} rx={230} />
        <g filter={`url(#warm${uid})`}><g transform={`translate(560 ${GROUND}) scale(1.2)`}><Kai p={stopPose(f)} uid={uid} /></g></g>
        <g filter={`url(#cool${uid})`}><g transform={`translate(1400 ${GROUND}) scale(-1.2 1.2)`}><Warden breathe={Math.sin(f / 20) * 4} lift={lift} hem={Math.sin(f / 9) * 9} blink={blinkAt(f, [172])} /></g></g>
        {hit >= 0 && hit < 16 && Array.from({ length: 18 }, (_, i) => {
          const dir = i % 2 ? 1 : -1, vx = dir * (4 + rand(i) * 13), vy = -(9 + rand(i + 20) * 17);
          return <ellipse key={i} cx={1106 + vx * hit} cy={GROUND + vy * hit + 1.5 * hit * hit} rx="6" ry="10" fill="#c3d8ee" stroke={INK} strokeWidth="2" fillOpacity={1 - hit / 16} strokeOpacity={1 - hit / 16} />;
        })}
      </Cam>
      <Cam {...cam} depth={1.2}><g transform="translate(-110 0)"><Bridge layer="fore" f={f} /></g></Cam>
      <Rain f={f} />
    </g>
  );
};

const Shot3 = ({ f, uid }: { f: number; uid: string }) => {
  const focus = prog(f, 200, 218);
  const cam = { cx: 960, cy: lerp(540, 556, prog(f, 198, 300)), z: lerp(1, 1.07, prog(f, 198, 300)) };
  return (
    <g>
      <filter id={`bokeh${uid}`} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={Math.max(0.01, focus * 8)} /></filter>
      <filter id={`soft${uid}`} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={Math.max(0.01, focus * 2.5)} /></filter>
      <g filter={`url(#bokeh${uid})`}><World Bg={Bridge} layers={BACK} cam={cam} f={f} uid={uid} /><Mist f={f} uid={uid} /></g>
      <Cam {...cam}>
        <g filter={`url(#soft${uid})`}><g filter={`url(#warm${uid})`}><g transform="translate(1590 1340) scale(-1.85 1.85)"><Warden breathe={Math.sin(f / 20) * 4} hem={Math.sin(f / 9) * 7} /></g></g></g>
        <g filter={`url(#warm${uid})`}><g transform="translate(610 1340) scale(1.85)"><Kai p={speakPose(f)} uid={uid} /></g></g>
        {f >= 252 && f < 280 && <path transform={`translate(852 733) rotate(${f * 4}) scale(${Math.sin(((f - 252) / 28) * Math.PI)})`} d="M0 -58 L8 -8 L58 0 L8 8 L0 58 L-8 8 L-58 0 L-8 -8Z" fill="#fff6cf" />}
      </Cam>
      <Rain f={f} n={80} color="#ffd9a0" />
    </g>
  );
};

const Caption = ({ f }: { f: number }) => {
  const line = f < 100 ? 'Most travelers dropped their packs before the ridge.' : f >= 105 && f < 196 ? 'Nobody wanted to meet what guarded the bridge.' : f >= 214 && f < 290 ? '“Good thing I’m not turning back.”' : '';
  return <text x="960" y="1030" textAnchor="middle" fontFamily="Trebuchet MS, DejaVu Sans, sans-serif" fontSize="46" fontWeight="700" fill={f >= 214 ? '#ffd58c' : '#fff'} stroke="#000" strokeWidth="8" paintOrder="stroke">{line}</text>;
};

export const Frame = ({ frame: f, uid = '', captions = true }: { frame: number; uid?: string; captions?: boolean }) => (
  <svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">
    <defs><RimFilter id={`warm${uid}`} color="#ffc16a" /><RimFilter id={`cool${uid}`} color="#a9d4ff" dx={8} /></defs>
    {f < 102 ? <Shot1 f={f} uid={uid} /> : f < 198 ? <Shot2 f={f} uid={uid} /> : <Shot3 f={f} uid={uid} />}
    <radialGradient id={`vig${uid}`} r="0.75"><stop offset="0.6" stopColor="#000" stopOpacity="0" /><stop offset="1" stopColor="#000" stopOpacity="0.55" /></radialGradient>
    <rect width="1920" height="1080" fill={`url(#vig${uid})`} />
    {f >= 190 && f < 207 && (
      <g transform={`translate(${1920 - ((f - 190) / 16) * 4120} 0)`} stroke={INK} strokeWidth="10">
        <path d="M60 -20 H2200 L2140 400 L2210 760 L2150 1100 H0 L50 700 L-10 330Z" fill="#171b22" />
        <path d="M60 -20 L-10 330 L50 700 L0 1100" fill="none" stroke="#4e5a66" strokeWidth="16" />
        {[140, 330, 520, 710, 900].map((y, i) => <path key={y} d={`M20 ${y} H2170 ${[300, 900, 1500].map((x) => `M${x + (i % 2) * 280} ${y} v190`).join(' ')}`} fill="none" stroke="#2a313b" strokeWidth="8" />)}
      </g>
    )}
    {captions && <Caption f={f} />}
  </svg>
);
