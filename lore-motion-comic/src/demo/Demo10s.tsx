import React from "react";
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame } from "remotion";
import { CameraRig } from "../components/camera/CameraRig";
import { AtmosphereLayer } from "../components/fx/AtmosphereLayer";
import { CharacterRig } from "../components/characters/CharacterRig";
import { EnvironmentStack } from "../components/environments/EnvironmentStack";
import { CalloutTag, ChapterCard, RedMarkerAnnotation, RubberStamp, PolaroidCard, ReachingArm } from "../components/ui/Overlays";
import { palette, fonts } from "../theme/tokens";

// Built-in 10s script. Shot boundaries at 30fps (see spec table).
export const DEMO_DURATION_FRAMES = 300;

// ---- Shot 1 (0–66): MCU firelight protagonist ----
const ShotOne: React.FC = () => (
  <AbsoluteFill>
    <CameraRig durationInFrames={66} scaleFrom={1.0} scaleTo={1.07}>
      <EnvironmentStack preset="burningRowhouse" bgBlurPx={7} flashIntensity={0.8} />
      <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
        <CharacterRig variant="adult" outfit="tactical" expression="stern" coat="#1E2630" x={720} y={150} scale={2.6} rimLightColor="#FF8A2B" rimLightSide="left" blinkOffsetFrames={0} />
      </svg>
    </CameraRig>
    <AtmosphereLayer embers={28} dust={14} seed={11} cones={[{ x: 1500, topW: 60, bottomW: 420, height: 1080, color: "#FFB067", opacity: 0.2 }]} />
    <CalloutTag text="The Survivor" x={1040} y={210} tilt={-2} startFrame={18} />
  </AbsoluteFill>
);

// ---- Shot 2 (66–144): top-down desk and dossier ----
const ShotTwo: React.FC = () => {
  const frame = useCurrentFrame();
  const impact = 26; // global f92
  return (
    <CameraRig durationInFrames={78} scaleFrom={1.0} scaleTo={1.03} impactFrames={[impact]} shakeIntensity={9}>
      <AbsoluteFill style={{ background: `linear-gradient(90deg, ${palette.woodDesk}, #46301F, ${palette.woodDesk})` }}>
        <AbsoluteFill style={{ background: `repeating-linear-gradient(0deg, transparent 0 58px, ${palette.woodSeam} 58px 61px)` }} />
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, rgba(255,228,181,0.22), transparent 45%)` }} />
      </AbsoluteFill>
      <PolaroidCard x={640} y={180} rotate={-5} caption="the house. the night." startFrame={0} width={400}>
        <svg width="360" height="360" viewBox="0 0 360 360">
          <rect width="360" height="360" fill="#3A1E14" />
          <rect x="60" y="120" width="240" height="220" fill="#4A1E14" stroke="#12100E" strokeWidth={3} />
          <path d="M40 130 L180 60 L320 130 Z" fill="#2A1A14" />
          <rect x="110" y="170" width="50" height="60" fill="#FF8A2B" />
          <rect x="200" y="170" width="50" height="60" fill="#FF8A2B" />
        </svg>
      </PolaroidCard>
      <div style={{ position: "absolute", left: 1040, top: 260, width: 560, height: 420, background: "#D9C7A0", border: "2px solid #8A7452", transform: "rotate(3deg)", boxShadow: "8px 12px 20px rgba(0,0,0,0.5)", padding: 40, boxSizing: "border-box" }}>
        <div style={{ fontFamily: fonts.label, fontWeight: 800, color: "#2A1A10", fontSize: 30, letterSpacing: "0.1em" }}>CASE #47 — MANCHESTER</div>
        <div style={{ fontFamily: fonts.handwritten, color: "#3B2A1A", fontSize: 30, marginTop: 24, lineHeight: 1.4 }}>File stamped closed.<br />Witness: none.</div>
      </div>
      <ReachingArm from="bottom" startFrame={0} endX={1380} endY={640} />
      <RubberStamp text="DECEASED" x={1140} y={380} impactFrame={impact} />
    </CameraRig>
  );
};

// ---- Shot 3 (144–222): diagonal split, cold vs warm ----
const ShotThree: React.FC = () => {
  const frame = useCurrentFrame();
  const drift = interpolate(frame, [0, 78], [-24, 24], { extrapolateRight: "clamp" });
  const smoke = interpolate(frame % 40, [0, 40], [0, -60]);
  return (
    <AbsoluteFill>
      {/* Left panel: cold night rain (diagonal clip) */}
      <AbsoluteFill style={{ clipPath: "polygon(0 0, 52% 0, 46% 100%, 0 100%)" }}>
        <AbsoluteFill style={{ transform: `translateX(${drift}px)` }}>
          <EnvironmentStack preset="coldStreet" />
          <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
            <CharacterRig variant="silhouette" expression="neutral" x={360} y={260} scale={2.4} rimLightColor="#60A5FA" rimLightSide="right" />
          </svg>
          <AtmosphereLayer rain={90} seed={21} />
        </AbsoluteFill>
      </AbsoluteFill>
      {/* Right panel: warm amber interior with commander */}
      <AbsoluteFill style={{ clipPath: "polygon(52% 0, 100% 0, 100% 100%, 46% 100%)" }}>
        <AbsoluteFill style={{ transform: `translateX(${-drift}px)` }}>
          <EnvironmentStack preset="warmInterior" />
          <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
            <CharacterRig variant="adult" outfit="suit" expression="smirk" coat="#2B2118" x={1180} y={210} scale={2.4} rimLightColor="#F59E0B" rimLightSide="left" holdCigar mouthOpen={0} />
          </svg>
          <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
            <g opacity={0.35}>
              <path d={`M1560 380 Q1520 ${330 + smoke} 1560 ${280 + smoke} T1550 ${180 + smoke}`} fill="none" stroke="#DDD" strokeWidth={6} strokeLinecap="round" />
            </g>
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
      {/* Crisp 5px white diagonal divider */}
      <svg width="1920" height="1080" style={{ position: "absolute", inset: 0 }}>
        <line x1="1000" y1="0" x2="880" y2="1080" stroke="#FFFFFF" strokeWidth={5} />
      </svg>
      <RedMarkerAnnotation cx={1380} cy={270} rx={95} ry={120} startFrame={30} />
      <CalloutTag text="The Traitor" x={1040} y={760} tilt={-2} startFrame={30} />
    </AbsoluteFill>
  );
};

// ---- Shot 4 (222–300): silhouette snap zoom, rack focus, chapter card ----
const ShotFour: React.FC = () => {
  const frame = useCurrentFrame();
  const blur = interpolate(frame, [0, 33], [6, 0], { extrapolateRight: "clamp" });
  const flame = (i: number) => 1 + Math.sin(frame * 0.6 + i) * 0.08;
  return (
    <AbsoluteFill style={{ background: "#0B0B0D" }}>
      <CameraRig durationInFrames={78} scaleFrom={1.0} scaleTo={1.0} snapZoomAt={0} snapZoomTo={1.35} impactFrames={[]}>
        <EnvironmentStack preset="burningRowhouse" bgBlurPx={blur} flashIntensity={1} />
        <svg width="1920" height="1080" viewBox="0 0 1920 1080" style={{ position: "absolute", inset: 0 }}>
          {/* Scalloped vector flames: outer crimson, mid orange, core yellow */}
          {[0, 1, 2, 3, 4].map((i) => (
            <path key={i} transform={`translate(${760 + i * 80} 900) scale(${flame(i)})`}
              d="M0 0 Q-30 -120 -10 -190 Q10 -120 30 -140 Q40 -60 0 0 Z"
              fill={i % 2 ? palette.fire.mid : palette.fire.outer} opacity={0.9} />
          ))}
          <CharacterRig variant="silhouette" x={760} y={170} scale={2.8} rimLightColor="#FF7A1A" rimLightSide="right" />
          {frame >= 12 && (
            <g>
              <circle cx={900} cy={300} r={6} fill="#FFD9A0" />
              <circle cx={930} cy={300} r={6} fill="#FFD9A0" />
            </g>
          )}
        </svg>
      </CameraRig>
      <AtmosphereLayer embers={40} seed={31} vignette={0.7} />
      <Sequence from={34} durationInFrames={44}>
        <ChapterCard label="Chapter I" title="The Ghost" durationInFrames={44} />
      </Sequence>
    </AbsoluteFill>
  );
};

export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ background: "#050408" }}>
    <Sequence from={0} durationInFrames={66}><ShotOne /></Sequence>
    <Sequence from={66} durationInFrames={78}><ShotTwo /></Sequence>
    <Sequence from={144} durationInFrames={78}><ShotThree /></Sequence>
    <Sequence from={222} durationInFrames={78}><ShotFour /></Sequence>
  </AbsoluteFill>
);
