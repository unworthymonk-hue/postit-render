import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const INK = "#161412";
const GOLD = "#D4A843";

/**
 * Persistent Top-Left Documentary Location Tag (Gold Bar + Dark Charcoal Plate)
 */
export const LocationBadge: React.FC<{ text: string; enterFrame?: number }> = ({
  text,
  enterFrame = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const progress = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 18, stiffness: 180 },
  });

  return (
    <div
      style={{
        position: "absolute",
        top: 42,
        left: 52,
        display: "flex",
        alignItems: "center",
        backgroundColor: "rgba(15, 17, 21, 0.86)",
        padding: "8px 18px 8px 12px",
        borderRadius: 3,
        boxShadow: "0 6px 18px rgba(0,0,0,0.35)",
        opacity: interpolate(progress, [0, 1], [0, 1]),
        transform: `translateX(${interpolate(progress, [0, 1], [-18, 0])}px)`,
      }}
    >
      <div
        style={{
          width: 4,
          height: 22,
          backgroundColor: GOLD,
          marginRight: 12,
          borderRadius: 1,
        }}
      />
      <span
        style={{
          color: "#EAE4D7",
          fontFamily: "Inter, Montserrat, system-ui, sans-serif",
          fontSize: 18,
          fontWeight: 600,
          letterSpacing: "0.14em",
          textTransform: "uppercase",
        }}
      >
        {text}
      </span>
    </div>
  );
};

/**
 * Persistent Bottom-Left Series Watermark (Gold Bar + Muted Cream Label)
 */
export const SeriesWatermark: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      bottom: 36,
      left: 52,
      display: "flex",
      alignItems: "center",
      opacity: 0.72,
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        width: 3.5,
        height: 18,
        backgroundColor: GOLD,
        marginRight: 10,
      }}
    />
    <span
      style={{
        color: "#E4DEC9",
        fontFamily: "Inter, Montserrat, system-ui, sans-serif",
        fontSize: 15,
        fontWeight: 600,
        letterSpacing: "0.16em",
        textTransform: "uppercase",
      }}
    >
      {text}
    </span>
  </div>
);

/**
 * Grounded White Pill Name Tag (always anchored directly above target character's head)
 */
export const NamePill: React.FC<{
  text: string;
  targetHeadX: number;
  targetHeadY: number;
  enterFrame?: number;
}> = ({ text, targetHeadX, targetHeadY, enterFrame = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: frame - enterFrame,
    fps,
    config: { damping: 14, stiffness: 220 },
  });
  if (frame < enterFrame) return null;

  const pillWidth = Math.max(120, text.length * 16 + 40);
  return (
    <g
      transform={`translate(${targetHeadX}, ${targetHeadY - 70}) scale(${pop})`}
    >
      <line x1={0} y1={18} x2={0} y2={42} stroke={INK} strokeWidth={2.5} />
      <rect
        x={-pillWidth / 2}
        y={-22}
        width={pillWidth}
        height={40}
        rx={20}
        fill="#F6F4EE"
        stroke={INK}
        strokeWidth={2.6}
      />
      <text
        x={0}
        y={5}
        textAnchor="middle"
        fill={INK}
        fontFamily="Inter, Montserrat, system-ui, sans-serif"
        fontSize={19}
        fontWeight={800}
        letterSpacing="0.1em"
      >
        {text}
      </text>
    </g>
  );
};

/**
 * Rotating Muted Slate-Blue Sunburst Portrait Backdrop
 */
export const SunburstBackdrop: React.FC<{
  centerX?: number;
  centerY?: number;
  rays?: number;
}> = ({ centerX = 960, centerY = 540, rays = 20 }) => {
  const frame = useCurrentFrame();
  const angle = frame * 0.22;
  const radius = 1600;

  return (
    <g>
      <rect x={0} y={0} width={1920} height={1080} fill="#243244" />
      <g transform={`translate(${centerX}, ${centerY}) rotate(${angle})`}>
        {Array.from({ length: rays }).map((_, i) => {
          const a0 = (i * 2 * Math.PI) / rays;
          const a1 = ((i + 0.5) * 2 * Math.PI) / rays;
          const x0 = Math.cos(a0) * radius;
          const y0 = Math.sin(a0) * radius;
          const x1 = Math.cos(a1) * radius;
          const y1 = Math.sin(a1) * radius;
          return (
            <polygon
              key={i}
              points={`0,0 ${x0},${y0} ${x1},${y1}`}
              fill="#2F4056"
              opacity={0.7}
            />
          );
        })}
      </g>
    </g>
  );
};

/**
 * Multi-Layer Jagged Stormy Ocean Waves (Story of Niko Bellic Adriatic Style)
 */
export const JaggedOceanWaves: React.FC<{ baseY?: number }> = ({
  baseY = 670,
}) => {
  const frame = useCurrentFrame();
  const bands = [
    { y: baseY, fill: "#131D2A", speed: 0.7, amp: 24 },
    { y: baseY + 70, fill: "#172434", speed: 1.15, amp: 28 },
    { y: baseY + 145, fill: "#1C2C3F", speed: 1.65, amp: 32 },
    { y: baseY + 230, fill: "#14202E", speed: 2.1, amp: 36 },
  ];

  return (
    <g>
      {bands.map((b, idx) => {
        const shift = (frame * b.speed) % 240;
        const pts: string[] = [];
        for (let px = -300; px <= 2220; px += 60) {
          const crest =
            Math.sin((px + idx * 95) * 0.022) * b.amp +
            ((px / 60) % 2 === 0 ? -12 : 10);
          pts.push(`${px - shift},${b.y + crest}`);
        }
        const poly = `${pts.join(" ")} 2300,1150 -300,1150`;
        return (
          <g key={idx}>
            <polygon points={poly} fill={b.fill} />
            <polyline
              points={pts.join(" ")}
              fill="none"
              stroke="#647B94"
              strokeWidth={1.6}
              opacity={0.55}
            />
          </g>
        );
      })}
    </g>
  );
};

/**
 * Target-Locked Hand-Drawn Red Marker Circle (NEVER floats over empty space)
 */
export const AnchoredRedCircle: React.FC<{
  targetX: number;
  targetY: number;
  radius?: number;
  startFrame: number;
  durationFrames?: number;
}> = ({ targetX, targetY, radius = 92, startFrame, durationFrames = 14 }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;
  const p = interpolate(
    frame,
    [startFrame, startFrame + durationFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const circumference = 2 * Math.PI * radius;

  return (
    <circle
      cx={targetX}
      cy={targetY}
      r={radius}
      fill="none"
      stroke="#C81E1E"
      strokeWidth={6}
      strokeLinecap="round"
      strokeDasharray={circumference}
      strokeDashoffset={circumference * (1 - p)}
      transform={`rotate(-18 ${targetX} ${targetY})`}
    />
  );
};

/**
 * Distressed Rubber Stamp Slam (Pair with CameraRig impactFrame)
 */
export const RubberStamp: React.FC<{
  text: string;
  x: number;
  y: number;
  startFrame: number;
  rotation?: number;
  color?: string;
}> = ({ text, x, y, startFrame, rotation = -11, color = "#B91C1C" }) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;
  const scale = interpolate(frame, [startFrame, startFrame + 5], [2.4, 1.0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = interpolate(frame, [startFrame, startFrame + 3], [0, 0.92], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <g
      transform={`translate(${x}, ${y}) rotate(${rotation}) scale(${scale})`}
      opacity={opacity}
    >
      <rect
        x={-175}
        y={-48}
        width={350}
        height={96}
        rx={8}
        fill="none"
        stroke={color}
        strokeWidth={7}
      />
      <rect
        x={-164}
        y={-38}
        width={328}
        height={76}
        rx={4}
        fill="none"
        stroke={color}
        strokeWidth={2.5}
      />
      <text
        x={0}
        y={16}
        textAnchor="middle"
        fill={color}
        fontFamily="Impact, Inter, system-ui, sans-serif"
        fontSize={48}
        fontWeight={900}
        letterSpacing="0.14em"
      >
        {text}
      </text>
    </g>
  );
};

/**
 * 100% Opaque Chapter Title Card (Guaranteed Zero Background Bleed-Through)
 */
export const OpaqueChapterCard: React.FC<{
  chapterLabel: string;
  title: string;
}> = ({ chapterLabel, title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const textIn = spring({ frame, fps, config: { damping: 20, stiffness: 120 } });
  const ruleWidth = interpolate(frame, [6, 26], [0, 260], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0B0B0D",
        backgroundImage:
          "radial-gradient(circle at 50% 50%, #191B22 0%, #0B0B0D 72%)",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 999,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          opacity: textIn,
          transform: `translateY(${interpolate(textIn, [0, 1], [16, 0])}px)`,
        }}
      >
        {/* Minimalist Gold Diamond Emblem */}
        <div
          style={{
            width: 12,
            height: 12,
            backgroundColor: GOLD,
            transform: "rotate(45deg)",
            marginBottom: 22,
          }}
        />
        <div
          style={{
            color: GOLD,
            fontFamily: "Inter, Montserrat, system-ui, sans-serif",
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: "0.32em",
            textTransform: "uppercase",
            marginBottom: 16,
          }}
        >
          {chapterLabel}
        </div>
        <div
          style={{
            color: "#F3EFE6",
            fontFamily: "Georgia, Cinzel, serif",
            fontSize: 82,
            fontWeight: 700,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            marginBottom: 26,
          }}
        >
          {title}
        </div>
        <div
          style={{
            width: ruleWidth,
            height: 2.5,
            backgroundColor: GOLD,
            opacity: 0.85,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
