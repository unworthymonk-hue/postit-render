import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from "remotion";
import { StoryXCharacterRig, EdgeAnchoredReachingArm } from "../reference/StoryXCharacterRig";
import {
  LocationBadge, SeriesWatermark, NamePill, SunburstBackdrop,
  AnchoredRedCircle, RubberStamp, OpaqueChapterCard,
} from "../reference/StoryXHudAndEnvironments";
import { CameraRig, AtmosphereLayer } from "../reference/StoryXCameraAndFx";
import { INK, PALETTE } from "../theme/tokens";

const Stage: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg viewBox="0 0 1920 1080" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
    {children}
  </svg>
);

// Shot 1 (f0-75): Wide lived-in village set
const VillageShot: React.FC = () => (
  <AbsoluteFill>
    <CameraRig durationInFrames={75} zoomFrom={1.0} zoomTo={1.04}>
      <Stage>
        <rect width={1920} height={640} fill={PALETTE.stucco} />
        <path d="M0 620 Q480 520 960 610 T1920 600 L1920 880 L0 880 Z" fill={PALETTE.olive} stroke={INK} strokeWidth={1.4} />
        <rect x={1280} y={520} width={90} height={90} fill="#B9AA8E" stroke={INK} strokeWidth={1.2} />
        <rect x={1400} y={540} width={70} height={70} fill="#B9AA8E" stroke={INK} strokeWidth={1.2} />
        <rect width={1920} height={880} y={880} fill={PALETTE.dirt} />
        {/* House with exposed brick patches */}
        <rect x={180} y={330} width={600} height={550} fill={PALETTE.stucco} stroke={INK} strokeWidth={2.4} />
        <rect x={200} y={560} width={120} height={60} fill={PALETTE.brick} stroke={INK} strokeWidth={1.1} />
        <rect x={560} y={400} width={100} height={50} fill={PALETTE.brick} stroke={INK} strokeWidth={1.1} />
        <path d="M 330 620 L 350 700 L 340 760" fill="none" stroke={INK} strokeWidth={1} opacity={0.5} />
        <rect x={250} y={420} width={150} height={120} fill="#2B2A2A" stroke={INK} strokeWidth={2} />
        <rect x={250} y={540} width={150} height={26} fill={PALETTE.brick} stroke={INK} strokeWidth={1.4} />
        <circle cx={280} cy={528} r={10} fill="#7D8B62" stroke={INK} strokeWidth={1} />
        <circle cx={320} cy={522} r={12} fill="#7D8B62" stroke={INK} strokeWidth={1} />
        <rect x={470} y={600} width={130} height={280} fill={PALETTE.tealDoor} stroke={INK} strokeWidth={2.2} />
        <circle cx={585} cy={745} r={4} fill={INK} />
        <rect x={430} y={860} width={170} height={20} fill="#A9A08C" stroke={INK} strokeWidth={1.4} />
        <rect x={440} y={880} width={150} height={12} fill="#A9A08C" stroke={INK} strokeWidth={1.2} />
        {/* Fence + spoked bicycle + grass tufts */}
        <rect x={1500} y={680} width={420} height={200} fill={PALETTE.woodFence} stroke={INK} strokeWidth={2} />
        {Array.from({ length: 9 }).map((_, i) => (
          <line key={i} x1={1520 + i * 46} y1={680} x2={1520 + i * 46} y2={880} stroke={INK} strokeWidth={1.2} opacity={0.6} />
        ))}
        <circle cx={1600} cy={900} r={52} fill="none" stroke={INK} strokeWidth={4} />
        <circle cx={1760} cy={900} r={52} fill="none" stroke={INK} strokeWidth={4} />
        <path d="M 1600 900 L 1680 820 L 1760 900 M 1680 820 L 1680 900" fill="none" stroke={INK} strokeWidth={2.2} />
        <path d="M 1100 880 l -8 -22 l 8 6 l 6 -10 l 4 26 Z M 1300 880 l -6 -18 l 8 8 l 4 -12 l 2 22 Z" fill="#6E7A4E" stroke={INK} strokeWidth={0.8} />
        {/* Two front-facing standing characters */}
        <StoryXCharacterRig x={820} y={880} scale={0.9} mode="standing" expression="stern"
          topStyle="striped_sweater" topColor="#8A4B2E" stripeColor="#D8C9A8" hairStyle="short_crop" hairColor="#241C18" />
        <StoryXCharacterRig x={1080} y={880} scale={0.9} mode="standing" expression="calm_smile" ageStage="young_adult"
          topStyle="sweater" topColor="#4F5B66" hairStyle="curly" hairColor="#3A2A20" blinkOffsetFrames={40} />
        <NamePill text="THE BROTHER" targetHeadX={1080} targetHeadY={613} enterFrame={22} />
      </Stage>
    </CameraRig>
    <AtmosphereLayer mode="dust" />
    <LocationBadge text="THE VILLAGE" />
    <SeriesWatermark text="STORY OF THE SOLDIER" />
  </AbsoluteFill>
);

// Shot 2 (f75-156): Bokeh war MCU + edge-anchored rifle handover
const WarShot: React.FC = () => {
  const frame = useCurrentFrame();
  const slide = interpolate(frame, [15, 33], [900, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <CameraRig durationInFrames={81} zoomFrom={1.0} zoomTo={1.05}>
        <Stage>
          <defs>
            <linearGradient id="warSky" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor={PALETTE.smokyTop} />
              <stop offset="100%" stopColor={PALETTE.smokyBottom} />
            </linearGradient>
            <filter id="bokeh7"><feGaussianBlur stdDeviation={7} /></filter>
          </defs>
          <g filter="url(#bokeh7)">
            <rect width={1920} height={1080} fill="url(#warSky)" />
            <polygon points="0,700 300,480 520,650 800,430 1100,640 1400,470 1920,690 1920,1080 0,1080" fill="#1E1415" />
            <rect x={1200} y={620} width={220} height={260} fill="#2E2828" />
            <polygon points="1180,620 1310,500 1440,620" fill="#3A2A22" />
            <rect x={200} y={650} width={180} height={230} fill="#2E2828" />
            <circle cx={520} cy={420} r={110} fill="#524B4B" opacity={0.7} />
            <circle cx={640} cy={340} r={150} fill="#524B4B" opacity={0.55} />
            <circle cx={1500} cy={330} r={120} fill="#524B4B" opacity={0.6} />
          </g>
          {/* Sharp foreground */}
          <StoryXCharacterRig x={700} y={640} scale={1.25} mode="mcu" expression="stern"
            hairStyle="helmet" helmetColor="#535C4B" topStyle="uniform" topColor={PALETTE.militaryOlive}
            hasEyebrowScar blinkOffsetFrames={0} />
          <EdgeAnchoredReachingArm side="right" handX={1080} handY={780} sleeveColor={PALETTE.militaryOlive}>
            <g transform={`translate(${slide}, 0)`}>
              <rect x={-8} y={-300} width={16} height={320} fill="#2A2624" stroke={INK} strokeWidth={2} />
              <rect x={-14} y={10} width={28} height={44} fill={PALETTE.woodFence} stroke={INK} strokeWidth={2} />
            </g>
          </EdgeAnchoredReachingArm>
        </Stage>
      </CameraRig>
      <AtmosphereLayer mode="embers" />
      <LocationBadge text="THE WAR" />
      <SeriesWatermark text="STORY OF THE SOLDIER" />
    </AbsoluteFill>
  );
};

// Shot 3 (f156-234): Editorial map + stamp slam
const MapShot: React.FC = () => (
  <AbsoluteFill>
    <CameraRig durationInFrames={78} zoomFrom={1.0} zoomTo={1.02} impactFrames={[46]} shakeIntensity={8}>
      <Stage>
        <rect width={1920} height={1080} fill={PALETTE.slateSea} />
        <polygon
          points="0,0 1920,0 1920,300 1500,380 1250,300 1100,460 980,600 1060,760 880,900 700,820 520,700 380,560 200,600 0,520"
          fill={PALETTE.parchment} stroke={INK} strokeWidth={2}
        />
        <text x={300} y={260} fill={INK} fontFamily="Georgia, serif" fontSize={34} letterSpacing="0.3em">EUROPE</text>
        <text x={1180} y={700} fill={INK} fontFamily="Georgia, serif" fontSize={22} letterSpacing="0.3em" opacity={0.7}>ADRIATIC</text>
        <polyline points="520,760 580,740 640,770 700,740" fill="none" stroke={INK} strokeWidth={1.4} />
        <polyline
          points="700,640 820,700 920,760 1000,800"
          fill="none" stroke={PALETTE.pin} strokeWidth={4} strokeDasharray="10 10"
          strokeDashoffset={interpolate(useCurrentFrame(), [26, 46], [300, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
        />
        <AnchoredRedCircle targetX={1000} targetY={800} startFrame={26} />
        <circle cx={1000} cy={800} r={10} fill={PALETTE.pin} stroke={INK} strokeWidth={1.5} />
        <ellipse cx={1800} cy={620} rx={260} ry={420} fill="#0C0A08" opacity={0.48} style={{ filter: "blur(9px)" }} />
        <RubberStamp text="MISSING" x={1380} y={560} startFrame={46} />
      </Stage>
    </CameraRig>
    <LocationBadge text="THE CROSSING" />
    <SeriesWatermark text="STORY OF THE SOLDIER" />
  </AbsoluteFill>
);

// Shot 4 (f234-268): Sunburst identity portrait
const SunburstShot: React.FC = () => {
  const frame = useCurrentFrame();
  const helmetOpacity = interpolate(frame, [0, 20], [0, 0.9], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <Stage>
        <SunburstBackdrop />
        <g opacity={helmetOpacity} transform="translate(560, 520)">
          <path d="M -60 0 C -60 -60, 60 -60, 60 0 Z" fill="#535C4B" stroke={INK} strokeWidth={2.4} />
          <rect x={-70} y={0} width={140} height={10} fill="#3B4236" stroke={INK} strokeWidth={1.6} />
        </g>
        <StoryXCharacterRig x={960} y={720} scale={1.15} mode="mcu" expression="stern"
          hairStyle="short_crop" hairColor="#8F8A84" topStyle="jacket" topColor="#2F3436"
          hasStubble hasEyebrowScar />
      </Stage>
      <AtmosphereLayer mode="dust" />
      <LocationBadge text="THE SURVIVOR" />
    </AbsoluteFill>
  );
};

export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#0B0B0D" }}>
    <Sequence from={0} durationInFrames={75}><VillageShot /></Sequence>
    <Sequence from={75} durationInFrames={81}><WarShot /></Sequence>
    <Sequence from={156} durationInFrames={78}><MapShot /></Sequence>
    <Sequence from={234} durationInFrames={34}><SunburstShot /></Sequence>
    <Sequence from={268} durationInFrames={32}>
      <OpaqueChapterCard chapterLabel="CHAPTER I" title="THE SURVIVOR" />
    </Sequence>
  </AbsoluteFill>
);
