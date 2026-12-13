import React, { useId } from 'react';
import { useCurrentFrame, useVideoConfig, interpolate } from 'remotion';

export type CharacterArchetype = 'kid' | 'youth' | 'adult' | 'brute' | 'elder';
export type CharacterView = 'front' | 'three_quarter' | 'profile' | 'back';
export type EyelidMood =
  | 'neutral'
  | 'deadpan'
  | 'skeptical'
  | 'angry_v'
  | 'shocked'
  | 'tired'
  | 'smug';
export type MouthViseme =
  | 'closed'
  | 'smirk'
  | 'frown'
  | 'open_ah'
  | 'open_eh'
  | 'round_oh'
  | 'wide_yell'
  | 'teeth_grit'
  | 'sip_o';
export type CharacterAction =
  | 'idle_alive'
  | 'walk_cycle'
  | 'walk_and_hold'
  | 'sit_relaxed'
  | 'lean_forward'
  | 'talk_gesturing'
  | 'point_accuse'
  | 'cross_arms'
  | 'hands_on_hips'
  | 'shiver'
  | 'shock_recoil'
  | 'phone_call'
  | 'slam_table'
  | 'sip_drink';
export type HandProp =
  | 'none'
  | 'coffee_cup'
  | 'phone'
  | 'flashlight'
  | 'money_bill'
  | 'clipboard';

export interface InkCraftCharacterProps {
  /** World X position in SVG stage units */
  x?: number;
  /** Ground-contact Y position (bottom of shoes) */
  y?: number;
  scale?: number;
  facing?: 1 | -1;
  archetype?: CharacterArchetype;
  view?: CharacterView;
  action?: CharacterAction;
  eyelidMood?: EyelidMood;
  mouth?: MouthViseme;
  isTalking?: boolean;
  /** Eye pupil look offset (-1..+1) */
  lookX?: number;
  lookY?: number;
  /** Unique per-character frame offset so cast never blinks in unison */
  blinkOffsetFrames?: number;
  /** Visual palette */
  skinColor?: string;
  hairColor?: string;
  jacketColor?: string;
  shirtColor?: string;
  pantsColor?: string;
  shoeColor?: string;
  eyeColor?: string;
  /** Accessories */
  hasBeanie?: boolean;
  beanieColor?: string;
  beanieStripeColor?: string;
  hasHoodieStrings?: boolean;
  hasShearlingCollar?: boolean;
  hasGlasses?: boolean;
  hasBeard?: boolean;
  /** Lighting sync */
  lightDirection?: 'left' | 'right' | 'top';
  rimLightColor?: string;
  rimLightOpacity?: number;
  shadowTint?: string;
  /** Prop in right hand socket */
  rightHandProp?: HandProp;
  /** Optional local frame override for slams/sipping */
  actionStartFrame?: number;
  /** Show grounded elliptical contact shadow */
  showGroundShadow?: boolean;
}

const ARCHETYPE_SCALE: Record<
  CharacterArchetype,
  { headScale: number; shoulderW: number; torsoH: number; legH: number; armW: number }
> = {
  kid: { headScale: 1.06, shoulderW: 54, torsoH: 88, legH: 84, armW: 16 },
  youth: { headScale: 1.0, shoulderW: 64, torsoH: 108, legH: 108, armW: 18 },
  adult: { headScale: 0.96, shoulderW: 74, torsoH: 124, legH: 126, armW: 20 },
  brute: { headScale: 0.92, shoulderW: 106, torsoH: 146, legH: 138, armW: 28 },
  elder: { headScale: 0.97, shoulderW: 66, torsoH: 108, legH: 104, armW: 18 },
};

const INK_OUTER = '#14111A';
const INK_INNER = '#231E2E';
const INK_MICRO = '#2B2538';

function darkenHex(hex: string, factor = 0.62): string {
  const clean = hex.replace('#', '');
  if (clean.length !== 6) return '#4A3128';
  const r = Math.max(0, Math.round(parseInt(clean.slice(0, 2), 16) * factor));
  const g = Math.max(0, Math.round(parseInt(clean.slice(2, 4), 16) * factor));
  const b = Math.max(0, Math.round(parseInt(clean.slice(4, 6), 16) * factor));
  return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`;
}

const HandWithProp: React.FC<{
  skinColor: string;
  skinInk: string;
  prop: HandProp;
  rimColor: string;
}> = ({ skinColor, skinInk, prop, rimColor }) => (
  <g>
    {/* Prop locked cleanly behind fingers / inside palm socket */}
    {prop === 'coffee_cup' && (
      <g transform="translate(8, -14)">
        <path
          d="M -11 -16 L 11 -16 L 8 18 L -8 18 Z"
          fill="#EDE7DC"
          stroke={INK_OUTER}
          strokeWidth={2.6}
          strokeLinejoin="round"
        />
        <rect x={-10} y={-4} width={20} height={11} rx={1.5} fill="#A36E45" stroke={INK_INNER} strokeWidth={1.5} />
        <path d="M -13 -16 L 13 -16 L 11 -22 L -11 -22 Z" fill="#2A2730" stroke={INK_OUTER} strokeWidth={2.4} />
        <line x1={-6} y1={-12} x2={-5} y2={14} stroke={rimColor} strokeWidth={1.8} opacity={0.55} />
      </g>
    )}
    {prop === 'phone' && (
      <g transform="translate(6, -12) rotate(-12)">
        <rect x={-8} y={-15} width={16} height={30} rx={3} fill="#1E222E" stroke={INK_OUTER} strokeWidth={2.5} />
        <rect x={-6} y={-11} width={12} height={22} rx={1.5} fill="#5EC8FF" opacity={0.85} />
      </g>
    )}
    {prop === 'flashlight' && (
      <g transform="translate(10, 0) rotate(-10)">
        <rect x={-14} y={-6} width={24} height={12} rx={3} fill="#363B47" stroke={INK_OUTER} strokeWidth={2.5} />
        <path d="M 10 -8 L 18 -10 L 18 10 L 10 8 Z" fill="#4E5566" stroke={INK_OUTER} strokeWidth={2.4} />
        <ellipse cx={18} cy={0} rx={2.5} ry={8} fill="#FFE9A3" />
      </g>
    )}
    {prop === 'money_bill' && (
      <g transform="translate(14, -4) rotate(12)">
        <rect x={-14} y={-8} width={28} height={16} rx={1.5} fill="#5C8F62" stroke={INK_OUTER} strokeWidth={2.2} />
        <circle cx={0} cy={0} r={4.5} fill="#88BA8D" stroke={INK_INNER} strokeWidth={1.2} />
      </g>
    )}
    {prop === 'clipboard' && (
      <g transform="translate(10, -8) rotate(-8)">
        <rect x={-14} y={-20} width={28} height={36} rx={2} fill="#7B553A" stroke={INK_OUTER} strokeWidth={2.4} />
        <rect x={-10} y={-14} width={20} height={26} fill="#EAE4D8" stroke={INK_INNER} strokeWidth={1.3} />
        <rect x={-5} y={-22} width={10} height={6} rx={1.5} fill="#9AA3B0" stroke={INK_OUTER} strokeWidth={1.8} />
      </g>
    )}

    {/* Articulated sculpted 5-finger hand */}
    <path
      d="M -7 -5 C -9 2, -8 10, -2 12 C 4 14, 10 11, 11 4 C 12 -2, 8 -7, 2 -7 Z"
      fill={skinColor}
      stroke={INK_OUTER}
      strokeWidth={2.6}
      strokeLinejoin="round"
    />
    {/* Opposable thumb */}
    <path
      d="M -6 -2 C -11 0, -11 6, -6 7"
      fill={skinColor}
      stroke={INK_OUTER}
      strokeWidth={2.2}
      strokeLinecap="round"
    />
    {/* Finger division lines */}
    <line x1={1} y1={2} x2={1} y2={11} stroke={skinInk} strokeWidth={1.3} strokeLinecap="round" />
    <line x1={5} y1={1} x2={5} y2={10} stroke={skinInk} strokeWidth={1.3} strokeLinecap="round" />
    <line x1={8.5} y1={0} x2={8.5} y2={8} stroke={skinInk} strokeWidth={1.2} strokeLinecap="round" />
  </g>
);

export const InkCraft2DCharacterRig: React.FC<InkCraftCharacterProps> = ({
  x = 0,
  y = 0,
  scale = 1,
  facing = 1,
  archetype = 'youth',
  view = 'three_quarter',
  action = 'idle_alive',
  eyelidMood = 'deadpan',
  mouth = 'closed',
  isTalking = false,
  lookX = 0,
  lookY = 0,
  blinkOffsetFrames = 0,
  skinColor = '#D9A88A',
  hairColor = '#1E1B24',
  jacketColor = '#23314A',
  shirtColor = '#D8D4CC',
  pantsColor = '#1A1F2B',
  shoeColor = '#2C2523',
  eyeColor = '#2E231D',
  hasBeanie = false,
  beanieColor = '#D6A33A',
  beanieStripeColor = '#1D2434',
  hasHoodieStrings = true,
  hasShearlingCollar = false,
  hasGlasses = false,
  hasBeard = false,
  lightDirection = 'top',
  rimLightColor = '#FFD79A',
  rimLightOpacity = 0.72,
  shadowTint = 'rgba(16, 14, 30, 0.28)',
  rightHandProp = 'none',
  actionStartFrame = 0,
  showGroundShadow = true,
}) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const localF = Math.max(0, frame - actionStartFrame);
  const spec = ARCHETYPE_SCALE[archetype];
  const skinInk = darkenHex(skinColor, 0.58);
  const jacketDark = darkenHex(jacketColor, 0.72);

  // Deterministic living breathing & blink cycle
  const breathY = Math.sin(t * 2.4 + blinkOffsetFrames * 0.2) * 2.2;
  const blinkMod = (frame + blinkOffsetFrames) % 108;
  const isBlinking = blinkMod >= 103 && blinkMod <= 106;

  // Deterministic 7-frame syllable lip-sync
  const TALK_CYCLE: MouthViseme[] = ['open_ah', 'closed', 'open_eh', 'round_oh', 'open_ah', 'smirk'];
  const activeMouth: MouthViseme = isTalking
    ? TALK_CYCLE[Math.floor((frame + blinkOffsetFrames) / 7) % TALK_CYCLE.length]
    : mouth;

  // Kinematic joint angles (degrees, SVG clockwise-positive)
  let bodyLean = 0;
  let bodyBobY = breathY;
  let headTilt = Math.sin(t * 1.4 + blinkOffsetFrames) * 1.6;
  let leftUpperArm = 12;
  let leftForearm = -10;
  let rightUpperArm = -12;
  let rightForearm = 10;
  let leftThigh = 0;
  let leftShin = 0;
  let rightThigh = 0;
  let rightShin = 0;
  let isSeated = false;

  if (action === 'walk_cycle' || action === 'walk_and_hold') {
    const stride = frame * 0.34;
    bodyBobY = -Math.abs(Math.sin(stride)) * 9;
    bodyLean = 3.5;
    leftThigh = Math.sin(stride) * 26;
    leftShin = Math.max(0, -Math.cos(stride) * 24);
    rightThigh = -Math.sin(stride) * 26;
    rightShin = Math.max(0, Math.cos(stride) * 24);
    leftUpperArm = -Math.sin(stride) * 22 + 8;
    leftForearm = -18;
    if (action === 'walk_and_hold') {
      rightUpperArm = -26;
      rightForearm = -52 + Math.sin(stride) * 4;
    } else {
      rightUpperArm = Math.sin(stride) * 22 - 8;
      rightForearm = -14;
    }
  } else if (action === 'sit_relaxed') {
    isSeated = true;
    bodyBobY = breathY * 0.6;
    leftUpperArm = 18;
    leftForearm = -42;
    rightUpperArm = -22;
    rightForearm = -48;
  } else if (action === 'lean_forward') {
    isSeated = true;
    bodyLean = 11;
    headTilt = -6 + (isTalking ? Math.sin(frame * 0.45) * 2.5 : 0);
    leftUpperArm = -18;
    leftForearm = -56;
    rightUpperArm = -28;
    rightForearm = -64;
  } else if (action === 'talk_gesturing') {
    const g = Math.sin(t * 4.2);
    headTilt = Math.sin(t * 3.1) * 3.0;
    leftUpperArm = 16 + g * 5;
    leftForearm = -26 + g * 8;
    rightUpperArm = -34 - g * 12;
    rightForearm = -68 - g * 14;
  } else if (action === 'point_accuse') {
    bodyLean = 5;
    leftUpperArm = 18;
    leftForearm = -20;
    rightUpperArm = -78;
    rightForearm = -10;
  } else if (action === 'cross_arms') {
    leftUpperArm = -26;
    leftForearm = -68;
    rightUpperArm = 26;
    rightForearm = 68;
  } else if (action === 'hands_on_hips') {
    leftUpperArm = 36;
    leftForearm = -78;
    rightUpperArm = -36;
    rightForearm = 78;
  } else if (action === 'shiver') {
    const vib = Math.sin(frame * 2.6) * 2.2;
    bodyLean = vib * 0.4;
    headTilt = vib;
    leftUpperArm = -18;
    leftForearm = -72;
    rightUpperArm = 18;
    rightForearm = 72;
  } else if (action === 'shock_recoil') {
    bodyLean = -8;
    bodyBobY = -6;
    leftUpperArm = 46;
    leftForearm = -95;
    rightUpperArm = -46;
    rightForearm = 95;
  } else if (action === 'phone_call') {
    rightUpperArm = -42;
    rightForearm = -112;
    leftUpperArm = 14;
    leftForearm = -16;
  } else if (action === 'slam_table') {
    isSeated = true;
    const slamProg = interpolate(localF, [0, 8, 12, 22], [0, -1, 1, 0.25], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    bodyLean = 8 + slamProg * 9;
    rightUpperArm = -36 - slamProg * 28;
    rightForearm = -78 + slamProg * 48;
    leftUpperArm = -18;
    leftForearm = -52;
  } else if (action === 'sip_drink') {
    isSeated = true;
    const lift = interpolate(localF, [0, 14, 34, 48], [0, 1, 1, 0], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
    });
    rightUpperArm = -22 - lift * 24;
    rightForearm = -48 - lift * 64;
    headTilt = -lift * 5;
  }

  const hipY = isSeated ? -spec.legH * 0.58 : -spec.legH;
  const shoulderY = hipY - spec.torsoH;
  const headY = shoulderY - 14;
  const faceShiftX = view === 'three_quarter' ? 11 : view === 'profile' ? 22 : 0;
  const rimOffset = lightDirection === 'left' ? -1 : 1;

  // Eyelid cover ratio (0 = open, 1 = closed)
  const lidRatio = isBlinking
    ? 1
    : eyelidMood === 'deadpan'
      ? 0.38
      : eyelidMood === 'tired'
        ? 0.44
        : eyelidMood === 'skeptical'
          ? 0.34
          : eyelidMood === 'angry_v'
            ? 0.32
            : eyelidMood === 'shocked'
              ? 0.0
              : eyelidMood === 'smug'
                ? 0.28
                : 0.12;

  return (
    <g transform={`translate(${x}, ${y}) scale(${scale * facing}, ${scale})`}>
      <defs>
        <linearGradient id={`skin-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={skinColor} />
          <stop offset="100%" stopColor={darkenHex(skinColor, 0.89)} />
        </linearGradient>
        <linearGradient id={`jacket-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={jacketColor} />
          <stop offset="100%" stopColor={jacketDark} />
        </linearGradient>
        <linearGradient id={`iris-${uid}`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor={darkenHex(eyeColor, 0.55)} />
          <stop offset="100%" stopColor={eyeColor} />
        </linearGradient>
        <clipPath id={`head-clip-${uid}`}>
          {/* Sculpted squircle-jaw silhouette */}
          <path d="M -46 -46 C -48 -88, -28 -106, 0 -106 C 28 -106, 48 -88, 46 -46 C 45 -18, 28 2, 0 4 C -28 2, -45 -18, -46 -46 Z" />
        </clipPath>
      </defs>

      {/* Grounded contact shadow */}
      {showGroundShadow && (
        <ellipse
          cx={0}
          cy={4}
          rx={spec.shoulderW * 0.78}
          ry={11}
          fill="rgba(8, 7, 16, 0.46)"
        />
      )}

      <g transform={`translate(0, ${bodyBobY})`}>
        {/* LEGS */}
        <g transform={`translate(${-spec.shoulderW * 0.25}, ${hipY}) rotate(${leftThigh})`}>
          <rect
            x={-15}
            y={0}
            width={30}
            height={spec.legH * 0.54}
            rx={11}
            fill={pantsColor}
            stroke={INK_OUTER}
            strokeWidth={3.1}
          />
          <g transform={`translate(0, ${spec.legH * 0.48}) rotate(${leftShin})`}>
            <rect
              x={-13}
              y={0}
              width={26}
              height={spec.legH * 0.5}
              rx={9}
              fill={pantsColor}
              stroke={INK_OUTER}
              strokeWidth={3.0}
            />
            <path
              d={`M -14 ${spec.legH * 0.44} L 20 ${spec.legH * 0.44} C 24 ${spec.legH * 0.52}, 22 ${spec.legH * 0.56}, 14 ${spec.legH * 0.56} L -15 ${spec.legH * 0.56} Z`}
              fill={shoeColor}
              stroke={INK_OUTER}
              strokeWidth={3.0}
              strokeLinejoin="round"
            />
          </g>
        </g>

        <g transform={`translate(${spec.shoulderW * 0.25}, ${hipY}) rotate(${rightThigh})`}>
          <rect
            x={-15}
            y={0}
            width={30}
            height={spec.legH * 0.54}
            rx={11}
            fill={pantsColor}
            stroke={INK_OUTER}
            strokeWidth={3.1}
          />
          <g transform={`translate(0, ${spec.legH * 0.48}) rotate(${rightShin})`}>
            <rect
              x={-13}
              y={0}
              width={26}
              height={spec.legH * 0.5}
              rx={9}
              fill={pantsColor}
              stroke={INK_OUTER}
              strokeWidth={3.0}
            />
            <path
              d={`M -14 ${spec.legH * 0.44} L 20 ${spec.legH * 0.44} C 24 ${spec.legH * 0.52}, 22 ${spec.legH * 0.56}, 14 ${spec.legH * 0.56} L -15 ${spec.legH * 0.56} Z`}
              fill={shoeColor}
              stroke={INK_OUTER}
              strokeWidth={3.0}
              strokeLinejoin="round"
            />
          </g>
        </g>

        {/* UPPER BODY PIVOT */}
        <g transform={`translate(0, ${hipY}) rotate(${bodyLean}) translate(0, ${-hipY})`}>
          {/* FAR / LEFT ARM */}
          <g transform={`translate(${-spec.shoulderW * 0.64}, ${shoulderY + 14}) rotate(${leftUpperArm})`}>
            <rect
              x={-spec.armW * 0.5}
              y={0}
              width={spec.armW}
              height={spec.torsoH * 0.5}
              rx={spec.armW * 0.45}
              fill={jacketDark}
              stroke={INK_OUTER}
              strokeWidth={3.0}
            />
            <g transform={`translate(0, ${spec.torsoH * 0.46}) rotate(${leftForearm})`}>
              <rect
                x={-spec.armW * 0.46}
                y={0}
                width={spec.armW * 0.92}
                height={spec.torsoH * 0.44}
                rx={spec.armW * 0.42}
                fill={jacketDark}
                stroke={INK_OUTER}
                strokeWidth={2.9}
              />
              <g transform={`translate(0, ${spec.torsoH * 0.45})`}>
                <HandWithProp skinColor={skinColor} skinInk={skinInk} prop="none" rimColor={rimLightColor} />
              </g>
            </g>
          </g>

          {/* TORSO (Tapered Jacket / Hoodie / Trench) */}
          <g>
            <path
              d={`M ${-spec.shoulderW * 0.66} ${shoulderY + 8}
                  Q 0 ${shoulderY - 6} ${spec.shoulderW * 0.66} ${shoulderY + 8}
                  L ${spec.shoulderW * 0.56} ${hipY + 10}
                  Q 0 ${hipY + 18} ${-spec.shoulderW * 0.56} ${hipY + 10} Z`}
              fill={`url(#jacket-${uid})`}
              stroke={INK_OUTER}
              strokeWidth={3.2}
              strokeLinejoin="round"
            />
            {/* Directional torso cel-shadow */}
            <path
              d={
                rimOffset > 0
                  ? `M ${-spec.shoulderW * 0.64} ${shoulderY + 10} L ${-spec.shoulderW * 0.14} ${shoulderY + 6} L ${-spec.shoulderW * 0.18} ${hipY + 12} L ${-spec.shoulderW * 0.54} ${hipY + 10} Z`
                  : `M ${spec.shoulderW * 0.64} ${shoulderY + 10} L ${spec.shoulderW * 0.14} ${shoulderY + 6} L ${spec.shoulderW * 0.18} ${hipY + 12} L ${spec.shoulderW * 0.54} ${hipY + 10} Z`
              }
              fill={shadowTint}
            />
            {/* Cinema Rim-Light Edge Stroke */}
            <path
              d={
                rimOffset > 0
                  ? `M ${spec.shoulderW * 0.62} ${shoulderY + 12} L ${spec.shoulderW * 0.53} ${hipY + 6}`
                  : `M ${-spec.shoulderW * 0.62} ${shoulderY + 12} L ${-spec.shoulderW * 0.53} ${hipY + 6}`
              }
              stroke={rimLightColor}
              strokeWidth={2.5}
              strokeLinecap="round"
              opacity={rimLightOpacity}
            />
            {/* Center placket / shirt V */}
            {view !== 'back' && (
              <>
                <path
                  d={`M -12 ${shoulderY + 6} L 0 ${shoulderY + 34} L 12 ${shoulderY + 6} Z`}
                  fill={shirtColor}
                  stroke={INK_INNER}
                  strokeWidth={1.8}
                />
                <line
                  x1={0}
                  y1={shoulderY + 34}
                  x2={0}
                  y2={hipY + 10}
                  stroke={INK_INNER}
                  strokeWidth={1.8}
                />
                {hasHoodieStrings && (
                  <>
                    <path d={`M -7 ${shoulderY + 18} Q -10 ${shoulderY + 34} -8 ${shoulderY + 46}`} fill="none" stroke="#EAE4D8" strokeWidth={2.3} strokeLinecap="round" />
                    <path d={`M 7 ${shoulderY + 18} Q 10 ${shoulderY + 34} 8 ${shoulderY + 44}`} fill="none" stroke="#EAE4D8" strokeWidth={2.3} strokeLinecap="round" />
                  </>
                )}
                {hasShearlingCollar && (
                  <path
                    d={`M ${-spec.shoulderW * 0.48} ${shoulderY + 6} C ${-spec.shoulderW * 0.42} ${shoulderY + 26}, ${spec.shoulderW * 0.42} ${shoulderY + 26}, ${spec.shoulderW * 0.48} ${shoulderY + 6} C ${spec.shoulderW * 0.3} ${shoulderY - 8}, ${-spec.shoulderW * 0.3} ${shoulderY - 8}, ${-spec.shoulderW * 0.48} ${shoulderY + 6} Z`}
                    fill="#B9A68B"
                    stroke={INK_OUTER}
                    strokeWidth={2.6}
                  />
                )}
              </>
            )}
          </g>

          {/* NECK */}
          <rect
            x={-11}
            y={headY - 4}
            width={22}
            height={22}
            rx={6}
            fill={darkenHex(skinColor, 0.84)}
            stroke={INK_OUTER}
            strokeWidth={2.8}
          />

          {/* HEAD */}
          <g transform={`translate(0, ${headY}) rotate(${headTilt}) scale(${spec.headScale})`}>
            {/* Ear (back-side) */}
            {view !== 'back' && (
              <ellipse
                cx={-44 + faceShiftX * 0.25}
                cy={-42}
                rx={7.5}
                ry={11}
                fill={skinColor}
                stroke={INK_OUTER}
                strokeWidth={2.8}
              />
            )}

            {/* Sculpted squircle-jaw head base */}
            <path
              d="M -46 -46 C -48 -88, -28 -106, 0 -106 C 28 -106, 48 -88, 46 -46 C 45 -18, 28 2, 0 4 C -28 2, -45 -18, -46 -46 Z"
              fill={`url(#skin-${uid})`}
              stroke={INK_OUTER}
              strokeWidth={3.2}
            />

            {/* Clipped 3-Tone Cel-Shadow + Rim-Light */}
            <g clipPath={`url(#head-clip-${uid})`}>
              <path
                d={
                  rimOffset > 0
                    ? 'M -52 -110 L -14 -110 C -26 -64, -22 -20, -4 10 L -52 10 Z'
                    : 'M 52 -110 L 14 -110 C 26 -64, 22 -20, 4 10 L 52 10 Z'
                }
                fill={shadowTint}
              />
              <path
                d={
                  rimOffset > 0
                    ? 'M 28 -102 C 45 -86, 46 -46, 42 -22'
                    : 'M -28 -102 C -45 -86, -46 -46, -42 -22'
                }
                fill="none"
                stroke={rimLightColor}
                strokeWidth={3.2}
                strokeLinecap="round"
                opacity={rimLightOpacity}
              />
            </g>

            {/* FACE FEATURES (Hidden in back view) */}
            {view !== 'back' && (
              <g transform={`translate(${faceShiftX}, 0)`}>
                {/* Subtle nose bridge / shadow dot */}
                <path
                  d="M 1 -43 L 4 -35 L -1 -33"
                  fill="none"
                  stroke={skinInk}
                  strokeWidth={1.7}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />

                {/* EYES (Non-touching expressive almond ovals) */}
                {[-17, 17].map((ex, idx) => {
                  const isRightEye = idx === 1;
                  const eyeLidDrop =
                    eyelidMood === 'skeptical' ? (isRightEye ? 0.14 : 0.44) : lidRatio;
                  const browTilt =
                    eyelidMood === 'angry_v'
                      ? isRightEye ? -18 : 18
                      : eyelidMood === 'skeptical'
                        ? isRightEye ? -10 : 4
                        : eyelidMood === 'tired'
                          ? isRightEye ? 12 : -12
                          : 0;
                  const browY = eyelidMood === 'shocked' ? -67 : eyelidMood === 'skeptical' && isRightEye ? -65 : -61;

                  return (
                    <g key={ex} transform={`translate(${ex}, -48)`}>
                      {/* Sclera */}
                      <ellipse cx={0} cy={0} rx={11.5} ry={10.5} fill="#F5F3EE" stroke={INK_OUTER} strokeWidth={2.4} />
                      {/* Iris + Pupil + Dual Catchlights */}
                      {!isBlinking && (
                        <g transform={`translate(${lookX * 4.2}, ${lookY * 3.2})`}>
                          <circle cx={0} cy={0} r={6.3} fill={`url(#iris-${uid})`} />
                          <circle cx={0} cy={0} r={3.2} fill="#0E0C12" />
                          <circle cx={-2.3} cy={-2.5} r={2.2} fill="#FFFFFF" />
                          <circle cx={2.2} cy={2.1} r={1.1} fill="#FFFFFF" opacity={0.85} />
                        </g>
                      )}
                      {/* Upper Eyelid Mask */}
                      {eyeLidDrop > 0.02 && (
                        <path
                          d={`M -12.5 -11.5 L 12.5 -11.5 L 12.5 ${-11 + eyeLidDrop * 22} L -12.5 ${-11 + eyeLidDrop * 22} Z`}
                          fill={skinColor}
                        />
                      )}
                      {/* Thick tapered upper lash arc */}
                      <path
                        d={`M -12 ${-10 + eyeLidDrop * 21} Q 0 ${-13 + eyeLidDrop * 21} 12 ${-10 + eyeLidDrop * 21}`}
                        fill="none"
                        stroke={INK_OUTER}
                        strokeWidth={3.6}
                        strokeLinecap="round"
                      />
                      {/* Eyebrow */}
                      <path
                        d="M -11 0 Q 0 -4 11 0"
                        transform={`translate(0, ${browY + 48}) rotate(${browTilt})`}
                        fill="none"
                        stroke={hairColor}
                        strokeWidth={3.8}
                        strokeLinecap="round"
                      />
                    </g>
                  );
                })}

                {/* Optional Glasses */}
                {hasGlasses && (
                  <g stroke={INK_OUTER} strokeWidth={2.2} fill="rgba(255,255,255,0.08)">
                    <circle cx={-17} cy={-48} r={14.5} />
                    <circle cx={17} cy={-48} r={14.5} />
                    <line x1={-2.5} y1={-48} x2={2.5} y2={-48} />
                  </g>
                )}

                {/* Optional Wrapped Beard */}
                {hasBeard && (
                  <path
                    d="M -32 -28 C -30 -4, -14 5, 0 5 C 14 5, 30 -4, 32 -28 C 22 -18, 12 -22, 0 -22 C -12 -22, -22 -18, -32 -28 Z"
                    fill={hairColor}
                    stroke={INK_OUTER}
                    strokeWidth={2.4}
                  />
                )}

                {/* 9-SHAPE VISEME MOUTH */}
                <g transform="translate(0, -19)">
                  {activeMouth === 'closed' && (
                    <path d="M -9 0 Q 0 2 9 0" fill="none" stroke={INK_OUTER} strokeWidth={2.6} strokeLinecap="round" />
                  )}
                  {activeMouth === 'smirk' && (
                    <path d="M -9 1 Q 2 4 11 -3" fill="none" stroke={INK_OUTER} strokeWidth={2.6} strokeLinecap="round" />
                  )}
                  {activeMouth === 'frown' && (
                    <path d="M -9 3 Q 0 -3 9 3" fill="none" stroke={INK_OUTER} strokeWidth={2.6} strokeLinecap="round" />
                  )}
                  {activeMouth === 'open_ah' && (
                    <path d="M -9 -2 Q 0 -4 9 -2 C 10 8, -10 8, -9 -2 Z" fill="#4E1B24" stroke={INK_OUTER} strokeWidth={2.4} />
                  )}
                  {activeMouth === 'open_eh' && (
                    <path d="M -11 -2 L 11 -2 C 11 5, -11 5, -11 -2 Z" fill="#4E1B24" stroke={INK_OUTER} strokeWidth={2.3} />
                  )}
                  {activeMouth === 'round_oh' && (
                    <ellipse cx={0} cy={1} rx={5.5} ry={7} fill="#4E1B24" stroke={INK_OUTER} strokeWidth={2.4} />
                  )}
                  {activeMouth === 'wide_yell' && (
                    <g>
                      <path d="M -13 -4 Q 0 -7 13 -4 C 14 10, -14 10, -13 -4 Z" fill="#4E1B24" stroke={INK_OUTER} strokeWidth={2.6} />
                      <path d="M -10 -4 L 10 -4 L 9 0 L -9 0 Z" fill="#F5F3EE" />
                    </g>
                  )}
                  {activeMouth === 'teeth_grit' && (
                    <g>
                      <rect x={-12} y={-4} width={24} height={9} rx={4} fill="#F5F3EE" stroke={INK_OUTER} strokeWidth={2.4} />
                      <line x1={-11} y1={0.5} x2={11} y2={0.5} stroke={INK_OUTER} strokeWidth={1.6} />
                      <line x1={-4} y1={-4} x2={-4} y2={5} stroke={INK_MICRO} strokeWidth={1.2} />
                      <line x1={4} y1={-4} x2={4} y2={5} stroke={INK_MICRO} strokeWidth={1.2} />
                    </g>
                  )}
                  {activeMouth === 'sip_o' && (
                    <circle cx={0} cy={0} r={3.8} fill="#4E1B24" stroke={INK_OUTER} strokeWidth={2.2} />
                  )}
                </g>
              </g>
            )}

            {/* HAIR / BEANIE */}
            {hasBeanie ? (
              <g>
                <path
                  d="M -47 -64 C -48 -106, -24 -116, 0 -116 C 24 -116, 48 -106, 47 -64 Z"
                  fill={beanieColor}
                  stroke={INK_OUTER}
                  strokeWidth={3.1}
                />
                <path
                  d="M -47 -76 Q 0 -82 47 -76 L 47 -66 Q 0 -72 -47 -66 Z"
                  fill={beanieStripeColor}
                  stroke={INK_OUTER}
                  strokeWidth={2.2}
                />
                <path d="M -49 -64 Q 0 -70 49 -64 L 48 -56 Q 0 -62 -48 -56 Z" fill={beanieColor} stroke={INK_OUTER} strokeWidth={2.8} />
              </g>
            ) : (
              <path
                d={
                  view === 'back'
                    ? 'M -48 -36 C -50 -92, -26 -112, 0 -112 C 26 -112, 50 -92, 48 -36 C 34 -24, -34 -24, -48 -36 Z'
                    : 'M -47 -58 C -50 -98, -24 -114, 2 -113 C 30 -112, 50 -94, 47 -58 C 36 -74, 16 -80, -4 -76 C -22 -72, -36 -66, -47 -58 Z'
                }
                fill={hairColor}
                stroke={INK_OUTER}
                strokeWidth={3.1}
                strokeLinejoin="round"
              />
            )}
          </g>

          {/* NEAR / RIGHT ARM + PROP SOCKET */}
          <g transform={`translate(${spec.shoulderW * 0.64}, ${shoulderY + 14}) rotate(${rightUpperArm})`}>
            <rect
              x={-spec.armW * 0.5}
              y={0}
              width={spec.armW}
              height={spec.torsoH * 0.5}
              rx={spec.armW * 0.45}
              fill={`url(#jacket-${uid})`}
              stroke={INK_OUTER}
              strokeWidth={3.0}
            />
            <g transform={`translate(0, ${spec.torsoH * 0.46}) rotate(${rightForearm})`}>
              <rect
                x={-spec.armW * 0.46}
                y={0}
                width={spec.armW * 0.92}
                height={spec.torsoH * 0.44}
                rx={spec.armW * 0.42}
                fill={`url(#jacket-${uid})`}
                stroke={INK_OUTER}
                strokeWidth={2.9}
              />
              <g transform={`translate(0, ${spec.torsoH * 0.45})`}>
                <HandWithProp
                  skinColor={skinColor}
                  skinInk={skinInk}
                  prop={rightHandProp}
                  rimColor={rimLightColor}
                />
              </g>
            </g>
          </g>
        </g>
      </g>
    </g>
  );
};
