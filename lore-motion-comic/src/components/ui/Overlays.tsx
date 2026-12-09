import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { fonts, palette, springPreset, stroke } from "../../theme/tokens";

// Chapter card: 2.0–2.4s dark slate with gold accents.
export const ChapterCard: React.FC<{ label: string; title: string; durationInFrames: number }> = ({ label, title, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rule = interpolate(frame, [12, 40], [0, 520], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const fadeOut = interpolate(frame, [durationInFrames - 10, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const titleIn = spring({ frame: frame - 14, fps, config: springPreset });
  return (
    <AbsoluteFill style={{ background: "#0B0B0D", opacity: fadeOut, alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 50% 50%, rgba(212,168,83,0.12), transparent 55%)" }} />
      <div style={{ fontFamily: fonts.label, color: palette.gold, letterSpacing: "0.3em", fontSize: 28, textTransform: "uppercase" }}>{label}</div>
      <div style={{ fontFamily: fonts.display, color: "#F5EBD6", fontSize: 150, fontWeight: 700, marginTop: 14, transform: `scale(${0.9 + titleIn * 0.1})`, opacity: titleIn }}>{title}</div>
      <div style={{ width: rule, height: 3, background: palette.gold, marginTop: 26 }} />
    </AbsoluteFill>
  );
};

// Tilted cream callout with a curved, stroke-dashoffset pointer arrow.
export const CalloutTag: React.FC<{ text: string; sub?: string; x: number; y: number; tilt?: number; startFrame: number }> = ({ text, sub, x, y, tilt = -2, startFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: frame - startFrame, fps, config: springPreset });
  const draw = interpolate(frame, [startFrame + 6, startFrame + 22], [120, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `rotate(${tilt}deg) scale(${pop})`, opacity: pop, transformOrigin: "left center" }}>
      <div style={{ background: palette.cream, border: `2px solid #12100E`, borderRadius: 14, padding: "10px 18px", boxShadow: "4px 6px 0 rgba(0,0,0,0.45)", fontFamily: fonts.label, fontWeight: 800, color: "#12100E", textTransform: "uppercase", letterSpacing: "0.08em", fontSize: 30 }}>
        {text}
        {sub && <div style={{ fontWeight: 500, fontStyle: "italic", textTransform: "none", fontSize: 20, marginTop: 2 }}>{sub}</div>}
      </div>
      <svg width="160" height="90" style={{ position: "absolute", left: -120, top: 18, overflow: "visible" }}>
        <path d="M150 10 Q60 0 20 70" fill="none" stroke="#FFF8E7" strokeWidth={stroke.rim} strokeLinecap="round" strokeDasharray="120" strokeDashoffset={draw} />
      </svg>
    </div>
  );
};

// Distressed rubber stamp: slams from scale 2.4 to 1.0 in 5 frames.
export const RubberStamp: React.FC<{ text: string; color?: string; rotate?: number; x: number; y: number; impactFrame: number }> = ({ text, color = palette.stampRed, rotate = -11, x, y, impactFrame }) => {
  const frame = useCurrentFrame();
  const t = frame - impactFrame;
  const scale = t < 0 ? 2.4 : interpolate(t, [0, 5], [2.4, 1.0], { extrapolateRight: "clamp" });
  const opacity = t < 0 ? 0 : interpolate(t, [0, 2], [0, 0.92], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `rotate(${rotate}deg) scale(${scale})`, opacity, mixBlendMode: "multiply" }}>
      <div style={{ border: `5px double ${color}`, borderRadius: 6, padding: "8px 26px", color, fontFamily: fonts.label, fontWeight: 900, fontSize: 84, letterSpacing: "0.12em", textShadow: "0 0 1px rgba(0,0,0,0.3)" }}>
        {text}
      </div>
    </div>
  );
};

// Hand-drawn red circle that draws progressively around a target.
export const RedMarkerAnnotation: React.FC<{ cx: number; cy: number; rx: number; ry: number; startFrame: number; durationFrames?: number }> = ({ cx, cy, rx, ry, startFrame, durationFrames = 12 }) => {
  const frame = useCurrentFrame();
  const circumference = 2 * Math.PI * Math.sqrt((rx * rx + ry * ry) / 2);
  const draw = interpolate(frame, [startFrame, startFrame + durationFrames], [circumference, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke="#D92626" strokeWidth={6} strokeLinecap="round" strokeDasharray={circumference} strokeDashoffset={draw} transform={`rotate(-6 ${cx} ${cy})`} />
    </svg>
  );
};

// Red yarn connector between two points, drawn with stroke-dashoffset.
export const RedString: React.FC<{ x1: number; y1: number; x2: number; y2: number; startFrame: number; durationFrames?: number }> = ({ x1, y1, x2, y2, startFrame, durationFrames = 20 }) => {
  const frame = useCurrentFrame();
  const len = Math.hypot(x2 - x1, y2 - y1);
  const draw = interpolate(frame, [startFrame, startFrame + durationFrames], [len, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
      <line x1={x1} y1={y1} x2={x2} y2={y2} stroke="#D92626" strokeWidth={3.5} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={draw} />
    </svg>
  );
};

// Polaroid with spring drop and optional red pushpin.
export const PolaroidCard: React.FC<{ x: number; y: number; rotate?: number; caption: string; startFrame: number; children?: React.ReactNode; width?: number }> = ({ x, y, rotate = -4, caption, startFrame, children, width = 320 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const drop = spring({ frame: frame - startFrame, fps, config: springPreset });
  return (
    <div style={{ position: "absolute", left: x, top: y - (1 - drop) * 140, width, background: palette.paper, padding: "16px 16px 54px", transform: `rotate(${rotate}deg)`, opacity: drop, boxShadow: "6px 10px 18px rgba(0,0,0,0.5)" }}>
      <div style={{ position: "absolute", top: -10, left: width / 2 - 9, width: 18, height: 18, borderRadius: 9, background: "#D92626", boxShadow: "0 2px 3px rgba(0,0,0,0.5)" }} />
      <div style={{ width: "100%", height: width - 40, background: "#2A1A14", overflow: "hidden", position: "relative" }}>{children}</div>
      <div style={{ fontFamily: fonts.handwritten, color: "#2B2B2B", fontSize: 30, textAlign: "center", marginTop: 8 }}>{caption}</div>
    </div>
  );
};

// Animated reaching vector arm sliding from a frame edge.
export const ReachingArm: React.FC<{ from: "left" | "right" | "bottom"; startFrame: number; endX: number; endY: number }> = ({ from, startFrame, endX, endY }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - startFrame, fps, config: { damping: 18, stiffness: 120, mass: 1 } });
  const startX = from === "left" ? -400 : from === "right" ? 2320 : endX;
  const startY = from === "bottom" ? 1300 : endY;
  const x = startX + (endX - startX) * p;
  const y = startY + (endY - startY) * p;
  return (
    <svg width="1920" height="1080" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <g transform={`translate(${x} ${y})`}>
        <path d="M0 0 L-260 150" stroke="#12100E" strokeWidth={34} strokeLinecap="round" />
        <path d="M0 0 L-260 150" stroke="#2A3442" strokeWidth={26} strokeLinecap="round" />
        <path d="M-236 130 Q-250 150 -262 160" stroke="#12100E" strokeWidth={28} strokeLinecap="round" />
        <path d="M-236 130 Q-250 150 -262 160" stroke="#E8B48A" strokeWidth={20} strokeLinecap="round" />
      </g>
    </svg>
  );
};
