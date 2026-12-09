import React from "react";
import { AbsoluteFill } from "remotion";
import { StoryXCharacterRig, EdgeAnchoredReachingArm, ExpressionType } from "../reference/StoryXCharacterRig";
import {
  LocationBadge, SeriesWatermark, NamePill, RubberStamp, SunburstBackdrop,
} from "../reference/StoryXHudAndEnvironments";
import { INK, PALETTE } from "../theme/tokens";

const EXPRESSIONS: ExpressionType[] = ["stern", "angry", "sad", "smirk", "calm_smile", "shocked"];

// Approval gate: inspect every rig, HUD element and overlay before the full video is built.
export const AssetPreviewBoard: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#1B1E23" }}>
    <svg viewBox="0 0 1920 1080" width="100%" height="100%">
      <text x={160} y={150} fill="#EAE4D7" fontFamily="Inter, system-ui, sans-serif" fontSize={26} letterSpacing="0.2em">CHARACTER MATRIX: MCU EXPRESSIONS</text>
      {EXPRESSIONS.map((ex, i) => (
        <g key={ex}>
          <StoryXCharacterRig x={180 + i * 280} y={520} scale={0.6} mode="mcu" expression={ex} hairStyle="short_crop" topStyle="uniform" topColor={PALETTE.militaryOlive} />
          <text x={180 + i * 280} y={600} textAnchor="middle" fill="#B9B2A0" fontFamily="Inter, system-ui, sans-serif" fontSize={18}>{ex}</text>
        </g>
      ))}

      <text x={160} y={680} fill="#EAE4D7" fontFamily="Inter, system-ui, sans-serif" fontSize={26} letterSpacing="0.2em">STANDING + OVERLAYS</text>
      <StoryXCharacterRig x={260} y={1020} scale={0.8} mode="standing" expression="smirk" topStyle="jacket" topColor="#2F3436" hairStyle="slick_back" hairColor="#1C1A18" />
      <NamePill text="THE BROTHER" targetHeadX={260} targetHeadY={760} />

      <rect x={620} y={720} width={1200} height={260} fill="#243244" stroke={INK} strokeWidth={2} />
      <SunburstBackdrop centerX={1220} centerY={850} rays={14} />
      <EdgeAnchoredReachingArm side="right" handX={1500} handY={830} sleeveColor={PALETTE.militaryOlive}>
        <rect x={-8} y={-150} width={16} height={170} fill="#2A2624" stroke={INK} strokeWidth={2} />
      </EdgeAnchoredReachingArm>
      <RubberStamp text="MISSING" x={1000} y={800} startFrame={0} />
    </svg>
    <LocationBadge text="THE VILLAGE" />
    <SeriesWatermark text="STORY OF THE SOLDIER" />
  </AbsoluteFill>
);
