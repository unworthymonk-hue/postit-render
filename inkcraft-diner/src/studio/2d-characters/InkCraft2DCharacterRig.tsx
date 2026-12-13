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
  | 'clipboard'
  | 'umbrella';

export interface InkCraftCharacterProps {
  x?: number;
  y?: number;
  scale?: number;
  facing?: 1 | -1;
  archetype?: CharacterArchetype;
  view?: CharacterView;
  action?: CharacterAction;
  eyelidMood?: EyelidMood;
  mouth?: MouthViseme;
  isTalking?: boolean;
  lookX?: number;
  lookY?: number;
  blinkOffsetFrames?: number;
  /** Palette */
  skinColor?: string;
  hairColor?: string;
  jacketColor?: string;
  shirtColor?: string;
  pantsColor?: string;
  shoeColor?: string;
  eyeColor?: string;
  /** Accessories & Clothing Details */
  hasBeanie?: boolean;
  beanieColor?: string;
  beanieStripeColor?: string;
  hasHoodieStrings?: boolean;
  hasZipper?: boolean;
  hasShearlingCollar?: boolean;
  hasGlasses?: boolean;
  hasBeard?: boolean;
  /** Scene Lighting Sync */
  lightDirection?: 'left' | 'right' | 'top';
  rimLightColor?: string;
  rimLightOpacity?: number;
  /** Translucent scene ambient light tint absorbed by character */
  ambientLightTint?: string;
  ambientLightOpacity?: number;
  /** Prop in right hand socket */
  rightHandProp?: HandProp;
  actionStartFrame?: number;
  showGroundShadow?: boolean;
  /** Hides lower legs cleanly when seated behind a booth/desk/table */
  hideLegsWhenSeated?: boolean;
}

const ARCHETYPE_SCALE: Record<
  CharacterArchetype,
  { headScale: number; shoulderW: number; torsoH: number; legH: number; armW: number }
> = {
  kid: { headScale: 1.08, shoulderW: 56, torsoH: 90, legH: 86, armW: 17 },
  youth: { headScale: 1.0, shoulderW: 66, torsoH: 110, legH: 110, armW: 19 },
  adult: { headScale: 0.96, shoulderW: 76, torsoH: 126, legH: 126, armW: 21 },
  brute: { headScale: 0.92, shoulderW: 108, torsoH: 148, legH: 138, armW: 28 },
  elder: { headScale: 0.97, shoulderW: 68, torsoH: 108, legH: 104, armW: 18 },
};

const INK_OUTER = '#14111A';
const INK_INNER = '#231E2E';
const INK_MICRO = '#2B2538';

function shadeHex(hex: string, factor: number): string {
  const clean = hex.replace('#', '');
  if (clean.length !== 6) return '#4A3128';
  const r = Math.min(255, Math.max(0, Math.round(parseInt(clean.slice(0, 2), 16) * factor)));
  const g = Math.min(255, Math.max(0, Math.round(parseInt(clean.slice(2, 4), 16) * factor)));
  const b = Math.min(255, Math.max(0, Math.round(parseInt(clean.slice(4, 6), 16) * factor)));
  return `#${r.toString(16).padStart(2, '0')}${g.toString(16).padStart(2, '0')}${b.toString(16).padStart(2, '0')}`;
}

const DetailedHandWithProp: React.FC<{
  skinColor: string;
  skinDark: string;
  skinInk: string;
  prop: HandProp;
  rimColor: string;
}> = ({ skinColor, skinDark, skinInk, prop, rimColor }) => (
  <g>
    {prop === 'coffee_cup' && (
      <g transform="translate(10, -16)">
        <path
          d="M -12 -18 L 12 -18 L 9 20 L -9 20 Z"
          fill="#EFE9DE"
          stroke={INK_OUTER}
          strokeWidth={2.6}
          strokeLinejoin="round"
        />
        <rect x={-11} y={-5} width={22} height={12} rx={1.5} fill="#A36E45" stroke={INK_INNER} strokeWidth={1.5} />
        <path d="M -14 -18 L 14 -18 L 12 -24 L -12 -24 Z" fill="#2A2730" stroke={INK_OUTER} strokeWidth={2.4} />
        <line x1={-6} y1={-14} x2={-5} y2={16} stroke={rimColor} strokeWidth={2.0} opacity={0.65} />
      </g>
    )}
    {prop === 'phone' && (
      <g transform="translate(8, -14) rotate(-10)">
        <rect x={-9} y={-17} width={18} height={34} rx={3.5} fill="#1E222E" stroke={INK_OUTER} strokeWidth={2.5} />
        <rect x={-7} y={-13} width={14} height={25} rx={1.5} fill="#6CD4FF" opacity={0.9} />
      </g>
    )}
    {prop === 'flashlight' && (
      <g transform="translate(12, 0) rotate(-8)">
        <rect x={-14} y={-6} width={25} height={12} rx={3} fill="#363B47" stroke={INK_OUTER} strokeWidth={2.5} />
        <path d="M 11 -8 L 19 -11 L 19 11 L 11 8 Z" fill="#4E5566" stroke={INK_OUTER} strokeWidth={2.4} />
        <ellipse cx={19} cy={0} rx={2.5} ry={8.5} fill="#FFF2B8" />
      </g>
    )}
    {prop === 'money_bill' && (
      <g transform="translate(15, -4) rotate(12)">
        <rect x={-15} y={-9} width={30} height={18} rx={1.5} fill="#5C8F62" stroke={INK_OUTER} strokeWidth={2.2} />
        <circle cx={0} cy={0} r={4.8} fill="#88BA8D" stroke={INK_INNER} strokeWidth={1.2} />
      </g>
    )}
    {prop === 'clipboard' && (
      <g transform="translate(12, -8) rotate(-8)">
        <rect x={-15} y={-22} width={30} height={38} rx={2} fill="#7B553A" stroke={INK_OUTER} strokeWidth={2.4} />
        <rect x={-11} y={-15} width={22} height={27} fill="#EAE4D8" stroke={INK_INNER} strokeWidth={1.3} />
        <rect x={-5} y={-24} width={10} height={6} rx={1.5} fill="#9AA3B0" stroke={INK_OUTER} strokeWidth={1.8} />
      </g>
    )}
    {prop === 'umbrella' && (
      <g transform="translate(4, -2)">
        <line x1={0} y1={-155} x2={0} y2={24} stroke="#232530" strokeWidth={4.2} strokeLinecap="round" />
        <path d="M 0 24 C 0 34, 14 34, 14 24" fill="none" stroke="#5A3A28" strokeWidth={4.5} strokeLinecap="round" />
        <path
          d="M -125 -125 Q 0 -210 125 -125 Q 62 -140 0 -125 Q -62 -140 -125 -125 Z"
          fill="rgba(220, 236, 255, 0.24)"
          stroke="#DCEEFF"
          strokeWidth={2.4}
        />
      </g>
    )}

    {/* Sculpted 5-finger shaded palm */}
    <path
      d="M -8 -6 C -10 2, -9 11, -2 13 C 5 15, 11 12, 12 4 C 13 -3, 9 -8, 2 -8 Z"
      fill={skinColor}
      stroke={INK_OUTER}
      strokeWidth={2.6}
      strokeLinejoin="round"
    />
    {/* Palm shadow crescent */}
    <path d="M -7 5 C -2 12, 8 11, 10 3 C 8 9, -2 10, -7 5 Z" fill={skinDark} opacity={0.42} />
    {/* Opposable thumb */}
    <path
      d="M -7 -2 C -12 0, -12 7, -6 8"
      fill={skinColor}
      stroke={INK_OUTER}
      strokeWidth={2.2}
      strokeLinecap="round"
    />
    {/* Finger crease dividers */}
    <line x1={1} y1={2} x2={1} y2={12} stroke={skinInk} strokeWidth={1.3} strokeLinecap="round" />
    <line x1={5.5} y1={1} x2={5.5} y2={11} stroke={skinInk} strokeWidth={1.3} strokeLinecap="round" />
    <line x1={9} y1={0} x2={9} y2={8.5} stroke={skinInk} strokeWidth={1.2} strokeLinecap="round" />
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
  skinColor = '#DCA98B',
  hairColor = '#1E1B24',
  jacketColor = '#253552',
  shirtColor = '#DEDAD2',
  pantsColor = '#1A202E',
  shoeColor = '#2E2624',
  eyeColor = '#3A2A20',
  hasBeanie = false,
  beanieColor = '#D9A538',
  beanieStripeColor = '#1C2436',
  hasHoodieStrings = true,
  hasZipper = true,
  hasShearlingCollar = false,
  hasGlasses = false,
  hasBeard = false,
  lightDirection = 'top',
  rimLightColor = '#FFD89B',
  rimLightOpacity = 0.78,
  ambientLightTint = '#1A2440',
  ambientLightOpacity = 0.16,
  rightHandProp = 'none',
  actionStartFrame = 0,
  showGroundShadow = true,
  hideLegsWhenSeated = true,
}) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const localF = Math.max(0, frame - actionStartFrame);
  const spec = ARCHETYPE_SCALE[archetype];

  const skinHi = shadeHex(skinColor, 1.11);
  const skinDark = shadeHex(skinColor, 0.73);
  const skinInk = shadeHex(skinColor, 0.56);
  const jacketHi = shadeHex(jacketColor, 1.16);
  const jacketDark = shadeHex(jacketColor, 0.64);
  const pantsDark = shadeHex(pantsColor, 0.7);
  const beanieDark = shadeHex(beanieColor, 0.72);

  // Spherical radial gradient focal point synced to key light direction
  const gradCX = lightDirection === 'left' ? '30%' : lightDirection === 'right' ? '70%' : '54%';
  const gradCY = lightDirection === 'top' ? '26%' : '36%';
  const rimSide = lightDirection === 'left' ? -1 : 1;

  // Deterministic breathing & blink cycle
  const breathY = Math.sin(t * 2.4 + blinkOffsetFrames * 0.2) * 2.1;
  const blinkMod = (frame + blinkOffsetFrames) % 108;
  const isBlinking = blinkMod >= 103 && blinkMod <= 106;

  // Deterministic 7-frame syllable lip-sync
  const TALK_CYCLE: MouthViseme[] = ['open_ah', 'closed', 'open_eh', 'round_oh', 'open_ah', 'smirk'];
  const activeMouth: MouthViseme = isTalking
    ? TALK_CYCLE[Math.floor((frame + blinkOffsetFrames) / 7) % TALK_CYCLE.length]
    : mouth;

  // Kinematic joint angles (SVG clockwise-positive)
  let bodyLean = 0;
  let bodyBobY = breathY;
  let headTilt = Math.sin(t * 1.4 + blinkOffsetFrames) * 1.5;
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
      rightUpperArm = -24;
      rightForearm = -56 + Math.sin(stride) * 3.5;
    } else {
      rightUpperArm = Math.sin(stride) * 22 - 8;
      rightForearm = -14;
    }
  } else if (action === 'sit_relaxed') {
    isSeated = true;
    bodyBobY = breathY * 0.6;
    leftUpperArm = 16;
    leftForearm = -38;
    rightUpperArm = -20;
    rightForearm = -48;
  } else if (action === 'lean_forward') {
    isSeated = true;
    bodyLean = 11;
    headTilt = -6 + (isTalking ? Math.sin(frame * 0.45) * 2.4 : 0);
    leftUpperArm = -18;
    leftForearm = -56;
    rightUpperArm = -26;
    rightForearm = -64;
  } else if (action === 'talk_gesturing') {
    const g = Math.sin(t * 4.2);
    headTilt = Math.sin(t * 3.1) * 2.8;
    leftUpperArm = 16 + g * 5;
    leftForearm = -26 + g * 8;
    rightUpperArm = -32 - g * 12;
    rightForearm = -66 - g * 14;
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

  const hipY = isSeated ? -spec.legH * 0.56 : -spec.legH;
  const shoulderY = hipY - spec.torsoH;
  const headY = shoulderY - 14;
  const faceShiftX = view === 'three_quarter' ? 11 : view === 'profile' ? 22 : 0;

  const lidRatio = isBlinking
    ? 1
    : eyelidMood === 'deadpan'
      ? 0.39
      : eyelidMood === 'tired'
        ? 0.45
        : eyelidMood === 'skeptical'
          ? 0.34
          : eyelidMood === 'angry_v'
            ? 0.32
            : eyelidMood === 'shocked'
              ? 0.0
              : eyelidMood === 'smug'
                ? 0.28
                : 0.12;

  const renderLegs = !(isSeated && hideLegsWhenSeated);

  return (
    <g transform={`translate(${x}, ${y}) scale(${scale * facing}, ${scale})`}>
      <defs>
        {/* Spherical 3D-Illusion Skin Radial Shader */}
        <radialGradient id={`skin-sph-${uid}`} cx={gradCX} cy={gradCY} r="68%">
          <stop offset="0%" stopColor={skinHi} />
          <stop offset="56%" stopColor={skinColor} />
          <stop offset="100%" stopColor={skinDark} />
        </radialGradient>

        {/* Spherical 3D-Illusion Jacket Radial Shader */}
        <radialGradient id={`jacket-sph-${uid}`} cx={gradCX} cy="24%" r="78%">
          <stop offset="0%" stopColor={jacketHi} />
          <stop offset="52%" stopColor={jacketColor} />
          <stop offset="100%" stopColor={jacketDark} />
        </radialGradient>

        {/* Multi-Ring Glossy Iris Shader */}
        <radialGradient id={`iris-${uid}`} cx="42%" cy="62%" r="60%">
          <stop offset="0%" stopColor={shadeHex(eyeColor, 1.45)} />
          <stop offset="60%" stopColor={eyeColor} />
          <stop offset="100%" stopColor={shadeHex(eyeColor, 0.42)} />
        </radialGradient>

        {/* Knit Beanie Radial Shader */}
        <radialGradient id={`beanie-sph-${uid}`} cx={gradCX} cy="25%" r="75%">
          <stop offset="0%" stopColor={shadeHex(beanieColor, 1.18)} />
          <stop offset="58%" stopColor={beanieColor} />
          <stop offset="100%" stopColor={beanieDark} />
        </radialGradient>

        <clipPath id={`head-clip-${uid}`}>
          <path d="M -46 -46 C -48 -88, -28 -106, 0 -106 C 28 -106, 48 -88, 46 -46 C 45 -18, 28 2, 0 4 C -28 2, -45 -18, -46 -46 Z" />
        </clipPath>
        <clipPath id={`torso-clip-${uid}`}>
          <path
            d={`M ${-spec.shoulderW * 0.66} ${shoulderY + 8}
                Q 0 ${shoulderY - 6} ${spec.shoulderW * 0.66} ${shoulderY + 8}
                L ${spec.shoulderW * 0.56} ${hipY + 10}
                Q 0 ${hipY + 18} ${-spec.shoulderW * 0.56} ${hipY + 10} Z`}
          />
        </clipPath>
      </defs>

      {/* Soft elliptical ground contact shadow (only when standing) */}
      {showGroundShadow && renderLegs && (
        <ellipse cx={0} cy={5} rx={spec.shoulderW * 0.84} ry={13} fill="rgba(6, 5, 14, 0.54)" />
      )}

      <g transform={`translate(0, ${bodyBobY})`}>
        {/* LEGS + LAYERED SNEAKERS (Cleanly hidden when seated behind booth/table) */}
        {renderLegs && (
          <>
            {[
              { side: -1, thigh: leftThigh, shin: leftShin, fill: pantsDark },
              { side: 1, thigh: rightThigh, shin: rightShin, fill: pantsColor },
            ].map((leg, i) => (
              <g key={i} transform={`translate(${leg.side * spec.shoulderW * 0.25}, ${hipY}) rotate(${leg.thigh})`}>
                <rect x={-15.5} y={0} width={31} height={spec.legH * 0.54} rx={12} fill={leg.fill} stroke={INK_OUTER} strokeWidth={3.1} />
                <g transform={`translate(0, ${spec.legH * 0.48}) rotate(${leg.shin})`}>
                  <rect x={-13.5} y={0} width={27} height={spec.legH * 0.5} rx={9} fill={leg.fill} stroke={INK_OUTER} strokeWidth={3.0} />
                  {/* Layered Sneaker with rubber midsole & laces */}
                  <g transform={`translate(0, ${spec.legH * 0.44})`}>
                    <path
                      d="M -15 0 L 18 0 C 25 4, 25 14, 16 16 L -16 16 Z"
                      fill={shoeColor}
                      stroke={INK_OUTER}
                      strokeWidth={3.0}
                      strokeLinejoin="round"
                    />
                    <path d="M -15 11 L 23 11 L 21 16 L -15 16 Z" fill="#DEDAD0" stroke={INK_OUTER} strokeWidth={2.0} />
                    <line x1={3} y1={3} x2={9} y2={5} stroke="#E8E4DC" strokeWidth={1.6} strokeLinecap="round" />
                    <line x1={6} y1={6} x2={12} y2={8} stroke="#E8E4DC" strokeWidth={1.6} strokeLinecap="round" />
                  </g>
                </g>
              </g>
            ))}
          </>
        )}

        {/* UPPER BODY PIVOT */}
        <g transform={`translate(0, ${hipY}) rotate(${bodyLean}) translate(0, ${-hipY})`}>
          {/* FAR / LEFT ARM */}
          <g transform={`translate(${-spec.shoulderW * 0.64}, ${shoulderY + 14}) rotate(${leftUpperArm})`}>
            <rect x={-spec.armW * 0.5} y={0} width={spec.armW} height={spec.torsoH * 0.5} rx={spec.armW * 0.46} fill={jacketDark} stroke={INK_OUTER} strokeWidth={3.0} />
            <g transform={`translate(0, ${spec.torsoH * 0.46}) rotate(${leftForearm})`}>
              <rect x={-spec.armW * 0.46} y={0} width={spec.armW * 0.92} height={spec.torsoH * 0.44} rx={spec.armW * 0.42} fill={jacketDark} stroke={INK_OUTER} strokeWidth={2.9} />
              {/* Ribbed wrist cuff */}
              <rect x={-spec.armW * 0.46} y={spec.torsoH * 0.36} width={spec.armW * 0.92} height={9} rx={3} fill={shadeHex(jacketDark, 0.8)} stroke={INK_OUTER} strokeWidth={2.0} />
              <g transform={`translate(0, ${spec.torsoH * 0.46})`}>
                <DetailedHandWithProp skinColor={skinColor} skinDark={skinDark} skinInk={skinInk} prop="none" rimColor={rimLightColor} />
              </g>
            </g>
          </g>

          {/* TORSO (Ultra-Detailed Layered Jacket / Hoodie / Trench) */}
          <g>
            <path
              d={`M ${-spec.shoulderW * 0.66} ${shoulderY + 8}
                  Q 0 ${shoulderY - 6} ${spec.shoulderW * 0.66} ${shoulderY + 8}
                  L ${spec.shoulderW * 0.56} ${hipY + 10}
                  Q 0 ${hipY + 18} ${-spec.shoulderW * 0.56} ${hipY + 10} Z`}
              fill={`url(#jacket-sph-${uid})`}
              stroke={INK_OUTER}
              strokeWidth={3.2}
              strokeLinejoin="round"
            />
            <g clipPath={`url(#torso-clip-${uid})`}>
              {/* Scene ambient light wash */}
              <rect x={-140} y={shoulderY - 20} width={280} height={spec.torsoH + 50} fill={ambientLightTint} opacity={ambientLightOpacity} />
              {/* Cinema Rim-Light Edge Highlight */}
              <path
                d={
                  rimSide > 0
                    ? `M ${spec.shoulderW * 0.62} ${shoulderY + 10} L ${spec.shoulderW * 0.53} ${hipY + 6}`
                    : `M ${-spec.shoulderW * 0.62} ${shoulderY + 10} L ${-spec.shoulderW * 0.53} ${hipY + 6}`
                }
                stroke={rimLightColor}
                strokeWidth={3.0}
                strokeLinecap="round"
                opacity={rimLightOpacity}
              />
            </g>

            {/* Detailed front clothing craft */}
            {view !== 'back' && (
              <>
                <path d={`M -13 ${shoulderY + 5} L 0 ${shoulderY + 34} L 13 ${shoulderY + 5} Z`} fill={shirtColor} stroke={INK_INNER} strokeWidth={1.8} />
                {hasZipper && (
                  <>
                    <line x1={0} y1={shoulderY + 34} x2={0} y2={hipY + 10} stroke={INK_INNER} strokeWidth={2.0} />
                    <rect x={-2.5} y={shoulderY + 36} width={5} height={8} rx={1.5} fill="#B8C0CC" stroke={INK_OUTER} strokeWidth={1.2} />
                  </>
                )}
                {/* Stitched Side Pockets */}
                <path
                  d={`M ${-spec.shoulderW * 0.44} ${hipY - 24} L ${-spec.shoulderW * 0.16} ${hipY - 14} L ${-spec.shoulderW * 0.18} ${hipY + 2} L ${-spec.shoulderW * 0.46} ${hipY - 2} Z`}
                  fill="rgba(0,0,0,0.14)"
                  stroke={INK_INNER}
                  strokeWidth={1.5}
                />
                <path
                  d={`M ${spec.shoulderW * 0.44} ${hipY - 24} L ${spec.shoulderW * 0.16} ${hipY - 14} L ${spec.shoulderW * 0.18} ${hipY + 2} L ${spec.shoulderW * 0.46} ${hipY - 2} Z`}
                  fill="rgba(0,0,0,0.14)"
                  stroke={INK_INNER}
                  strokeWidth={1.5}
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

          {/* NECK + UNDER-CHIN CAST SHADOW */}
          <g>
            <rect x={-11.5} y={headY - 4} width={23} height={23} rx={6} fill={skinDark} stroke={INK_OUTER} strokeWidth={2.8} />
            <ellipse cx={0} cy={headY + 3} rx={12} ry={5.5} fill="rgba(10, 8, 22, 0.45)" />
          </g>

          {/* HEAD (Spherical 3D-Illusion Shaded + Ultra-Detailed Face) */}
          <g transform={`translate(0, ${headY}) rotate(${headTilt}) scale(${spec.headScale})`}>
            {/* Ear with inner detail */}
            {view !== 'back' && (
              <g transform={`translate(${-44 + faceShiftX * 0.25}, -42)`}>
                <ellipse cx={0} cy={0} rx={8} ry={11.5} fill={skinColor} stroke={INK_OUTER} strokeWidth={2.8} />
                <path d="M -2 -4 C 2 -4, 3 2, -1 5" fill="none" stroke={skinInk} strokeWidth={1.5} strokeLinecap="round" />
              </g>
            )}

            {/* Sculpted squircle-jaw head silhouette */}
            <path
              d="M -46 -46 C -48 -88, -28 -106, 0 -106 C 28 -106, 48 -88, 46 -46 C 45 -18, 28 2, 0 4 C -28 2, -45 -18, -46 -46 Z"
              fill={`url(#skin-sph-${uid})`}
              stroke={INK_OUTER}
              strokeWidth={3.2}
            />

            {/* Clipped Ambient Tint, Under-Hair Shadow & Cinema Rim-Light */}
            <g clipPath={`url(#head-clip-${uid})`}>
              {/* Scene light-wash cohesion */}
              <rect x={-55} y={-115} width={110} height={130} fill={ambientLightTint} opacity={ambientLightOpacity} />
              {/* Under-beanie / bangs soft cast shadow across upper forehead */}
              <path d="M -50 -74 Q 0 -64 50 -74 L 50 -54 Q 0 -46 -50 -54 Z" fill="rgba(12, 10, 24, 0.24)" />
              {/* Subtle warm cheek glow */}
              {view !== 'back' && (
                <>
                  <ellipse cx={-22 + faceShiftX} cy={-31} rx={9} ry={4.5} fill="#E27A6E" opacity={0.14} />
                  <ellipse cx={22 + faceShiftX} cy={-31} rx={9} ry={4.5} fill="#E27A6E" opacity={0.14} />
                </>
              )}
              {/* Rim-Light Edge Highlight */}
              <path
                d={
                  rimSide > 0
                    ? 'M 26 -102 C 45 -86, 46 -46, 41 -18'
                    : 'M -26 -102 C -45 -86, -46 -46, -41 -18'
                }
                fill="none"
                stroke={rimLightColor}
                strokeWidth={3.6}
                strokeLinecap="round"
                opacity={rimLightOpacity}
              />
            </g>

            {/* FACE FEATURES */}
            {view !== 'back' && (
              <g transform={`translate(${faceShiftX}, 0)`}>
                {/* Sculpted Nose + Soft Drop Shadow */}
                <ellipse cx={1} cy={-31} rx={4.2} ry={2.0} fill="rgba(22, 12, 18, 0.16)" />
                <path d="M 1 -44 L 4.5 -35 L -1.5 -33" fill="none" stroke={skinInk} strokeWidth={1.7} strokeLinecap="round" strokeLinejoin="round" />

                {/* ULTRA-DETAILED MULTI-RING GLOSSY EYES */}
                {[-17.5, 17.5].map((ex, idx) => {
                  const isRightEye = idx === 1;
                  const eyeLidDrop = eyelidMood === 'skeptical' ? (isRightEye ? 0.14 : 0.45) : lidRatio;
                  const browTilt =
                    eyelidMood === 'angry_v'
                      ? isRightEye ? -18 : 18
                      : eyelidMood === 'skeptical'
                        ? isRightEye ? -11 : 4
                        : eyelidMood === 'tired'
                          ? isRightEye ? 12 : -12
                          : 0;
                  const browY = eyelidMood === 'shocked' ? -67 : eyelidMood === 'skeptical' && isRightEye ? -65 : -61;

                  return (
                    <g key={ex} transform={`translate(${ex}, -48)`}>
                      {/* Sclera */}
                      <ellipse cx={0} cy={0} rx={11.8} ry={10.8} fill="#F5F3EE" stroke={INK_OUTER} strokeWidth={2.4} />
                      {/* Top Sclera Cast Shadow from upper eyelid (instant 3D eye depth!) */}
                      <path
                        d={`M -11.5 ${-10 + eyeLidDrop * 20} L 11.5 ${-10 + eyeLidDrop * 20} L 11.5 ${-4 + eyeLidDrop * 18} L -11.5 ${-4 + eyeLidDrop * 18} Z`}
                        fill="rgba(20, 24, 42, 0.16)"
                      />
                      {/* Multi-Ring Glossy Iris + Pupil + Dual Catchlights */}
                      {!isBlinking && (
                        <g transform={`translate(${lookX * 4.2}, ${lookY * 3.2})`}>
                          <circle cx={0} cy={0} r={6.6} fill={`url(#iris-${uid})`} stroke={shadeHex(eyeColor, 0.35)} strokeWidth={1.5} />
                          <circle cx={0} cy={0} r={3.3} fill="#0B0910" />
                          <circle cx={-2.4} cy={-2.6} r={2.3} fill="#FFFFFF" />
                          <circle cx={2.3} cy={2.2} r={1.15} fill="#FFFFFF" opacity={0.88} />
                        </g>
                      )}
                      {/* Opaque Upper Eyelid Mask */}
                      {eyeLidDrop > 0.02 && (
                        <path
                          d={`M -12.8 -11.8 L 12.8 -11.8 L 12.8 ${-11 + eyeLidDrop * 22} L -12.8 ${-11 + eyeLidDrop * 22} Z`}
                          fill={skinColor}
                        />
                      )}
                      {/* Thick Tapered Upper Lash Arc */}
                      <path
                        d={`M -12.5 ${-10 + eyeLidDrop * 21} Q 0 ${-13.2 + eyeLidDrop * 21} 12.5 ${-10 + eyeLidDrop * 21}`}
                        fill="none"
                        stroke={INK_OUTER}
                        strokeWidth={3.8}
                        strokeLinecap="round"
                      />
                      {/* Subtle Under-Eye Crease */}
                      <path d="M -8 12.5 Q 0 14.2 8 12.5" fill="none" stroke={skinInk} strokeWidth={1.2} opacity={0.45} strokeLinecap="round" />
                      {/* Tapered Expressive Eyebrow */}
                      <path
                        d="M -11.5 0 Q 0 -4.2 11.5 0"
                        transform={`translate(0, ${browY + 48}) rotate(${browTilt})`}
                        fill="none"
                        stroke={hairColor}
                        strokeWidth={4.0}
                        strokeLinecap="round"
                      />
                    </g>
                  );
                })}

                {hasGlasses && (
                  <g stroke={INK_OUTER} strokeWidth={2.2} fill="rgba(255,255,255,0.08)">
                    <circle cx={-17.5} cy={-48} r={14.5} />
                    <circle cx={17.5} cy={-48} r={14.5} />
                    <line x1={-3} y1={-48} x2={3} y2={-48} />
                  </g>
                )}

                {hasBeard && (
                  <path
                    d="M -32 -28 C -30 -4, -14 5, 0 5 C 14 5, 30 -4, 32 -28 C 22 -18, 12 -22, 0 -22 C -12 -22, -22 -18, -32 -28 Z"
                    fill={hairColor}
                    stroke={INK_OUTER}
                    strokeWidth={2.4}
                  />
                )}

                {/* 9-SHAPE VISEME MOUTH */}
                <g transform="translate(0, -18.5)">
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

            {/* RIBBED KNIT BEANIE OR LAYERED SHADED HAIR */}
            {hasBeanie ? (
              <g>
                <path
                  d="M -47 -64 C -48 -106, -24 -116, 0 -116 C 24 -116, 48 -106, 47 -64 Z"
                  fill={`url(#beanie-sph-${uid})`}
                  stroke={INK_OUTER}
                  strokeWidth={3.1}
                />
                {/* Vertical knit rib texture lines */}
                {[-28, -14, 0, 14, 28].map((rx) => (
                  <path key={rx} d={`M ${rx} -113 Q ${rx * 1.08} -90 ${rx * 1.04} -66`} fill="none" stroke={beanieDark} strokeWidth={1.4} opacity={0.55} />
                ))}
                <path d="M -47 -76 Q 0 -82 47 -76 L 47 -66 Q 0 -72 -47 -66 Z" fill={beanieStripeColor} stroke={INK_OUTER} strokeWidth={2.2} />
                <path d="M -49 -64 Q 0 -70 49 -64 L 48 -56 Q 0 -62 -48 -56 Z" fill={`url(#beanie-sph-${uid})`} stroke={INK_OUTER} strokeWidth={2.8} />
              </g>
            ) : (
              <g>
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
                {/* Subtle hair specular sheen arc */}
                <path d="M -22 -96 Q 4 -104 26 -90" fill="none" stroke={rimLightColor} strokeWidth={2.6} opacity={0.32} strokeLinecap="round" />
              </g>
            )}
          </g>

          {/* NEAR / RIGHT ARM + RIBBED CUFF + PROP SOCKET */}
          <g transform={`translate(${spec.shoulderW * 0.64}, ${shoulderY + 14}) rotate(${rightUpperArm})`}>
            <rect x={-spec.armW * 0.5} y={0} width={spec.armW} height={spec.torsoH * 0.5} rx={spec.armW * 0.46} fill={`url(#jacket-sph-${uid})`} stroke={INK_OUTER} strokeWidth={3.0} />
            <g transform={`translate(0, ${spec.torsoH * 0.46}) rotate(${rightForearm})`}>
              <rect x={-spec.armW * 0.46} y={0} width={spec.armW * 0.92} height={spec.torsoH * 0.44} rx={spec.armW * 0.42} fill={`url(#jacket-sph-${uid})`} stroke={INK_OUTER} strokeWidth={2.9} />
              {/* Ribbed wrist cuff */}
              <rect x={-spec.armW * 0.46} y={spec.torsoH * 0.36} width={spec.armW * 0.92} height={9} rx={3} fill={jacketDark} stroke={INK_OUTER} strokeWidth={2.0} />
              <g transform={`translate(0, ${spec.torsoH * 0.46})`}>
                <DetailedHandWithProp skinColor={skinColor} skinDark={skinDark} skinInk={skinInk} prop={rightHandProp} rimColor={rimLightColor} />
              </g>
            </g>
          </g>
        </g>
      </g>
    </g>
  );
};
