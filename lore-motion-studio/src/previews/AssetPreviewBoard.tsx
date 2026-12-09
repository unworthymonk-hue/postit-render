import React from "react";
import { AbsoluteFill, Series } from "remotion";
import {
  StoryXCharacterRig,
  EdgeAnchoredReachingArm,
  ExpressionType,
} from "../components/characters/StoryXCharacterRig";
import {
  VillageExteriorSet,
  WarBurningVillageBackdrop,
  VectorRifle,
  SpokedBicycle,
  EditorialEuropeMap,
  FloatingMemoryHelmet,
} from "../components/environments/StoryXPropsAndSets";
import {
  DocumentaryHudLayer,
  NamePill,
  SunburstBackdrop,
  JaggedOceanWaves,
  AnchoredRedCircle,
  RubberStamp,
  OpaqueChapterCard,
} from "../components/ui/StoryXHudAndEnvironments";
import { AtmosphereLayer } from "../components/camera/StoryXCameraAndFx";

const BoardHeader: React.FC<{ sheet: string; title: string; subtitle: string }> = ({
  sheet,
  title,
  subtitle,
}) => (
  <div
    style={{
      position: "absolute",
      top: 28,
      left: 48,
      right: 48,
      display: "flex",
      justifyContent: "space-between",
      alignItems: "center",
      padding: "14px 24px",
      backgroundColor: "rgba(11, 13, 18, 0.9)",
      borderLeft: "5px solid #D4A843",
      borderRadius: 4,
      zIndex: 100,
    }}
  >
    <div>
      <div
        style={{
          color: "#D4A843",
          fontFamily: "Inter, system-ui, sans-serif",
          fontSize: 14,
          fontWeight: 700,
          letterSpacing: "0.24em",
          textTransform: "uppercase",
        }}
      >
        ASSET PREVIEW BOARD · {sheet}
      </div>
      <div
        style={{
          color: "#F3EFE6",
          fontFamily: "Georgia, serif",
          fontSize: 28,
          fontWeight: 700,
          marginTop: 2,
        }}
      >
        {title}
      </div>
    </div>
    <div
      style={{
        color: "#A8B0BC",
        fontFamily: "Inter, system-ui, sans-serif",
        fontSize: 15,
      }}
    >
      {subtitle}
    </div>
  </div>
);

/**
 * Sheet 1 (90 frames): Kinetic Character Rigs, Age Stages & All 6 Verified Expressions
 */
const Sheet01Characters: React.FC = () => {
  const expressions: ExpressionType[] = [
    "stern",
    "angry",
    "sad",
    "smirk",
    "calm_smile",
    "shocked",
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: "#141821" }}>
      <BoardHeader
        sheet="SHEET 1 / 4"
        title="Kinetic Character Rigs & Verified Expression Matrix"
        subtitle="Inspect walk cycle, waving arm, eye tracking, blinking, talking lip-sync & MCU framing"
      />
      <svg viewBox="0 0 1920 1080" width="100%" height="100%">
        {/* Top Row: 6 Expressions in MCU busts */}
        {expressions.map((expr, i) => {
          const cx = 200 + i * 304;
          return (
            <g key={expr}>
              <rect
                x={cx - 135}
                y={145}
                width={270}
                height={340}
                rx={10}
                fill="#1D2432"
                stroke="#303B4E"
                strokeWidth={2}
              />
              <defs>
                <clipPath id={`card_clip_${expr}`}>
                  <rect x={cx - 133} y={147} width={266} height={290} rx={8} />
                </clipPath>
              </defs>
              <g clipPath={`url(#card_clip_${expr})`}>
                <StoryXCharacterRig
                  mode="mcu"
                  ageStage={i % 2 === 0 ? "weathered" : "young_adult"}
                  x={cx}
                  y={300}
                  scale={0.95}
                  expression={expr}
                  hasEyebrowScar={i === 0 || i === 1}
                  hasStubble={i === 0 || i === 3}
                  hairStyle={i === 1 ? "helmet" : i === 4 ? "curly" : "short_crop"}
                  topStyle={i % 2 === 0 ? "jacket" : "uniform"}
                  topColor={i % 2 === 0 ? "#344254" : "#4D5A49"}
                  blinkOffsetFrames={i * 17}
                />
              </g>
              <text
                x={cx}
                y={468}
                textAnchor="middle"
                fill="#D4A843"
                fontFamily="Inter, system-ui, sans-serif"
                fontSize={16}
                fontWeight={700}
                letterSpacing="0.14em"
              >
                {expr.toUpperCase()}
              </text>
            </g>
          );
        })}

        {/* Bottom Row: Standing Motion Demos (Walk Cycle, Waving Brother, Talking/Pointing) */}
        <rect
          x={65}
          y={525}
          width={1790}
          height={500}
          rx={12}
          fill="#1B212C"
          stroke="#303B4E"
          strokeWidth={2}
        />
        <line x1={120} y1={955} x2={1800} y2={955} stroke="#3A4559" strokeWidth={3} />

        {/* Live Walk Cycle Demo */}
        <StoryXCharacterRig
          mode="standing"
          ageStage="child"
          x={380}
          y={955}
          scale={1.0}
          expression="stern"
          action="walk_across"
          walkFromX={260}
          walkDurationFrames={90}
          topColor="#8D4B3B"
          pantsColor="#434A54"
          blinkOffsetFrames={5}
        />
        <text x={320} y={1000} textAnchor="middle" fill="#CBD5E1" fontFamily="Inter, sans-serif" fontSize={16}>
          CHILD · WALK CYCLE
        </text>

        {/* Live Waving + Smiling Demo */}
        <StoryXCharacterRig
          mode="standing"
          ageStage="young_adult"
          x={960}
          y={955}
          scale={1.08}
          expression="calm_smile"
          rightArmPose="wave"
          hairStyle="slick_back"
          topColor="#47667C"
          pantsColor="#574D43"
          blinkOffsetFrames={28}
        />
        <NamePill text="THE BROTHER" targetHeadX={960} targetHeadY={592} enterFrame={10} />
        <text x={960} y={1000} textAnchor="middle" fill="#CBD5E1" fontFamily="Inter, sans-serif" fontSize={16}>
          ADULT · WAVE + NAME PILL
        </text>

        {/* Live Talking + Pointing Gesture Demo */}
        <StoryXCharacterRig
          mode="standing"
          ageStage="weathered"
          x={1520}
          y={955}
          scale={1.08}
          expression="stern"
          action="talk_gesturing"
          leftArmPose="raised_gesture"
          rightArmPose="point"
          isTalking
          hasStubble
          topStyle="striped_sweater"
          topColor="#C97F2E"
          stripeColor="#8C4828"
          pantsColor="#394B59"
          blinkOffsetFrames={40}
        />
        <text x={1520} y={1000} textAnchor="middle" fill="#CBD5E1" fontFamily="Inter, sans-serif" fontSize={16}>
          WEATHERED · TALKING + GESTURES
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/**
 * Sheet 2 (90 frames): Lived-In 8+ Prop Environments & Atmospheric Sets
 */
const Sheet02Environments: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#141821" }}>
      <BoardHeader
        sheet="SHEET 2 / 4"
        title="Multi-Plane Environments & Atmospheric Lighting Sets"
        subtitle="Village 12-Prop Exterior · Burning War Bokeh · Stormy Jagged Ocean · Sunburst Backdrop"
      />
      <svg viewBox="0 0 1920 1080" width="100%" height="100%">
        {[
          { x: 65, y: 145, label: "1. VILLAGE EXTERIOR (12+ PROPS + PECKING CHICKEN)", content: <VillageExteriorSet /> },
          { x: 985, y: 145, label: "2. WAR BURNING VILLAGE (7PX BOKEH + SMOKE)", content: <WarBurningVillageBackdrop bgBlurPx={7} /> },
          {
            x: 65,
            y: 605,
            label: "3. STORMY ADRIATIC PARALLAX WAVES",
            content: (
              <g>
                <rect x={0} y={0} width={1920} height={1080} fill="#111824" />
                <JaggedOceanWaves baseY={560} />
              </g>
            ),
          },
          {
            x: 985,
            y: 605,
            label: "4. ROTATING SUNBURST + FLOATING MEMORY HELMET",
            content: (
              <g>
                <SunburstBackdrop />
                <FloatingMemoryHelmet x={600} y={480} scale={1.5} />
              </g>
            ),
          },
        ].map((panel, i) => (
          <g key={i} transform={`translate(${panel.x}, ${panel.y})`}>
            <defs>
              <clipPath id={`env_panel_${i}`}>
                <rect x={0} y={0} width={870} height={405} rx={8} />
              </clipPath>
            </defs>
            <g clipPath={`url(#env_panel_${i})`}>
              <g transform="scale(0.453125, 0.375)">{panel.content}</g>
            </g>
            <rect x={0} y={0} width={870} height={405} rx={8} fill="none" stroke="#3A4559" strokeWidth={2.5} />
            <rect x={0} y={365} width={870} height={40} fill="rgba(11,13,18,0.82)" />
            <text
              x={18}
              y={391}
              fill="#D4A843"
              fontFamily="Inter, system-ui, sans-serif"
              fontSize={15}
              fontWeight={700}
              letterSpacing="0.12em"
            >
              {panel.label}
            </text>
          </g>
        ))}
      </svg>
    </AbsoluteFill>
  );
};

/**
 * Sheet 3 (90 frames): Editorial Map, Reaching Arm + Detailed Rifle & Props
 */
const Sheet03PropsAndMap: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#141821" }}>
      <BoardHeader
        sheet="SHEET 3 / 4"
        title="Editorial Map, Edge-Anchored Arm & Hero Vector Props"
        subtitle="Zero conveyor-belt props · Closed coastlines · Real blurred human silhouette shadow"
      />
      <svg viewBox="0 0 1920 1080" width="100%" height="100%">
        {/* Left: Full Editorial Europe Map preview */}
        <g transform="translate(65, 155)">
          <defs>
            <clipPath id="map_preview_clip">
              <rect x={0} y={0} width={1040} height={855} rx={10} />
            </clipPath>
          </defs>
          <g clipPath="url(#map_preview_clip)">
            <g transform="scale(0.542, 0.792)">
              <EditorialEuropeMap routeStartFrame={10} routeDurationFrames={40} />
              <RubberStamp text="MISSING" x={645} y={305} startFrame={45} />
            </g>
          </g>
          <rect x={0} y={0} width={1040} height={855} rx={10} fill="none" stroke="#3A4559" strokeWidth={2.5} />
        </g>

        {/* Top-Right: Edge-Anchored Reaching Arm gripping Vector Rifle */}
        <g transform="translate(1145, 155)">
          <defs>
            <clipPath id="arm_preview_clip">
              <rect x={0} y={0} width={710} height={415} rx={10} />
            </clipPath>
          </defs>
          <rect x={0} y={0} width={710} height={415} rx={10} fill="#251C1D" />
          <g clipPath="url(#arm_preview_clip)">
            <g transform="scale(0.45) translate(-220, -40)">
              <EdgeAnchoredReachingArm side="right" enterFrame={8} targetHandX={1120} targetHandY={480}>
                <VectorRifle scale={0.95} />
              </EdgeAnchoredReachingArm>
            </g>
          </g>
          <rect x={0} y={0} width={710} height={415} rx={10} fill="none" stroke="#3A4559" strokeWidth={2.5} />
          <text x={20} y={394} fill="#D4A843" fontFamily="Inter, sans-serif" fontSize={15} fontWeight={700} letterSpacing="0.1em">
            EDGE-ANCHORED ARM + LOCKED VECTOR RIFLE
          </text>
        </g>

        {/* Bottom-Right: Spoked Bicycle & Red Marker */}
        <g transform="translate(1145, 595)">
          <rect x={0} y={0} width={710} height={415} rx={10} fill="#272D38" stroke="#3A4559" strokeWidth={2.5} />
          <SpokedBicycle x={175} y={255} scale={1.08} />
          <AnchoredRedCircle targetX={355} targetY={210} radius={135} startFrame={18} />
          <text x={20} y={394} fill="#D4A843" fontFamily="Inter, sans-serif" fontSize={15} fontWeight={700} letterSpacing="0.1em">
            SPOKED BICYCLE + ANCHORED RED MARKER CIRCLE
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/**
 * Sheet 4 (90 frames): Persistent HUD & Opaque Chapter Card
 */
const Sheet04HudAndChapter: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
      <OpaqueChapterCard chapterLabel="CHAPTER I" title="THE SURVIVOR" />
      <DocumentaryHudLayer location="PREVIEW · HUD CHECK" seriesTitle="STORY OF THE SOLDIER" />
      <AtmosphereLayer mode="dust" vignetteStrength={0.45} />
    </AbsoluteFill>
  );
};

/**
 * Mandatory Asset Preview Board Composition (360 frames @ 30fps = 4 sheets x 3s each)
 */
export const AssetPreviewBoard: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
      <Series>
        <Series.Sequence durationInFrames={90}>
          <Sheet01Characters />
        </Series.Sequence>
        <Series.Sequence durationInFrames={90}>
          <Sheet02Environments />
        </Series.Sequence>
        <Series.Sequence durationInFrames={90}>
          <Sheet03PropsAndMap />
        </Series.Sequence>
        <Series.Sequence durationInFrames={90}>
          <Sheet04HudAndChapter />
        </Series.Sequence>
      </Series>
    </AbsoluteFill>
  );
};
