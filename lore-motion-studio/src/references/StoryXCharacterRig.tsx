import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type ExpressionType =
  | "stern"
  | "angry"
  | "sad"
  | "smirk"
  | "calm_smile"
  | "shocked";

export type CharacterAction =
  | "idle_alive"
  | "walk_in"
  | "walk_across"
  | "nod"
  | "flinch"
  | "talk_gesturing";

export type ArmPose = "idle" | "wave" | "point" | "hand_on_hip" | "raised_gesture";

export interface StoryXCharacterProps {
  /** Target X center coordinate (0..1920) */
  x: number;
  /** Y anchor: for MCU use 700..750 (torso bleeds past 1080); for standing use ground plane (~905) */
  y: number;
  scale?: number;
  mode: "mcu" | "standing";
  ageStage?: "child" | "young_adult" | "weathered";
  expression: ExpressionType;
  /** Optional expression shift after a specific frame (e.g. sad -> stern when handed rifle) */
  expressionAfter?: { frame: number; expression: ExpressionType };
  /** Kinetic behavior — guarantees characters visibly move in every shot */
  action?: CharacterAction;
  actionFrame?: number;
  walkFromX?: number;
  walkDurationFrames?: number;
  leftArmPose?: ArmPose;
  rightArmPose?: ArmPose;
  /** Eye pupil glance target (-1 = left, 0 = center, +1 = right) */
  lookTargetX?: number;
  lookTargetY?: number;
  /** Smoothly shift eye glance after a specific frame */
  lookShift?: { frame: number; toX: number; toY?: number };
  skinTone?: string;
  hairColor?: string;
  hairStyle?: "short_crop" | "curly" | "slick_back" | "helmet";
  helmetColor?: string;
  topColor?: string;
  topStyle?: "sweater" | "uniform" | "jacket" | "striped_sweater";
  stripeColor?: string;
  pantsColor?: string;
  hasEyebrowScar?: boolean;
  hasStubble?: boolean;
  blinkOffsetFrames?: number;
  isTalking?: boolean;
}

const INK = "#161412";

/**
 * Story of X v4.0 Kinetic Front-Facing Anatomical Character Rig
 * - REAL VISIBLE MOTION: walk cycles (leg stride + bounce + arm swing), waving/pointing/gesturing arms,
 *   eye pupil saccades/tracking, head nods, impact flinches, visible breathing, and talking lip-sync.
 * - ANTI-FLOATING MCU GUARANTEE: MCU torso extends +460px downward so shoulders bleed cleanly past y=1080.
 */
export const StoryXCharacterRig: React.FC<StoryXCharacterProps> = ({
  x,
  y,
  scale = 1,
  mode,
  ageStage = "young_adult",
  expression,
  expressionAfter,
  action = "idle_alive",
  actionFrame = 0,
  walkFromX,
  walkDurationFrames = 38,
  leftArmPose = "idle",
  rightArmPose = "idle",
  lookTargetX = 0,
  lookTargetY = 0,
  lookShift,
  skinTone = "#D8A684",
  hairColor = "#241C18",
  hairStyle = "short_crop",
  helmetColor = "#535C4B",
  topColor = "#4D5A49",
  topStyle = "uniform",
  stripeColor = "#C97F2E",
  pantsColor = "#434A54",
  hasEyebrowScar = false,
  hasStubble = false,
  blinkOffsetFrames = 0,
  isTalking = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const activeExpression: ExpressionType =
    expressionAfter && frame >= expressionAfter.frame
      ? expressionAfter.expression
      : expression;

  // 1. WALK CYCLE & POSITION COMPUTATION
  const isWalking =
    (action === "walk_in" && frame < actionFrame + walkDurationFrames) ||
    action === "walk_across";

  const walkProgress =
    action === "walk_in"
      ? interpolate(
          frame,
          [actionFrame, actionFrame + walkDurationFrames],
          [0, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        )
      : action === "walk_across"
      ? (frame - actionFrame) / Math.max(1, walkDurationFrames)
      : 1;

  const currentX =
    walkFromX !== undefined
      ? interpolate(walkProgress, [0, 1], [walkFromX, x])
      : x;

  const stridePhase = isWalking ? (frame - actionFrame) * 0.42 : 0;
  const walkBounceY = isWalking ? -Math.abs(Math.sin(stridePhase)) * 10 : 0;
  const walkLeanDeg = isWalking
    ? Math.sin(stridePhase) * 2.8 + (walkFromX !== undefined && walkFromX < x ? 2.5 : -2.5)
    : 0;
  const leftLegRot = isWalking ? Math.sin(stridePhase) * 22 : 0;
  const rightLegRot = isWalking ? -Math.sin(stridePhase) * 22 : 0;

  // 2. VISIBLE BREATHING, HEAD NOD, FLINCH & TALK MOTION
  const breath = Math.sin((frame + blinkOffsetFrames) / (fps * 0.55));
  const torsoOffsetY = breath * (mode === "mcu" ? 4.8 : 2.8);
  const shoulderLiftY = breath * (mode === "mcu" ? 3.2 : 1.8);

  // Subtle ambient head bob + expressive nod/flinch
  let headTilt = Math.sin((frame + blinkOffsetFrames) / (fps * 0.95)) * 2.1;
  let headOffsetY = breath * (mode === "mcu" ? 2.6 : 1.5);
  let headOffsetX = 0;

  if (action === "nod" && frame >= actionFrame) {
    const nt = frame - actionFrame;
    if (nt <= 28) {
      headOffsetY += Math.sin((nt / 28) * Math.PI * 2) * 8;
      headTilt += Math.sin((nt / 28) * Math.PI * 2) * 3.5;
    }
  }

  if (action === "flinch" && frame >= actionFrame) {
    const ft = frame - actionFrame;
    const flinchSpring = spring({
      frame: ft,
      fps,
      config: { damping: 12, stiffness: 260 },
    });
    const settle = interpolate(ft, [8, 28], [1, 0], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    const impulse = flinchSpring * settle;
    headOffsetX -= impulse * 12;
    headOffsetY += impulse * 9;
    headTilt -= impulse * 5.5;
  }

  if (action === "talk_gesturing" || isTalking) {
    headTilt += Math.sin(frame * 0.32) * 2.6;
    headOffsetY += Math.sin(frame * 0.64) * 2.2;
  }

  // 3. NATURAL BLINK + EYE PUPIL TRACKING (SACCADES)
  const blinkCycle = (frame + blinkOffsetFrames) % Math.round(fps * 3.1);
  const isBlinking = blinkCycle >= 0 && blinkCycle <= 3;

  let pupilX = lookTargetX;
  let pupilY = lookTargetY;
  if (lookShift) {
    const lp = interpolate(frame, [lookShift.frame, lookShift.frame + 7], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    pupilX = interpolate(lp, [0, 1], [lookTargetX, lookShift.toX]);
    pupilY = interpolate(lp, [0, 1], [lookTargetY, lookShift.toY ?? lookTargetY]);
  }
  const clampedPupilX = Math.max(-1, Math.min(1, pupilX)) * 5.2;
  const clampedPupilY = Math.max(-1, Math.min(1, pupilY)) * 2.4;

  const talkOpen =
    isTalking || action === "talk_gesturing"
      ? Math.max(0, Math.sin(frame * 0.9) * 0.55 + Math.cos(frame * 0.43) * 0.35)
      : 0;

  const uid = `sx_${Math.round(x)}_${Math.round(y)}_${blinkOffsetFrames}`;

  // 4. ARTICULATED ARM ANGLES (Standing Mode)
  const computeArmAngles = (side: "left" | "right", pose: ArmPose) => {
    const dir = side === "left" ? -1 : 1;
    if (isWalking) {
      const swing = (side === "left" ? -1 : 1) * Math.sin(stridePhase) * 24;
      return { upper: swing, lower: Math.abs(swing) * 0.45 * dir };
    }
    const idleSway = Math.sin((frame + blinkOffsetFrames) * 0.08 + (side === "left" ? 0 : 1.4)) * 3.2;
    switch (pose) {
      case "wave": {
        const waveOsc = Math.sin(frame * 0.45) * 22;
        return { upper: dir * -128, lower: dir * (-24 + waveOsc) };
      }
      case "point": {
        const pointBob = Math.sin(frame * 0.25) * 5;
        return { upper: dir * -78 + pointBob, lower: dir * -8 };
      }
      case "hand_on_hip":
        return { upper: dir * -32, lower: dir * 68 };
      case "raised_gesture": {
        const g = Math.sin(frame * 0.35) * 14;
        return { upper: dir * (-42 + g), lower: dir * (-58 - g * 0.8) };
      }
      case "idle":
      default:
        return { upper: idleSway, lower: idleSway * 0.5 };
    }
  };

  const renderEyebrows = () => {
    let leftRot = 0;
    let rightRot = 0;
    let yShift = talkOpen > 0.35 ? -2.5 : 0;

    if (activeExpression === "stern") {
      leftRot = 7;
      rightRot = -7;
      yShift += 2;
    } else if (activeExpression === "angry") {
      leftRot = 14;
      rightRot = -14;
      yShift += 4;
    } else if (activeExpression === "sad") {
      leftRot = -10;
      rightRot = 10;
      yShift -= 2;
    } else if (activeExpression === "smirk") {
      leftRot = 4;
      rightRot = -9;
    } else if (activeExpression === "shocked") {
      leftRot = -6;
      rightRot = 6;
      yShift -= 10;
    }

    return (
      <g transform={`translate(0, ${yShift})`}>
        <g transform={`translate(-31, -24) rotate(${leftRot})`}>
          <path
            d="M -21 4 Q -8 -7 19 -1 Q 21 5 17 7 Q -4 3 -19 9 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={1.1}
          />
          {hasEyebrowScar && (
            <line x1={-5} y1={-5} x2={-3} y2={9} stroke={skinTone} strokeWidth={3.6} />
          )}
        </g>
        <g transform={`translate(31, -24) rotate(${rightRot})`}>
          <path
            d="M -19 -1 Q 8 -7 21 4 L 19 9 Q 4 3 -17 7 Q -21 5 -19 -1 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={1.1}
          />
        </g>
        {(activeExpression === "stern" || activeExpression === "angry") && (
          <g stroke={INK} strokeWidth={1.1} opacity={0.45} strokeLinecap="round">
            <line x1={-5} y1={-25} x2={-4} y2={-17} />
            <line x1={5} y1={-25} x2={4} y2={-17} />
          </g>
        )}
      </g>
    );
  };

  const renderMouth = () => {
    if (talkOpen > 0.28) {
      const h = 4 + talkOpen * 9;
      return (
        <g transform="translate(0, 48)">
          <ellipse cx={0} cy={0} rx={15} ry={h} fill="#472322" stroke={INK} strokeWidth={1.9} />
          <path d="M -10 -2 Q 0 -4 10 -2" stroke="#EDE7DA" strokeWidth={2.4} strokeLinecap="round" />
        </g>
      );
    }

    switch (activeExpression) {
      case "stern":
        return (
          <g transform="translate(0, 50)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -22 4 Q 0 -5 22 4" strokeWidth={2.2} />
            <path d="M -23 2 Q -25 6 -22 9" strokeWidth={1.2} opacity={0.55} />
            <path d="M 23 2 Q 25 6 22 9" strokeWidth={1.2} opacity={0.55} />
            <path d="M -9 10 Q 0 13 9 10" strokeWidth={1.2} opacity={0.35} />
          </g>
        );
      case "angry":
        return (
          <g transform="translate(0, 50)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -23 7 Q 0 -8 23 7" strokeWidth={2.4} />
            <path d="M -11 11 Q 0 14 11 11" strokeWidth={1.2} opacity={0.4} />
          </g>
        );
      case "sad":
        return (
          <g transform="translate(0, 51)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -18 5 Q 0 -4 18 5" strokeWidth={2.0} />
          </g>
        );
      case "smirk":
        return (
          <g transform="translate(0, 49)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -18 3 Q 4 5 22 -5" strokeWidth={2.1} />
            <path d="M 21 -7 Q 25 -4 23 0" strokeWidth={1.2} opacity={0.5} />
          </g>
        );
      case "calm_smile":
        return (
          <g transform="translate(0, 46)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -20 -2 Q 0 12 20 -2" strokeWidth={2.2} />
            <path d="M -21 -4 Q -24 -1 -20 2" strokeWidth={1.1} opacity={0.45} />
            <path d="M 21 -4 Q 24 -1 20 2" strokeWidth={1.1} opacity={0.45} />
          </g>
        );
      case "shocked":
        return (
          <ellipse cx={0} cy={50} rx={11} ry={14} fill="#472322" stroke={INK} strokeWidth={2.1} />
        );
    }
  };

  const renderHead = () => {
    const headScale = ageStage === "child" ? 1.06 : 1;
    return (
      <g transform={`translate(${headOffsetX}, ${headOffsetY}) rotate(${headTilt}) scale(${headScale})`}>
        <defs>
          <linearGradient id={`${uid}_skin`} x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor={skinTone} />
            <stop offset="68%" stopColor={skinTone} />
            <stop offset="100%" stopColor="#B88363" />
          </linearGradient>
          <clipPath id={`${uid}_headClip`}>
            <path d="M -56 -54 C -58 -108, 58 -108, 56 -54 C 57 4, 49 44, 34 66 C 18 88, -18 88, -34 66 C -49 44, -57 4, -56 -54 Z" />
          </clipPath>
        </defs>

        {/* Ears */}
        <g>
          <path d="M -55 -20 C -71 -22, -72 18, -53 24 Z" fill="#C99473" stroke={INK} strokeWidth={2.2} />
          <path d="M -58 -10 C -65 -6, -65 10, -56 15" fill="none" stroke={INK} strokeWidth={1.3} opacity={0.65} />
          <path d="M 55 -20 C 71 -22, 72 18, 53 24 Z" fill="#BE8868" stroke={INK} strokeWidth={2.2} />
          <path d="M 58 -10 C 65 -6, 65 10, 56 15" fill="none" stroke={INK} strokeWidth={1.3} opacity={0.65} />
        </g>

        {/* Elongated Sculpted Head */}
        <path
          d="M -56 -54 C -58 -108, 58 -108, 56 -54 C 57 4, 49 44, 34 66 C 18 88, -18 88, -34 66 C -49 44, -57 4, -56 -54 Z"
          fill={`url(#${uid}_skin)`}
          stroke={INK}
          strokeWidth={2.4}
          strokeLinejoin="round"
        />

        {/* Internal Directional Shadow + Stubble */}
        <g clipPath={`url(#${uid}_headClip)`}>
          <path d="M 18 -110 L 70 -110 L 70 95 L 22 95 C 36 45, 36 -25, 18 -110 Z" fill="#2B1A14" opacity={0.14} />
          {hasStubble && (
            <g>
              <path d="M -58 14 C -42 36, -24 34, 0 34 C 24 34, 42 36, 58 14 L 58 95 L -58 95 Z" fill="#3E2A1E" opacity={0.28} />
              {Array.from({ length: 44 }).map((_, i) => {
                const px = ((i * 37) % 86) - 43;
                const py = 38 + ((i * 23) % 44);
                return <circle key={i} cx={px} cy={py} r={1.05} fill="#2A1C15" opacity={0.44} />;
              })}
            </g>
          )}
        </g>

        {/* Weathered Forehead & Nasolabial Lines */}
        {ageStage === "weathered" && (
          <g stroke={INK} strokeWidth={1.1} opacity={0.34} fill="none" strokeLinecap="round">
            <path d="M -26 -44 Q 0 -47 26 -44" />
            <path d="M -20 -52 Q 0 -54 20 -52" />
            <path d="M -30 28 Q -34 40 -26 50" />
            <path d="M 30 28 Q 34 40 26 50" />
          </g>
        )}

        {/* Almond Eyes with Animated Pupil Tracking & Blink */}
        {[-29, 29].map((ex, idx) => (
          <g key={idx} transform={`translate(${ex}, -7)`}>
            {isBlinking ? (
              <path d="M -16 1 Q 0 5 16 1" fill="none" stroke={INK} strokeWidth={2.4} strokeLinecap="round" />
            ) : (
              <>
                <defs>
                  <clipPath id={`${uid}_eye_${idx}`}>
                    <path d="M -16 1 Q 0 -9 16 1 Q 0 9 -16 1 Z" />
                  </clipPath>
                </defs>
                <path d="M -16 1 Q 0 -9 16 1 Q 0 9 -16 1 Z" fill="#F4F1EA" stroke={INK} strokeWidth={1.6} />
                <g clipPath={`url(#${uid}_eye_${idx})`}>
                  <circle cx={clampedPupilX} cy={0.5 + clampedPupilY} r={5.4} fill="#3E2B20" />
                  <circle cx={clampedPupilX} cy={0.5 + clampedPupilY} r={2.7} fill="#0E0D0C" />
                  <circle cx={clampedPupilX - 1.8} cy={-1.5 + clampedPupilY} r={1.3} fill="#FFFFFF" />
                </g>
                <path d="M -17 1 Q 0 -10 17 1" fill="none" stroke={INK} strokeWidth={2.6} strokeLinecap="round" />
              </>
            )}
            <path d="M -12 9 Q 0 13 12 9" fill="none" stroke={INK} strokeWidth={1.1} opacity={0.35} />
          </g>
        ))}

        {renderEyebrows()}

        {/* Sculpted Nose Bridge + Nostrils */}
        <g>
          <path d="M 1 -16 L 6 19 C 11 24, 11 31, 4 32 L -4 32 C -11 31, -11 24, -6 19" fill="#C79271" opacity={0.4} />
          <path
            d="M -1 -14 L -3 19 C -11 22, -11 30, -3 31 Q 0 33 3 31 C 11 30, 11 22, 5 18"
            fill="none"
            stroke={INK}
            strokeWidth={1.5}
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          <circle cx={-4.5} cy={27.5} r={1.8} fill={INK} opacity={0.7} />
          <circle cx={4.5} cy={27.5} r={1.8} fill={INK} opacity={0.7} />
        </g>

        {renderMouth()}

        {/* Hair / Helmet */}
        {hairStyle === "short_crop" && (
          <path
            d="M -56 -48 C -60 -94, -26 -112, 0 -112 C 26 -112, 60 -94, 56 -48 C 46 -72, 24 -79, 0 -79 C -24 -79, -46 -72, -56 -48 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={2.3}
            strokeLinejoin="round"
          />
        )}
        {hairStyle === "curly" && (
          <path
            d="M -58 -44 C -68 -68, -56 -96, -34 -104 C -16 -116, 16 -116, 34 -104 C 56 -96, 68 -68, 58 -44 C 48 -64, 34 -72, 18 -68 C 6 -76, -6 -76, -18 -68 C -34 -72, -48 -64, -58 -44 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={2.3}
          />
        )}
        {hairStyle === "slick_back" && (
          <path
            d="M -56 -52 C -58 -102, -20 -118, 8 -116 C 36 -114, 58 -94, 56 -52 C 42 -82, 12 -86, -16 -82 C -36 -79, -48 -70, -56 -52 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={2.3}
          />
        )}
        {hairStyle === "helmet" && (
          <g>
            <path d="M -54 -56 L -50 -42 M 54 -56 L 50 -42" stroke={hairColor} strokeWidth={3} />
            <defs>
              <linearGradient id={`${uid}_helm`} x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor={helmetColor} />
                <stop offset="35%" stopColor="#6D7864" />
                <stop offset="100%" stopColor="#3B4236" />
              </linearGradient>
            </defs>
            <path
              d="M -70 -56 C -70 -122, -38 -144, 0 -144 C 38 -144, 70 -122, 70 -56 L 76 -47 Q 0 -38 -76 -47 Z"
              fill={`url(#${uid}_helm)`}
              stroke={INK}
              strokeWidth={2.6}
              strokeLinejoin="round"
            />
            <path d="M -72 -53 Q 0 -46 72 -53" fill="none" stroke={INK} strokeWidth={1.6} opacity={0.7} />
          </g>
        )}
      </g>
    );
  };

  // =========================================================================
  // MCU MODE — Extended +460px Torso Guarantees Zero Mid-Air Cut-Offs!
  // Recommended placement: y={715}, scale={1.48}
  // =========================================================================
  if (mode === "mcu") {
    return (
      <g transform={`translate(${currentX}, ${y}) scale(${scale})`}>
        <g transform={`translate(0, ${torsoOffsetY})`}>
          <defs>
            <linearGradient id={`${uid}_top`} x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor={topColor} />
              <stop offset="100%" stopColor="#232926" />
            </linearGradient>
          </defs>

          {/* Extended Lower Torso Skirt reaching +460px so it ALWAYS bleeds off bottom of 1080p frame */}
          <path
            d={`M -185 460 L -180 ${182 + shoulderLiftY} C -174 ${140 + shoulderLiftY}, -134 ${128 + shoulderLiftY}, -42 120 L 42 120 C 134 ${128 + shoulderLiftY}, 174 ${140 + shoulderLiftY}, 180 ${182 + shoulderLiftY} L 185 460 Z`}
            fill={`url(#${uid}_top)`}
            stroke={INK}
            strokeWidth={2.8}
            strokeLinejoin="round"
          />

          {topStyle === "uniform" && (
            <g>
              <path d={`M -126 ${146 + shoulderLiftY} L -66 ${130 + shoulderLiftY} L -62 ${143 + shoulderLiftY} L -122 ${159 + shoulderLiftY} Z`} fill="#414A3C" stroke={INK} strokeWidth={2} />
              <path d={`M 126 ${146 + shoulderLiftY} L 66 ${130 + shoulderLiftY} L 62 ${143 + shoulderLiftY} L 122 ${159 + shoulderLiftY} Z`} fill="#414A3C" stroke={INK} strokeWidth={2} />
              <line x1={0} y1={148} x2={0} y2={460} stroke={INK} strokeWidth={2} />
              <path d="M -42 118 L -54 148 L -6 156 L 0 132 Z" fill={topColor} stroke={INK} strokeWidth={2.2} />
              <path d="M 42 118 L 54 148 L 6 156 L 0 132 Z" fill={topColor} stroke={INK} strokeWidth={2.2} />
              <circle cx={0} cy={178} r={4.2} fill="#2A2E28" stroke={INK} strokeWidth={1.3} />
              <circle cx={0} cy={222} r={4.2} fill="#2A2E28" stroke={INK} strokeWidth={1.3} />
              <circle cx={0} cy={266} r={4.2} fill="#2A2E28" stroke={INK} strokeWidth={1.3} />
              {/* Chest pockets */}
              <rect x={-114} y={196} width={72} height={58} rx={4} fill="#445040" stroke={INK} strokeWidth={1.8} />
              <path d="M -114 210 L -78 222 L -42 210" fill="none" stroke={INK} strokeWidth={1.8} />
              <rect x={42} y={196} width={72} height={58} rx={4} fill="#445040" stroke={INK} strokeWidth={1.8} />
              <path d="M 42 210 L 78 222 L 114 210" fill="none" stroke={INK} strokeWidth={1.8} />
            </g>
          )}

          {topStyle === "jacket" && (
            <g>
              <path d="M -42 120 L 0 190 L 42 120 Z" fill="#7D8070" stroke={INK} strokeWidth={2.1} />
              <path d="M -48 116 L -68 160 L -12 172 L -36 120 Z" fill="#2A3442" stroke={INK} strokeWidth={2.3} />
              <path d="M 48 116 L 68 160 L 12 172 L 36 120 Z" fill="#2A3442" stroke={INK} strokeWidth={2.3} />
              <line x1={0} y1={190} x2={0} y2={460} stroke={INK} strokeWidth={2.3} />
              <path d="M -135 200 L -115 460 M 135 200 L 115 460" stroke={INK} strokeWidth={1.6} opacity={0.45} />
            </g>
          )}

          {/* Anatomical Neck + Chin Shadow */}
          <path d="M -25 70 L -29 128 Q 0 144 29 128 L 25 70 Z" fill={skinTone} stroke={INK} strokeWidth={2.3} />
          <path d="M -25 70 L 25 70 L 26 98 Q 0 112 -26 98 Z" fill="#2B1A14" opacity={0.28} />
          <path d="M -12 106 L -6 128 M 12 106 L 6 128" stroke={INK} strokeWidth={1.2} opacity={0.35} />
        </g>

        <g transform={`translate(0, ${torsoOffsetY * 0.65})`}>{renderHead()}</g>
      </g>
    );
  }

  // =========================================================================
  // FULL-BODY STANDING MODE — Articulated Legs + Articulated Waving/Swinging Arms
  // =========================================================================
  const bodyScale = ageStage === "child" ? 0.72 : ageStage === "weathered" ? 1.04 : 1.0;
  const leftArm = computeArmAngles("left", leftArmPose);
  const rightArm = computeArmAngles("right", rightArmPose);

  const renderArticulatedArm = (side: "left" | "right", angles: { upper: number; lower: number }) => {
    const sx = side === "left" ? -42 : 42;
    const armFill = topStyle === "striped_sweater" ? topColor : topColor;
    return (
      <g transform={`translate(${sx}, -214) rotate(${angles.upper})`}>
        {/* Upper Arm */}
        <rect x={-10} y={-6} width={20} height={58} rx={9} fill={armFill} stroke={INK} strokeWidth={2.3} />
        {/* Elbow Joint + Forearm + Hand */}
        <g transform={`translate(0, 48) rotate(${angles.lower})`}>
          <rect x={-9} y={-4} width={18} height={54} rx={8} fill={armFill} stroke={INK} strokeWidth={2.3} />
          {/* Hand */}
          <rect x={-8} y={44} width={16} height={16} rx={6} fill={skinTone} stroke={INK} strokeWidth={2.1} />
          <ellipse cx={side === "left" ? 7 : -7} cy={49} rx={4.5} ry={3.5} fill={skinTone} stroke={INK} strokeWidth={1.6} />
        </g>
      </g>
    );
  };

  return (
    <g transform={`translate(${currentX}, ${y}) scale(${scale * bodyScale})`}>
      {/* Ground Contact Shadow (stays planted on ground while character steps) */}
      <ellipse cx={0} cy={0} rx={54} ry={11} fill="#161412" opacity={0.28} />

      <g transform={`translate(0, ${walkBounceY}) rotate(${walkLeanDeg})`}>
        {/* Left Leg (pivoted at hip) */}
        <g transform={`translate(-17, -104) rotate(${leftLegRot})`}>
          <rect x={-15} y={0} width={30} height={96} rx={6} fill={pantsColor} stroke={INK} strokeWidth={2.3} />
          <ellipse cx={-2} cy={98} rx={17} ry={8} fill="#2A2624" stroke={INK} strokeWidth={2.2} />
        </g>

        {/* Right Leg (pivoted at hip) */}
        <g transform={`translate(17, -104) rotate(${rightLegRot})`}>
          <rect x={-15} y={0} width={30} height={96} rx={6} fill={pantsColor} stroke={INK} strokeWidth={2.3} />
          <ellipse cx={2} cy={98} rx={17} ry={8} fill="#2A2624" stroke={INK} strokeWidth={2.2} />
        </g>

        {/* Upper Body + Articulated Arms */}
        <g transform={`translate(0, ${torsoOffsetY})`}>
          {renderArticulatedArm("left", leftArm)}
          {renderArticulatedArm("right", rightArm)}

          <defs>
            <clipPath id={`${uid}_torsoClip`}>
              <path d="M -44 -104 L -44 -206 C -44 -228, -28 -238, -12 -240 L 12 -240 C 28 -238, 44 -228, 44 -206 L 44 -104 Z" />
            </clipPath>
          </defs>
          <path
            d="M -44 -104 L -44 -206 C -44 -228, -28 -238, -12 -240 L 12 -240 C 28 -238, 44 -228, 44 -206 L 44 -104 Z"
            fill={topColor}
            stroke={INK}
            strokeWidth={2.5}
            strokeLinejoin="round"
          />

          {topStyle === "striped_sweater" && (
            <g clipPath={`url(#${uid}_torsoClip)`}>
              {Array.from({ length: 10 }).map((_, idx) => (
                <rect key={idx} x={-52} y={-236 + idx * 14} width={104} height={6} fill={stripeColor} opacity={0.85} />
              ))}
            </g>
          )}

          {/* Soft Internal Shading */}
          <g clipPath={`url(#${uid}_torsoClip)`}>
            <rect x={12} y={-245} width={40} height={145} fill="#141210" opacity={0.14} />
          </g>

          {/* Collar + Neck */}
          <rect x={-11} y={-258} width={22} height={24} rx={5} fill={skinTone} stroke={INK} strokeWidth={2} />
          <path d="M -14 -242 Q 0 -232 14 -242" fill="none" stroke={INK} strokeWidth={2.2} />

          {/* Head */}
          <g transform="translate(0, -296) scale(0.56)">{renderHead()}</g>
        </g>
      </g>
    </g>
  );
};

/**
 * ANTI-CONVEYOR-BELT Edge-Anchored Reaching Arm
 * Owns its own slide-in spring animation so sleeve + gripping fist + held prop ALWAYS move as ONE unit!
 */
export const EdgeAnchoredReachingArm: React.FC<{
  side: "right" | "left";
  enterFrame: number;
  targetHandX: number;
  targetHandY: number;
  sleeveColor?: string;
  skinTone?: string;
  children?: React.ReactNode;
}> = ({
  side,
  enterFrame,
  targetHandX,
  targetHandY,
  sleeveColor = "#687255",
  skinTone = "#D8A684",
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (frame < enterFrame) return null;

  const slide = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 16, stiffness: 120, mass: 1.0 },
  });

  const startX = side === "right" ? 2150 : -230;
  const handX = interpolate(slide, [0, 1], [startX, targetHandX]);
  // Subtle natural breathing hold after arrival
  const holdBobY = Math.sin((frame - enterFrame) * 0.1) * 3.5;
  const handY = targetHandY + holdBobY;

  const sleeveX = side === "right" ? 16 : -2200;

  return (
    <g transform={`translate(${handX}, ${handY})`}>
      {/* Held prop renders INSIDE the animated hand group — impossible to detach! */}
      {children}

      {/* Off-screen extended sleeve */}
      <rect x={sleeveX} y={-31} width={2200} height={62} fill={sleeveColor} stroke={INK} strokeWidth={2.6} />
      {/* Cuff band */}
      <rect
        x={side === "right" ? 8 : -28}
        y={-33}
        width={22}
        height={66}
        rx={3}
        fill="#515942"
        stroke={INK}
        strokeWidth={2.4}
      />
      {/* Gripping Fist (drawn over prop shaft so fingers visibly wrap around it) */}
      <rect x={-26} y={-25} width={42} height={50} rx={15} fill={skinTone} stroke={INK} strokeWidth={2.4} />
      <ellipse cx={-6} cy={-27} rx={11} ry={9} fill={skinTone} stroke={INK} strokeWidth={2.2} />
      <line x1={-16} y1={-8} x2={0} y2={-8} stroke={INK} strokeWidth={1.7} strokeLinecap="round" />
      <line x1={-16} y1={4} x2={0} y2={4} stroke={INK} strokeWidth={1.7} strokeLinecap="round" />
      <line x1={-16} y1={16} x2={-2} y2={16} stroke={INK} strokeWidth={1.7} strokeLinecap="round" />
    </g>
  );
};
