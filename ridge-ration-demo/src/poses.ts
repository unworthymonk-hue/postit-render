import {clamp01, easeInOut, easeOut, mix, seg, twoBone} from './lib';

export type Mouth =
  | 'closed'
  | 'narrow_open'
  | 'wide_open'
  | 'round_o'
  | 'bite_closed'
  | 'chew_mid'
  | 'determined';

export type HandPose = 'relaxed' | 'grip' | 'open';

export interface KaiPose {
  lean: number;
  headTilt: number;
  pupilX: number;
  pupilY: number;
  blink: boolean;
  narrow: number;
  mouth: Mouth;
  browLift: number;
  browFurrow: number;
  cheekPuff: number;
  armLU: number;
  armLF: number;
  armRU: number;
  armRF: number;
  handR: HandPose;
  thighL: number;
  shinL: number;
  footL: number;
  thighR: number;
  shinR: number;
  footR: number;
  pelvisY: number;
  packLag: number;
  hairLag: number;
  breathe: number;
  ration: 'none' | 'whole' | 'bitten';
  coin: boolean;
  crumbs: number; // 0..1 progress of crumb burst, 0 = hidden
}

export const SHOULDER = {x: 6, y: -138};
export const ARM_L1 = 66;
export const ARM_L2 = 64;
const HOLD = {x: 44, y: -84}; // chest-level resting grip
const MOUTH = {x: 64, y: -186};
const COIN_UP = {x: 92, y: -176};

export const neutralPose = (): KaiPose => ({
  lean: 0,
  headTilt: 0,
  pupilX: 0,
  pupilY: 0,
  blink: false,
  narrow: 0,
  mouth: 'determined',
  browLift: 0,
  browFurrow: 0.4,
  cheekPuff: 0,
  armLU: 4,
  armLF: -10,
  armRU: -4,
  armRF: -14,
  handR: 'relaxed',
  thighL: 0,
  shinL: 0,
  footL: 0,
  thighR: 0,
  shinR: 0,
  footR: 0,
  pelvisY: 0,
  packLag: 0,
  hairLag: 0,
  breathe: 0,
  ration: 'none',
  coin: false,
  crumbs: 0,
});

/** Deterministic 3-frame blink every ~100 frames, offset per character. */
export const blinkAt = (f: number, offset: number, period = 100) =>
  (f + offset) % period < 3;

const reach = (tx: number, ty: number) =>
  twoBone(SHOULDER.x, SHOULDER.y, tx, ty, ARM_L1, ARM_L2, 1);

/** 4-phase walk loop (24 frames per 2-step cycle). amp 0..1 fades the stride. */
export function walkPose(f: number, amp = 1): Partial<KaiPose> {
  const p = (f / 24) * Math.PI * 2;
  const leg = (ph: number) => {
    const th = -Math.sin(ph) * 26 * amp;
    const sh = (8 + 40 * Math.max(0, Math.cos(ph))) * amp;
    const stance = clamp01(-Math.cos(ph) * 2 + 0.5);
    const foot = -(th + sh) * stance + 10 * amp * (1 - stance);
    return {th, sh, foot};
  };
  const L = leg(p);
  const R = leg(p + Math.PI);
  const armR = -Math.sin(p) * 22 * amp;
  const armL = Math.sin(p) * 22 * amp;
  const fold = (u: number) => -12 - 20 * Math.max(0, -u / 22);
  return {
    thighL: L.th,
    shinL: L.sh,
    footL: L.foot,
    thighR: R.th,
    shinR: R.sh,
    footR: R.foot,
    armLU: armL + 4,
    armLF: fold(armL),
    armRU: armR - 4,
    armRF: fold(armR),
    pelvisY: 14 * Math.sin(p) ** 2 * amp,
    lean: 4 * amp,
    packLag: Math.sin(p - 0.9) * 3.5 * amp,
    hairLag: Math.sin(p - 1.2) * 4 * amp,
    breathe: Math.sin(f / 18) * 0.012,
  };
}

/** Planted stance with weight on the front boot. */
export const stancePose = (f: number): Partial<KaiPose> => ({
  thighL: -12,
  shinL: 6,
  footL: 6,
  thighR: 10,
  shinR: 8,
  footR: -18,
  pelvisY: 2,
  breathe: Math.sin(f / 18) * 0.014,
  armLU: 5,
  armLF: -9,
  packLag: Math.sin(f / 26) * 0.8,
  hairLag: Math.sin(f / 22) * 1.6,
});

export const lerpPose = (a: KaiPose, b: Partial<KaiPose>, t: number): KaiPose => {
  const out: Record<string, unknown> = {...a};
  (Object.keys(b) as (keyof KaiPose)[]).forEach((k) => {
    const av = a[k];
    const bv = b[k];
    if (typeof av === 'number' && typeof bv === 'number') out[k] = mix(av, bv, t);
    else if (t >= 0.5 && bv !== undefined) out[k] = bv;
  });
  return out as unknown as KaiPose;
};

/** Full 6-beat eating loop. tl = frames since eating began (0..70). */
export function eatChannels(tl: number) {
  const lift = seg(tl, 8, 22, easeOut) * (1 - seg(tl, 30, 46, easeInOut));
  let mouth: Mouth = 'determined';
  if (tl >= 18 && tl < 24) mouth = 'wide_open';
  else if (tl >= 24 && tl < 30) mouth = 'bite_closed';
  else if (tl >= 30 && tl < 58) mouth = Math.floor((tl - 30) / 6) % 2 === 0 ? 'chew_mid' : 'bite_closed';
  else if (tl >= 58 && tl < 62) mouth = 'closed';
  const chewing = tl >= 30 && tl < 58;
  const puff = chewing ? 0.03 * (Math.floor((tl - 30) / 6) % 2 === 0 ? 0.3 : 1) : 0;
  const swallow = tl >= 58 && tl < 70 ? Math.sin(((tl - 58) / 12) * Math.PI) * 2.2 : 0;
  const bitten = tl >= 24;
  const lean = seg(tl, 14, 22, easeOut) * 3 * (1 - seg(tl, 30, 44));
  const pupilY = tl < 8 ? 1 : tl < 16 ? 0.2 : 0;
  const crumbs = tl >= 24 && tl < 36 ? (tl - 24) / 12 : 0;
  const brow = chewing ? 0.6 : 0;
  return {lift, mouth, puff, swallow, bitten, lean, pupilY, crumbs, brow};
}

const lerpAngle = (a: number, b: number, t: number) => mix(a, b, t);

export function kaiShot1(f: number): KaiPose {
  const base = lerpPose(neutralPose(), walkPose(f, 1), 1);
  const tl = f - 4;
  const e = eatChannels(Math.max(0, tl));
  const wEat = seg(f, 0, 6) * (1 - seg(tl, 72, 90));
  const tx = mix(HOLD.x, MOUTH.x, e.lift);
  const ty = mix(HOLD.y, MOUTH.y, e.lift);
  const ik = reach(tx, ty + Math.sin(f / 5) * 1.5 * (1 - e.lift));
  const pose: KaiPose = {
    ...base,
    armRU: lerpAngle(base.armRU, ik.U, wEat),
    armRF: lerpAngle(base.armRF, ik.F, wEat),
    handR: 'grip',
    ration: tl >= 0 && e.bitten ? 'bitten' : 'whole',
    blink: blinkAt(f, 20),
  };
  if (tl >= 0 && tl < 72) {
    pose.mouth = e.mouth;
    pose.cheekPuff = e.puff;
    pose.pupilY = e.pupilY;
    pose.headTilt = e.swallow + (tl > 14 && tl < 28 ? 3 : 0);
    pose.lean += e.lean;
    pose.crumbs = e.crumbs;
    pose.browLift = e.brow * 2;
  }
  return pose;
}

export function kaiShot2(f: number): KaiPose {
  const g = f + 102;
  const stop = seg(f, 0, 10, easeOut);
  const amp = 1 - seg(f, 0, 8);
  let pose = lerpPose(neutralPose(), walkPose(g, amp), 1);
  pose = lerpPose(pose, stancePose(f), stop);
  pose.lean = f < 6 ? mix(4, -4, seg(f, 0, 6)) : mix(-4, 0, seg(f, 6, 20, easeOut));
  const ik = reach(HOLD.x, HOLD.y + Math.sin(f / 18) * 1.2);
  const w = seg(f, 0, 8);
  const swing = walkPose(g, amp);
  pose.armRU = mix(swing.armRU ?? -4, ik.U, w);
  pose.armRF = mix(swing.armRF ?? -14, ik.F, w);
  pose.handR = 'grip';
  pose.ration = 'bitten';
  pose.blink = blinkAt(f + 102, 20);
  // Eye-lead acting: pupils up (f14) -> head tilt (f19) -> look held.
  pose.pupilY = -seg(f, 14, 18) * 1.0;
  pose.headTilt = -16 * seg(f, 19, 34, easeOut);
  pose.browLift = 3 * seg(f, 26, 34);
  pose.mouth = f > 40 && f < 52 ? 'narrow_open' : 'closed';
  pose.narrow = 0;
  return pose;
}

const SYLLABLES: {a: number; b: number; m: Mouth}[] = [
  {a: 14, b: 21, m: 'round_o'}, // Good
  {a: 21, b: 28, m: 'narrow_open'}, // thing
  {a: 28, b: 33, m: 'wide_open'}, // I'm
  {a: 33, b: 36, m: 'closed'},
  {a: 36, b: 43, m: 'wide_open'}, // not
  {a: 43, b: 49, m: 'narrow_open'}, // turn
  {a: 49, b: 54, m: 'narrow_open'}, // ing
  {a: 55, b: 66, m: 'wide_open'}, // back
  {a: 66, b: 69, m: 'closed'},
];

export function kaiShot3(f: number): KaiPose {
  const g = f + 198;
  const pose = lerpPose(neutralPose(), stancePose(g), 1);
  pose.lean = 1.5 + Math.sin(f / 30) * 0.6;
  // swallow beat + narrowing eyes
  pose.headTilt = f < 12 ? Math.sin((f / 12) * Math.PI) * 2.4 : 0;
  pose.headTilt += f > 14 ? Math.sin((f - 14) / 6) * 1.6 : 0;
  pose.narrow = seg(f, 2, 14);
  pose.pupilX = 0.5;
  // lip-sync
  pose.mouth = 'determined';
  for (const s of SYLLABLES) if (f >= s.a && f < s.b) pose.mouth = s.m;
  const pulse = (c: number) => Math.max(0, 1 - Math.abs(f - c - 2) / 3);
  pose.browLift = 3.5 * Math.max(pulse(14), pulse(36), pulse(55));
  pose.browFurrow = 0.6 + (f > 14 && f < 70 ? 0.3 : 0);
  // coin gesture: 3f anticipation dip -> raise -> pulse on "back" -> relax
  const dip = f >= 40 && f < 43 ? (f - 40) / 3 : 0;
  const up = seg(f, 43, 58, easeOut) * (1 - seg(f, 88, 100));
  const pulseY = f >= 55 && f < 62 ? Math.sin(((f - 55) / 7) * Math.PI) * -8 : 0;
  const tx = mix(HOLD.x, COIN_UP.x, up) - dip * 3;
  const ty = mix(HOLD.y, COIN_UP.y, up) + dip * 6 + pulseY * up;
  const ik = reach(tx, ty);
  pose.armRU = ik.U;
  pose.armRF = ik.F;
  pose.handR = up > 0.4 ? 'open' : 'grip';
  pose.coin = true;
  pose.ration = 'none';
  pose.blink = blinkAt(f + 198, 20);
  pose.cheekPuff = 0;
  return pose;
}
