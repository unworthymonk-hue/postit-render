import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";

export const Caption: React.FC<{ speaker?: string; text: string }> = ({ speaker, text }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 64, opacity: o }}>
      <div
        style={{
          maxWidth: 1500,
          background: "rgba(11,11,13,0.62)",
          padding: "16px 30px",
          borderRadius: 14,
          color: "#F4F1EA",
          fontFamily: "Georgia, 'Times New Roman', serif",
          fontSize: 38,
          lineHeight: 1.3,
          textAlign: "center",
        }}
      >
        {speaker ? <span style={{ color: "#E6C77A", marginRight: 12 }}>{speaker}:</span> : null}
        {text}
      </div>
    </AbsoluteFill>
  );
};

export const ChapterCard: React.FC<{ kicker: string; title: string }> = ({ kicker, title }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [2, 12], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0B0D", justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
      <div style={{ opacity: o, fontFamily: "Georgia, serif", color: "#B9A77F", letterSpacing: 14, fontSize: 34, marginBottom: 22 }}>{kicker}</div>
      <div style={{ opacity: o, fontFamily: "Georgia, serif", color: "#F2EEE4", letterSpacing: 8, fontSize: 96 }}>{title}</div>
    </AbsoluteFill>
  );
};

export const SheetLabel: React.FC<{ title: string; lines?: string[] }> = ({ title, lines = [] }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <div style={{ position: "absolute", top: 28, left: 36, fontFamily: "system-ui, sans-serif", color: "#101418" }}>
      <div style={{ fontSize: 34, fontWeight: 700 }}>{title}</div>
      {lines.map((l, i) => (
        <div key={i} style={{ fontSize: 22, marginTop: 6, opacity: 0.8 }}>{l}</div>
      ))}
    </div>
  </AbsoluteFill>
);
