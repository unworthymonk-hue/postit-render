import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { stroke } from "../../theme/tokens";

const SKIN = "#E8B48A";
const SHADOW = "rgba(18, 12, 24, 0.28)";
const RIM_FILTER = "url(#rimGlow)";

export type Expression = "neutral" | "stern" | "angry" | "sad" | "shocked" | "smirk" | "talking";
export type RigVariant = "child" | "adult" | "silhouette";

export interface CharacterRigProps {
  variant: RigVariant;
  expression?: Expression;
  outfit?: "casual" | "tactical" | "suit" | "injured";
  skin?: string;
  hair?: string;
  coat?: string;
  rimLightColor?: string;
  rimLightSide?: "left" | "right";
  blinkOffsetFrames?: number;
  mouthOpen?: number;      // 0..1
  x?: number;
  y?: number;
  scale?: number;
  flipX?: boolean;
  holdCigar?: boolean;
}

// Eyebrow and mouth geometry per expression (viewBox 200x300, head centred at x=100).
const brow = (e: Expression) => {
  switch (e) {
    case "angry":
    case "stern": return { l: "M62 92 L92 100", r: "M138 92 L108 100" };
    case "sad": return { l: "M62 98 L90 92", r: "M138 98 L110 92" };
    case "shocked": return { l: "M62 84 Q76 76 92 86", r: "M138 84 Q124 76 108 86" };
    case "smirk": return { l: "M62 94 Q76 90 92 96", r: "M138 88 Q124 84 108 92" };
    default: return { l: "M64 92 Q76 88 92 92", r: "M136 92 Q124 88 108 92" };
  }
};
const mouthPath = (e: Expression) => {
  switch (e) {
    case "angry": return "M84 170 Q100 160 116 170";
    case "stern": return "M84 168 L116 168";
    case "sad": return "M84 174 Q100 164 116 174";
    case "shocked": return "M92 166 Q100 178 108 166";
    case "smirk": return "M84 170 Q104 178 118 164";
    default: return "M86 170 Q100 178 114 170";
  }
};

export const CharacterRig: React.FC<CharacterRigProps> = ({
  variant,
  expression = "neutral",
  outfit = "casual",
  skin = SKIN,
  hair = "#1B1410",
  coat = "#2A3442",
  rimLightColor = "#FF8A2B",
  rimLightSide = "left",
  blinkOffsetFrames = 0,
  mouthOpen = 0,
  x = 0,
  y = 0,
  scale = 1,
  flipX = false,
  holdCigar = false,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f = frame + blinkOffsetFrames;

  // Deterministic idle life: breathing, head sway, periodic blink.
  const breath = Math.sin(f / (fps * 0.65)) * 2.2;
  const sway = Math.sin(f / (fps * 1.1)) * 0.7;
  const blinking = f % Math.round(fps * 3.6) <= 3;

  const isChild = variant === "child";
  const isSil = variant === "silhouette";
  const headR = isChild ? 52 : 40;
  const fill = isSil ? "#0B0B0F" : skin;
  const line = isSil ? "#000" : "#12100E";
  const sw = isChild ? 3 : stroke.silhouette;
  const b = brow(expression);
  const rimX = rimLightSide === "left" ? -3 : 3;

  return (
    <g transform={`translate(${x} ${y}) scale(${flipX ? -scale : scale}, ${scale})`}>
      <defs>
        <filter id="rimGlow" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="2.2" result="b" />
          <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
      </defs>
      <g transform={`translate(0 ${breath * 0.3})`}>
        {/* Rim light: offset duplicate silhouette, blurred glow */}
        <g opacity={isSil ? 1 : 0.9} style={{ filter: RIM_FILTER }}>
          <ellipse cx={100 + rimX} cy={isChild ? 120 : 112} rx={headR + 2} ry={headR + 6} fill="none" stroke={rimLightColor} strokeWidth={stroke.rim} />
        </g>

        {/* Body */}
        {isChild ? (
          <>
            <rect x="72" y="170" width="56" height="72" rx="22" fill={coat} stroke={line} strokeWidth={sw} />
            <rect x="56" y="186" width="18" height="46" rx="9" fill={fill} stroke={line} strokeWidth={sw} />
            <rect x="126" y="186" width="18" height="46" rx="9" fill={fill} stroke={line} strokeWidth={sw} />
          </>
        ) : (
          <>
            <path d="M48 300 L58 186 Q100 164 142 186 L152 300 Z" fill={coat} stroke={line} strokeWidth={sw} strokeLinejoin="round" />
            <path d="M82 178 L100 210 L118 178" fill="none" stroke={line} strokeWidth={stroke.interior} />
            {outfit === "tactical" && <rect x="66" y="222" width="68" height="18" fill="#1A1F26" stroke={line} strokeWidth={stroke.interior} />}
            {outfit === "suit" && <path d="M96 190 L100 240 L104 190 Z" fill="#E6E6E6" stroke={line} strokeWidth={stroke.interior} />}
            {/* Arms (segmented pivot at shoulder) */}
            <path d="M58 194 Q44 230 52 262" fill="none" stroke={line} strokeWidth={sw + 9} strokeLinecap="round" />
            <path d="M58 194 Q44 230 52 262" fill="none" stroke={coat} strokeWidth={sw + 4} strokeLinecap="round" />
            <path d="M142 194 Q156 230 148 262" fill="none" stroke={line} strokeWidth={sw + 9} strokeLinecap="round" />
            <path d="M142 194 Q156 230 148 262" fill="none" stroke={coat} strokeWidth={sw + 4} strokeLinecap="round" />
          </>
        )}

        {/* Neck + shadow under chin */}
        {!isChild && <rect x="90" y="140" width="20" height="30" fill={fill} stroke={line} strokeWidth={stroke.interior} />}

        {/* Head base */}
        <g transform={`rotate(${sway} 100 ${isChild ? 120 : 112})`}>
          {isChild ? (
            <circle cx="100" cy="120" r={headR} fill={fill} stroke={line} strokeWidth={sw} />
          ) : (
            <path
              d="M60 96 Q60 62 100 58 Q140 62 140 96 L138 124 Q132 152 100 156 Q68 152 62 124 Z"
              fill={fill}
              stroke={line}
              strokeWidth={sw}
              strokeLinejoin="round"
            />
          )}

          {/* Hair */}
          {!isSil && !isChild && (
            <path d="M58 98 Q56 56 100 50 Q146 56 142 98 Q132 72 100 70 Q72 72 58 98 Z" fill={hair} stroke={line} strokeWidth={stroke.interior} />
          )}
          {isChild && <path d="M50 110 Q52 66 100 66 Q148 66 150 110 Q140 84 100 84 Q60 84 50 110 Z" fill={hair} stroke={line} strokeWidth={stroke.interior} />}

          {/* Cel shadow on shaded side (clipped to head region visually) */}
          {!isSil && !isChild && (
            <path d="M124 80 Q146 100 136 140 Q130 156 110 156 Q140 130 124 80 Z" fill={SHADOW} />
          )}

          {/* Facial contours (adult only) */}
          {!isSil && !isChild && (
            <g fill="none" stroke={line} strokeWidth={stroke.facial} strokeLinecap="round">
              <path d="M100 110 Q96 124 102 130" />
              <path d="M76 132 Q84 140 92 138" opacity={0.6} />
              <path d="M124 132 Q116 140 108 138" opacity={0.6} />
            </g>
          )}

          {/* Eyes */}
          {!isSil && (
            <g>
              {[78, 122].map((cx, i) => (
                <g key={i}>
                  {isChild ? (
                    <>
                      <ellipse cx={cx} cy={118} rx={9} ry={blinking ? 1 : 11} fill="#141218" />
                      {!blinking && <>
                        <circle cx={cx + 3} cy={112} r={3.2} fill="#FFF" />
                        <circle cx={cx - 3} cy={123} r={1.4} fill="#FFF" />
                      </>}
                    </>
                  ) : (
                    <>
                      <path d={`M${cx - 11} 110 Q${cx} 102 ${cx + 11} 110 Q${cx} 116 ${cx - 11} 110 Z`} fill="#FFF" stroke={line} strokeWidth={stroke.facial} />
                      {!blinking && <circle cx={cx} cy={110} r={4.2} fill="#2B1C12" />}
                      {blinking && <rect x={cx - 11} y={106} width={22} height={8} fill={fill} />}
                      {!blinking && <circle cx={cx + 1.5} cy={108.5} r={1.4} fill="#FFF" />}
                    </>
                  )}
                </g>
              ))}
              {!blinking && !isChild && (
                <>
                  <path d={b.l} fill="none" stroke={line} strokeWidth={stroke.interior + 0.6} strokeLinecap="round" />
                  <path d={b.r} fill="none" stroke={line} strokeWidth={stroke.interior + 0.6} strokeLinecap="round" />
                </>
              )}
              {isChild && <>
                <path d="M68 96 Q78 90 88 96" fill="none" stroke={line} strokeWidth={2} strokeLinecap="round" />
                <path d="M112 96 Q122 90 132 96" fill="none" stroke={line} strokeWidth={2} strokeLinecap="round" />
              </>}
            </g>
          )}

          {/* Mouth */}
          {!isSil && (
            mouthOpen > 0.15 ? (
              <ellipse cx="100" cy={170} rx={10} ry={3 + mouthOpen * 7} fill="#3A0F12" stroke={line} strokeWidth={stroke.facial} />
            ) : (
              <path d={isChild ? "M90 168 Q100 176 110 168" : mouthPath(expression)} fill="none" stroke={line} strokeWidth={stroke.facial + 0.4} strokeLinecap="round" />
            )
          )}

          {/* Silhouette eyes ignite */}
          {isSil && (
            <g>
              <circle cx="88" cy="108" r="2.6" fill="#FFD9A0" />
              <circle cx="112" cy="108" r="2.6" fill="#FFD9A0" />
            </g>
          )}
        </g>

        {holdCigar && !isChild && (
          <g>
            <rect x="140" y="206" width="30" height="5" rx="2" fill="#8B5A2B" stroke={line} strokeWidth={1} transform="rotate(-18 140 208)" />
            <circle cx="170" cy="196" r="3" fill="#FF7A1A" />
          </g>
        )}
      </g>

      {/* Front rim light edge */}
      {!isChild && (
        <path
          d="M60 96 Q60 62 100 58 Q140 62 140 96 L138 124 Q132 152 100 156 Q68 152 62 124 Z"
          fill="none"
          stroke={rimLightColor}
          strokeWidth={1.6}
          opacity={0.7}
          transform={`translate(${rimX * 0.6} 0)`}
          style={{ filter: RIM_FILTER }}
        />
      )}
    </g>
  );
};

