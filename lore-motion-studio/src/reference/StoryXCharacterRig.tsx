import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";

export type ExpressionType =
  | "stern"
  | "angry"
  | "sad"
  | "smirk"
  | "calm_smile"
  | "shocked";

export interface StoryXCharacterProps {
  /** World X center coordinate (0..1920) */
  x: number;
  /** World Y anchor (chin/shoulders center for MCU, feet bottom for standing) */
  y: number;
  scale?: number;
  mode: "mcu" | "standing";
  ageStage?: "child" | "young_adult" | "weathered";
  expression: ExpressionType;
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
 * Story of X Front-Facing Anatomical Character Rig
 * - Sculpted elongated jaw + ears with inner creases
 * - Solid filled eyebrows (never thin 1px strokes) + optional scar notch
 * - Almond eyes with upper lash arc, iris, pupil, catchlight, under-eye crease & deterministic blink
 * - Sculpted nose bridge + nostrils (never a ^ caret)
 * - Verified mouth expression table (stern/angry NEVER smile)
 * - Soft internal shading gradients (ZERO detached floating neon halos)
 */
export const StoryXCharacterRig: React.FC<StoryXCharacterProps> = ({
  x,
  y,
  scale = 1,
  mode,
  ageStage = "young_adult",
  expression,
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

  // Deterministic idle breathing + natural 3-frame blink
  const breath = Math.sin((frame + blinkOffsetFrames) / (fps * 0.7));
  const torsoOffsetY = breath * (mode === "mcu" ? 2.4 : 1.4);
  const headTilt = Math.sin((frame + blinkOffsetFrames) / (fps * 1.3)) * 0.55;
  const blinkCycle = (frame + blinkOffsetFrames) % Math.round(fps * 3.5);
  const isBlinking = blinkCycle >= 0 && blinkCycle <= 3;

  const talkOpen = isTalking
    ? Math.max(0, Math.sin(frame * 0.85) * 0.5 + 0.5)
    : 0;

  const uid = `char_${Math.round(x)}_${Math.round(y)}_${blinkOffsetFrames}`;

  // Verified expression geometry (head local space centered around 0,0)
  const renderEyebrows = () => {
    let leftRot = 0;
    let rightRot = 0;
    let yShift = 0;
    if (expression === "stern") {
      leftRot = 7;
      rightRot = -7;
      yShift = 2;
    } else if (expression === "angry") {
      leftRot = 14;
      rightRot = -14;
      yShift = 4;
    } else if (expression === "sad") {
      leftRot = -10;
      rightRot = 10;
      yShift = -2;
    } else if (expression === "smirk") {
      leftRot = 4;
      rightRot = -9;
      yShift = 0;
    } else if (expression === "shocked") {
      leftRot = -5;
      rightRot = 5;
      yShift = -9;
    }

    return (
      <g transform={`translate(0, ${yShift})`}>
        {/* Left Eyebrow (solid filled shape) */}
        <g transform={`translate(-31, -24) rotate(${leftRot})`}>
          <path
            d="M -21 4 Q -8 -7 19 -1 Q 21 5 17 7 Q -4 3 -19 9 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={1.1}
          />
          {hasEyebrowScar && (
            <line
              x1={-5}
              y1={-5}
              x2={-3}
              y2={9}
              stroke={skinTone}
              strokeWidth={3.6}
            />
          )}
        </g>
        {/* Right Eyebrow (solid filled shape) */}
        <g transform={`translate(31, -24) rotate(${rightRot})`}>
          <path
            d="M -19 -1 Q 8 -7 21 4 L 19 9 Q 4 3 -17 7 Q -21 5 -19 -1 Z"
            fill={hairColor}
            stroke={INK}
            strokeWidth={1.1}
          />
        </g>
        {/* Subtle brow furrow ticks for stern/angry */}
        {(expression === "stern" || expression === "angry") && (
          <g stroke={INK} strokeWidth={1.1} opacity={0.45} strokeLinecap="round">
            <line x1={-5} y1={-25} x2={-4} y2={-17} />
            <line x1={5} y1={-25} x2={4} y2={-17} />
          </g>
        )}
      </g>
    );
  };

  const renderMouth = () => {
    if (talkOpen > 0.35) {
      const h = 4 + talkOpen * 8;
      return (
        <g transform="translate(0, 48)">
          <ellipse
            cx={0}
            cy={0}
            rx={15}
            ry={h}
            fill="#472322"
            stroke={INK}
            strokeWidth={1.8}
          />
          <path d="M -10 -2 Q 0 -4 10 -2" stroke="#E8E1D5" strokeWidth={2.5} strokeLinecap="round" />
        </g>
      );
    }

    switch (expression) {
      case "stern":
        return (
          <g transform="translate(0, 50)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -22 4 Q 0 -5 22 4" strokeWidth={2.1} />
            <path d="M -23 2 Q -25 6 -22 9" strokeWidth={1.2} opacity={0.55} />
            <path d="M 23 2 Q 25 6 22 9" strokeWidth={1.2} opacity={0.55} />
            <path d="M -9 10 Q 0 13 9 10" strokeWidth={1.2} opacity={0.35} />
          </g>
        );
      case "angry":
        return (
          <g transform="translate(0, 50)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -23 7 Q 0 -8 23 7" strokeWidth={2.3} />
            <path d="M -11 11 Q 0 14 11 11" strokeWidth={1.2} opacity={0.4} />
          </g>
        );
      case "sad":
        return (
          <g transform="translate(0, 51)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -18 5 Q 0 -4 18 5" strokeWidth={1.9} />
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
          <g transform="translate(0, 47)" stroke={INK} fill="none" strokeLinecap="round">
            <path d="M -19 -2 Q 0 10 19 -2" strokeWidth={2.1} />
          </g>
        );
      case "shocked":
        return (
          <ellipse
            cx={0}
            cy={50}
            rx={11}
            ry={14}
            fill="#472322"
            stroke={INK}
            strokeWidth={2}
          />
        );
    }
  };

  const renderHead = () => {
    const headScale = ageStage === "child" ? 0.92 : 1;
    return (
      <g transform={`rotate(${headTilt}) scale(${headScale})`}>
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

        {/* Left & Right Anatomical Ears */}
        <g>
          <path
            d="M -55 -20 C -71 -22, -72 18, -53 24 Z"
            fill="#C99473"
            stroke={INK}
            strokeWidth={2.2}
          />
          <path d="M -58 -10 C -65 -6, -65 10, -56 15" fill="none" stroke={INK} strokeWidth={1.3} opacity={0.65} />
          <path
            d="M 55 -20 C 71 -22, 72 18, 53 24 Z"
            fill="#BE8868"
            stroke={INK}
            strokeWidth={2.2}
          />
          <path d="M 58 -10 C 65 -6, 65 10, 56 15" fill="none" stroke={INK} strokeWidth={1.3} opacity={0.65} />
        </g>

        {/* Sculpted Elongated Head Shape */}
        <path
          d="M -56 -54 C -58 -108, 58 -108, 56 -54 C 57 4, 49 44, 34 66 C 18 88, -18 88, -34 66 C -49 44, -57 4, -56 -54 Z"
          fill={`url(#${uid}_skin)`}
          stroke={INK}
          strokeWidth={2.4}
          strokeLinejoin="round"
        />

        {/* Soft Internal Directional Shadow & Forehead Tone (Clipped inside Head) */}
        <g clipPath={`url(#${uid}_headClip)`}>
          <path
            d="M 18 -110 L 70 -110 L 70 95 L 22 95 C 36 45, 36 -25, 18 -110 Z"
            fill="#2B1A14"
            opacity={0.14}
          />
          {/* Optional Stubble / Beard Layer */}
          {hasStubble && (
            <g>
              <path
                d="M -58 14 C -42 36, -24 34, 0 34 C 24 34, 42 36, 58 14 L 58 95 L -58 95 Z"
                fill="#3E2A1E"
                opacity={0.28}
              />
              {/* Deterministic stipple ticks */}
              {Array.from({ length: 42 }).map((_, i) => {
                const px = ((i * 37) % 86) - 43;
                const py = 38 + ((i * 23) % 44);
                return (
                  <circle
                    key={i}
                    cx={px}
                    cy={py}
                    r={1.05}
                    fill="#2A1C15"
                    opacity={0.42}
                  />
                );
              })}
            </g>
          )}
        </g>

        {/* Forehead / Cheek Weathering Lines */}
        {ageStage === "weathered" && (
          <g stroke={INK} strokeWidth={1.1} opacity={0.32} fill="none" strokeLinecap="round">
            <path d="M -26 -44 Q 0 -47 26 -44" />
            <path d="M -20 -52 Q 0 -54 20 -52" />
            <path d="M -30 28 Q -34 40 -26 50" />
            <path d="M 30 28 Q 34 40 26 50" />
          </g>
        )}

        {/* Almond Eyes + Upper Lash Line + Under-Eye Crease */}
        {[-29, 29].map((ex, idx) => (
          <g key={idx} transform={`translate(${ex}, -7)`}>
            {isBlinking ? (
              <path d="M -16 1 Q 0 5 16 1" fill="none" stroke={INK} strokeWidth={2.4} strokeLinecap="round" />
            ) : (
              <>
                <path
                  d="M -16 1 Q 0 -9 16 1 Q 0 9 -16 1 Z"
                  fill="#F4F1EA"
                  stroke={INK}
                  strokeWidth={1.6}
                />
                <circle cx={0} cy={0.5} r={5.4} fill="#3E2B20" />
                <circle cx={0} cy={0.5} r={2.7} fill="#0E0D0C" />
                <circle cx={-2} cy={-1.5} r={1.3} fill="#FFFFFF" />
                {/* Thick upper eyelid lash curve */}
                <path d="M -17 1 Q 0 -10 17 1" fill="none" stroke={INK} strokeWidth={2.6} strokeLinecap="round" />
              </>
            )}
            {/* Subtle under-eye crease */}
            <path d="M -12 9 Q 0 13 12 9" fill="none" stroke={INK} strokeWidth={1.1} opacity={0.35} />
          </g>
        ))}

        {renderEyebrows()}

        {/* Sculpted Nose Bridge + Nostrils */}
        <g>
          <path
            d="M 1 -16 L 6 19 C 11 24, 11 31, 4 32 L -4 32 C -11 31, -11 24, -6 19"
            fill="#C79271"
            opacity={0.4}
          />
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

        {/* Hair or Military Helmet */}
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
            {/* Subtle hair peek under helmet */}
            <path d="M -54 -56 L -50 -42 M 54 -56 L 50 -42" stroke={hairColor} strokeWidth={3} />
            <defs>
              <linearGradient id={`${uid}_helm`} x1="0%" y1="0%" x2="100%" y2="0%">
                <stop offset="0%" stopColor={helmetColor} />
                <stop offset="35%" stopColor="#6B7562" />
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
            {/* Rim band line */}
            <path d="M -72 -53 Q 0 -46 72 -53" fill="none" stroke={INK} strokeWidth={1.6} opacity={0.7} />
          </g>
        )}
      </g>
    );
  };

  if (mode === "mcu") {
    return (
      <g transform={`translate(${x}, ${y}) scale(${scale})`}>
        {/* Shoulders & Torso */}
        <g transform={`translate(0, ${torsoOffsetY})`}>
          <defs>
            <linearGradient id={`${uid}_top`} x1="0%" y1="0%" x2="0%" y2="100%">
              <stop offset="0%" stopColor={topColor} />
              <stop offset="100%" stopColor="#262C29" />
            </linearGradient>
          </defs>

          {/* Rounded Broad Shoulders */}
          <path
            d="M -175 260 C -172 175, -135 138, -42 122 L 42 122 C 135 138, 172 175, 175 260 Z"
            fill={`url(#${uid}_top)`}
            stroke={INK}
            strokeWidth={2.8}
            strokeLinejoin="round"
          />

          {/* Uniform Details (Collar, Epaulettes, Center Placket) */}
          {topStyle === "uniform" && (
            <g>
              <path d="M -120 144 L -66 130 L -62 142 L -116 156 Z" fill="#414A3C" stroke={INK} strokeWidth={2} />
              <path d="M 120 144 L 66 130 L 62 142 L 116 156 Z" fill="#414A3C" stroke={INK} strokeWidth={2} />
              <line x1={0} y1={148} x2={0} y2={260} stroke={INK} strokeWidth={2} />
              <path d="M -42 118 L -52 146 L -6 154 L 0 132 Z" fill={topColor} stroke={INK} strokeWidth={2.2} />
              <path d="M 42 118 L 52 146 L 6 154 L 0 132 Z" fill={topColor} stroke={INK} strokeWidth={2.2} />
              <circle cx={0} cy={176} r={4} fill="#2A2E28" stroke={INK} strokeWidth={1.3} />
              <circle cx={0} cy={214} r={4} fill="#2A2E28" stroke={INK} strokeWidth={1.3} />
            </g>
          )}

          {/* Jacket Details (Layered Dark Collar + Inner Shirt) */}
          {topStyle === "jacket" && (
            <g>
              <path d="M -40 120 L 0 185 L 40 120 Z" fill="#7D8070" stroke={INK} strokeWidth={2.1} />
              <path d="M -46 116 L -64 156 L -12 166 L -34 120 Z" fill="#2A3442" stroke={INK} strokeWidth={2.3} />
              <path d="M 46 116 L 64 156 L 12 166 L 34 120 Z" fill="#2A3442" stroke={INK} strokeWidth={2.3} />
              <line x1={0} y1={185} x2={0} y2={260} stroke={INK} strokeWidth={2.2} />
            </g>
          )}

          {/* Anatomical Neck + Chin Cast Shadow */}
          <path
            d="M -25 70 L -29 128 Q 0 144 29 128 L 25 70 Z"
            fill={skinTone}
            stroke={INK}
            strokeWidth={2.3}
          />
          <path d="M -25 70 L 25 70 L 26 98 Q 0 112 -26 98 Z" fill="#2B1A14" opacity={0.28} />
          <path d="M -12 106 L -6 128 M 12 106 L 6 128" stroke={INK} strokeWidth={1.2} opacity={0.35} />
        </g>

        {/* Head Layer */}
        <g transform={`translate(0, ${torsoOffsetY * 0.65})`}>{renderHead()}</g>
      </g>
    );
  }

  // FULL-BODY STANDING RIG (y = ground plane under shoes)
  const bodyHeightScale = ageStage === "child" ? 0.78 : 1;
  return (
    <g transform={`translate(${x}, ${y}) scale(${scale * bodyHeightScale})`}>
      {/* Soft Ground Contact Shadow */}
      <ellipse cx={0} cy={0} rx={52} ry={11} fill="#161412" opacity={0.26} />

      {/* Shoes */}
      <ellipse cx={-20} cy={-5} rx={17} ry={8} fill="#2A2624" stroke={INK} strokeWidth={2.2} />
      <ellipse cx={20} cy={-5} rx={17} ry={8} fill="#2A2624" stroke={INK} strokeWidth={2.2} />

      {/* Straight Front-Facing Pants Legs */}
      <rect x={-34} y={-104} width={68} height={98} rx={4} fill={pantsColor} stroke={INK} strokeWidth={2.3} />
      <line x1={0} y1={-96} x2={0} y2={-6} stroke={INK} strokeWidth={2.1} />

      {/* Torso + Rounded Shoulders + Sleeves + Small Hands */}
      <g transform={`translate(0, ${torsoOffsetY})`}>
        {/* Hands peeking beneath cuffs */}
        <rect x={-52} y={-114} width={14} height={15} rx={5} fill={skinTone} stroke={INK} strokeWidth={2} />
        <rect x={38} y={-114} width={14} height={15} rx={5} fill={skinTone} stroke={INK} strokeWidth={2} />

        {/* Rounded-Shoulder Sweater/Jacket Silhouette */}
        <defs>
          <clipPath id={`${uid}_torsoClip`}>
            <path d="M -54 -110 L -54 -202 C -54 -226, -34 -238, -14 -240 L 14 -240 C 34 -238, 54 -226, 54 -202 L 54 -110 Z" />
          </clipPath>
        </defs>
        <path
          d="M -54 -110 L -54 -202 C -54 -226, -34 -238, -14 -240 L 14 -240 C 34 -238, 54 -226, 54 -202 L 54 -110 Z"
          fill={topColor}
          stroke={INK}
          strokeWidth={2.5}
          strokeLinejoin="round"
        />

        {/* Optional Horizontal Stripes (e.g., Striped Sweater) */}
        {topStyle === "striped_sweater" && (
          <g clipPath={`url(#${uid}_torsoClip)`}>
            {Array.from({ length: 10 }).map((_, idx) => (
              <rect
                key={idx}
                x={-60}
                y={-236 + idx * 14}
                width={120}
                height={6}
                fill={stripeColor}
                opacity={0.85}
              />
            ))}
          </g>
        )}

        {/* Soft Internal Torso Shading + Inner Arm Seam Lines */}
        <g clipPath={`url(#${uid}_torsoClip)`}>
          <rect x={16} y={-245} width={45} height={140} fill="#141210" opacity={0.14} />
        </g>
        <line x1={-36} y1={-196} x2={-36} y2={-110} stroke={INK} strokeWidth={2} />
        <line x1={36} y1={-196} x2={36} y2={-110} stroke={INK} strokeWidth={2} />

        {/* Collar + Neck */}
        <rect x={-11} y={-258} width={22} height={24} rx={5} fill={skinTone} stroke={INK} strokeWidth={2} />
        <path d="M -14 -242 Q 0 -232 14 -242" fill="none" stroke={INK} strokeWidth={2.2} />

        {/* Scaled Head on Top */}
        <g transform="translate(0, -296) scale(0.56)">{renderHead()}</g>
      </g>
    </g>
  );
};

/**
 * Edge-Anchored Horizontal Reaching Arm (ZERO floating sticks!)
 * Sleeve always extends past the 1920px frame edge; held prop renders inside the same <g>.
 */
export const EdgeAnchoredReachingArm: React.FC<{
  side: "right" | "left";
  handX: number;
  handY: number;
  sleeveColor?: string;
  skinTone?: string;
  children?: React.ReactNode;
}> = ({
  side,
  handX,
  handY,
  sleeveColor = "#687255",
  skinTone = "#D8A684",
  children,
}) => {
  const sleeveStartX = side === "right" ? handX + 18 : -120;
  const sleeveWidth = side === "right" ? 2100 - handX : handX - 18 + 120;

  return (
    <g>
      {/* Prop sits directly in the hand's coordinate space */}
      {children && <g transform={`translate(${handX}, ${handY})`}>{children}</g>}

      {/* Full Edge-Anchored Sleeve */}
      <rect
        x={sleeveStartX}
        y={handY - 30}
        width={Math.max(40, sleeveWidth)}
        height={60}
        fill={sleeveColor}
        stroke={INK}
        strokeWidth={2.6}
      />
      {/* Cuff Band */}
      <rect
        x={side === "right" ? handX + 8 : handX - 28}
        y={handY - 32}
        width={20}
        height={64}
        rx={3}
        fill="#535B44"
        stroke={INK}
        strokeWidth={2.4}
      />
      {/* Gripping Fist with Thumb & Finger Lines */}
      <g transform={`translate(${handX}, ${handY})`}>
        <rect
          x={-26}
          y={-24}
          width={40}
          height={48}
          rx={14}
          fill={skinTone}
          stroke={INK}
          strokeWidth={2.4}
        />
        {/* Top Thumb */}
        <ellipse cx={-6} cy={-26} rx={11} ry={9} fill={skinTone} stroke={INK} strokeWidth={2.2} />
        {/* Finger Fold Lines */}
        <line x1={-16} y1={-8} x2={-2} y2={-8} stroke={INK} strokeWidth={1.6} strokeLinecap="round" />
        <line x1={-16} y1={4} x2={-2} y2={4} stroke={INK} strokeWidth={1.6} strokeLinecap="round" />
        <line x1={-16} y1={15} x2={-4} y2={15} stroke={INK} strokeWidth={1.6} strokeLinecap="round" />
      </g>
    </g>
  );
};
