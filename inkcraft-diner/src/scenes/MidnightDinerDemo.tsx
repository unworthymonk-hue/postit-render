import React from 'react';
import { AbsoluteFill, Series, useCurrentFrame, interpolate } from 'remotion';
import { InkCraft2DCharacterRig } from '../studio/2d-characters/InkCraft2DCharacterRig';
import { RainyNightStreet2D, MidnightDinerInterior2D } from '../studio/2d-world/Detailed2DWorldKit';
import {
  Cinema2DCameraRig,
  ParallaxPlane2D,
  FastForegroundWipe2D,
} from '../studio/2d-camera/Cinema2DCameraRig';
import { Lighting2DRig } from '../studio/2d-lighting/Lighting2DRig';
import {
  WeatherParticles2D,
  SteamCurls2D,
  CinemaVignetteOverlay,
  OpaqueLuxuryChapterCard,
} from '../studio/2d-atmosphere/Atmosphere2DVfx';
import { KAI_BASE_PROPS, TALL_MAN_BASE_PROPS } from '../cast/demoCast';

const STAGE_W = 1080;
const STAGE_H = 1920;

/**
 * Subtle deterministic SVG fractal-noise film grain overlay (opacity 0.04)
 */
const SubtleFilmGrainOverlay: React.FC = () => {
  const frame = useCurrentFrame();
  // Deterministic seed shift every 2 frames for organic 15fps cinema grain feel
  const seed = (Math.floor(frame / 2) % 24) + 1;
  return (
    <svg
      width="100%"
      height="100%"
      style={{
        position: 'absolute',
        inset: 0,
        pointerEvents: 'none',
        zIndex: 70,
        opacity: 0.04,
        mixBlendMode: 'overlay',
      }}
    >
      <filter id={`cinema-grain-${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves={2} seed={seed} />
      </filter>
      <rect width="100%" height="100%" filter={`url(#cinema-grain-${seed})`} />
    </svg>
  );
};

/**
 * SHOT 1 (Global f0-96, 3.2s) — Rainy Midnight Street Outside the Diner
 * Mood: rainy_street_noir | Camera: tracking_follow (pan left x: +40 -> -35, zoom 1.0 -> 1.06)
 * Kai walks calmly right-to-left holding coffee cup into warm diner neon glow;
 * Tall Man watches from deep background-right under distant glow.
 */
const Shot1RainyStreet: React.FC = () => {
  const frame = useCurrentFrame();
  const kaiX = interpolate(frame, [0, 95], [640, 395], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill>
      <Cinema2DCameraRig
        preset="tracking_follow"
        durationInFrames={96}
        fromX={40}
        toX={-35}
        fromY={0}
        toY={-8}
        fromZoom={1.0}
        toZoom={1.06}
        transformOrigin="50% 62%"
        handheldStrength={0.55}
      >
        <RainyNightStreet2D width={STAGE_W} height={STAGE_H}>
          {/* Deep background-right: The Tall Man watching under distant neon glow */}
          <InkCraft2DCharacterRig
            {...TALL_MAN_BASE_PROPS}
            x={870}
            y={1245}
            scale={0.72}
            facing={-1}
            view="profile"
            action="idle_alive"
            eyelidMood="angry_v"
            mouth="closed"
            lookX={-0.7}
            lightDirection="left"
            rimLightColor="#7CCBFF"
            rimLightOpacity={0.68}
            shadowTint="rgba(12, 18, 36, 0.34)"
          />

          {/* Mid-foreground sidewalk: Kai walking calmly right-to-left with coffee cup */}
          <InkCraft2DCharacterRig
            {...KAI_BASE_PROPS}
            x={kaiX}
            y={1385}
            scale={1.08}
            facing={-1}
            view="three_quarter"
            action="walk_and_hold"
            eyelidMood="deadpan"
            mouth="closed"
            lookX={-0.25}
            rightHandProp="coffee_cup"
            lightDirection="left"
            rimLightColor="#FFD89B"
            rimLightOpacity={0.78}
            shadowTint="rgba(14, 18, 36, 0.30)"
          />
        </RainyNightStreet2D>

        {/* PLANE 4: Edge-Only Blurred Foreground Framing (Outer 12% only, never blocks faces) */}
        <ParallaxPlane2D depth={1.35} blurPx={3.2}>
          <svg
            viewBox={`0 0 ${STAGE_W} ${STAGE_H}`}
            width="100%"
            height="100%"
            preserveAspectRatio="xMidYMid slice"
          >
            {/* Left edge blurred dark street-sign post */}
            <rect x={-18} y={0} width={76} height={STAGE_H} fill="#0B0E17" opacity={0.86} />
            {/* Right edge subtle blurred tree branch silhouette */}
            <path
              d="M 1090 120 Q 1015 160 970 210 Q 1030 190 1090 175 Z"
              fill="#0A0E18"
              opacity={0.75}
            />
          </svg>
        </ParallaxPlane2D>

        {/* 2D Cinema Lighting Stack */}
        <Lighting2DRig
          mood="rainy_street_noir"
          width={STAGE_W}
          height={STAGE_H}
          cones={[
            {
              x: 367,
              y: 424,
              spreadBottom: 470,
              length: 1060,
              color: '#FFB35C',
              opacity: 0.56,
              flicker: true,
            },
            {
              x: 790,
              y: 745,
              spreadBottom: 420,
              length: 760,
              color: '#FF5E70',
              opacity: 0.34,
              flicker: true,
            },
          ]}
          pools={[
            { cx: 365, cy: 1390, rx: 245, ry: 54, color: '#FFB35C', opacity: 0.46 },
            { cx: 790, cy: 1340, rx: 230, ry: 46, color: '#FF6B7A', opacity: 0.28 },
          ]}
        />

        {/* Deterministic Angled Rain + Ground Puddle Ripples */}
        <WeatherParticles2D
          mode="rain"
          count={78}
          width={STAGE_W}
          height={STAGE_H}
          groundY={1470}
        />

        <CinemaVignetteOverlay strength={0.54} />
        <SubtleFilmGrainOverlay />

        {/* Snappy 7-Frame Foreground Wipe (local f89-96) */}
        <FastForegroundWipe2D startFrame={89} durationFrames={7} direction="left" color="#080A12" />
      </Cinema2DCameraRig>
    </AbsoluteFill>
  );
};

/**
 * SHOT 2 (Global f96-204, 3.6s / 108f) — Inside the Midnight Diner Booth
 * Mood: warm_diner_night | Camera: dialogue_drift (zoom 1.0 -> 1.09, impactFrames={[52]})
 * Staggered Depth Staging:
 * - Tall Man midground-right: leans forward yelling (f0-39), slams table (actionStartFrame=40 -> impact at f52 = global f148), glares teeth_grit.
 * - Kai foreground-left: relaxed deadpan, casually sips coffee (local f20-68), zero flinch on slam.
 */
const Shot2DinerBooth: React.FC = () => {
  const frame = useCurrentFrame();

  const tallManSlamming = frame >= 40;
  const tallManTalking = frame < 44;
  const kaiSipping = frame >= 20 && frame <= 68;
  const kaiSipMouth = frame >= 34 && frame <= 54 ? 'sip_o' : 'closed';

  return (
    <AbsoluteFill>
      <Cinema2DCameraRig
        preset="dialogue_drift"
        durationInFrames={108}
        fromX={-8}
        toX={12}
        fromY={0}
        toY={-16}
        fromZoom={1.0}
        toZoom={1.09}
        transformOrigin="50% 56%"
        handheldStrength={0.6}
        impactFrames={[52]}
        impactStrength={14}
      >
        <MidnightDinerInterior2D
          width={STAGE_W}
          height={STAGE_H}
          foregroundTableOverlay={
            <>
              {/* Rising steam curls from Kai's coffee cup area */}
              <SteamCurls2D x={340} y={1280} scale={1.1} />
            </>
          }
        >
          {/* Midground-right: The Tall Man leaning forward & slamming table */}
          <InkCraft2DCharacterRig
            {...TALL_MAN_BASE_PROPS}
            x={770}
            y={1445}
            scale={1.02}
            facing={-1}
            view="three_quarter"
            action={tallManSlamming ? 'slam_table' : 'lean_forward'}
            actionStartFrame={40}
            eyelidMood="angry_v"
            mouth={frame >= 52 ? 'teeth_grit' : 'wide_yell'}
            isTalking={tallManTalking}
            lookX={-0.55}
            lookY={0.12}
            lightDirection="left"
            rimLightColor="#FFD79A"
            rimLightOpacity={0.82}
            shadowTint="rgba(34, 18, 16, 0.30)"
            showGroundShadow={false}
          />

          {/* Foreground-left: Kai sitting relaxed, deadpan sipping coffee */}
          <InkCraft2DCharacterRig
            {...KAI_BASE_PROPS}
            x={290}
            y={1470}
            scale={1.16}
            facing={1}
            view="three_quarter"
            action={kaiSipping ? 'sip_drink' : 'sit_relaxed'}
            actionStartFrame={20}
            eyelidMood="deadpan"
            mouth={kaiSipMouth}
            isTalking={false}
            lookX={0.55}
            lookY={-0.08}
            rightHandProp="coffee_cup"
            lightDirection="right"
            rimLightColor="#FFD79A"
            rimLightOpacity={0.8}
            shadowTint="rgba(32, 18, 16, 0.26)"
            showGroundShadow={false}
          />
        </MidnightDinerInterior2D>

        {/* PLANE 4: Edge-only blurred foreground diner booth corner */}
        <ParallaxPlane2D depth={1.35} blurPx={3.4}>
          <svg
            viewBox={`0 0 ${STAGE_W} ${STAGE_H}`}
            width="100%"
            height="100%"
            preserveAspectRatio="xMidYMid slice"
          >
            <path
              d="M -20 1560 L 125 1620 L 110 1940 L -20 1940 Z"
              fill="#2B0E12"
              opacity={0.78}
            />
            <path
              d="M 1100 1590 L 965 1650 L 980 1940 L 1100 1940 Z"
              fill="#2B0E12"
              opacity={0.74}
            />
          </svg>
        </ParallaxPlane2D>

        {/* 2D Cinema Lighting Stack: Warm Pendant Cone + Elliptical Table Pool */}
        <Lighting2DRig
          mood="warm_diner_night"
          width={STAGE_W}
          height={STAGE_H}
          cones={[
            {
              x: 540,
              y: 676,
              spreadBottom: 680,
              length: 790,
              color: '#FFA64D',
              opacity: 0.62,
              flicker: false,
            },
          ]}
          pools={[
            { cx: 540, cy: 1345, rx: 325, ry: 72, color: '#FFC375', opacity: 0.54 },
            { cx: 540, cy: 1620, rx: 360, ry: 80, color: '#FFA64D', opacity: 0.18 },
          ]}
        />

        {/* Subtle warm dust motes drifting inside the pendant light beam */}
        <WeatherParticles2D mode="dust" count={32} width={STAGE_W} height={STAGE_H} />
        <CinemaVignetteOverlay strength={0.5} />
        <SubtleFilmGrainOverlay />
      </Cinema2DCameraRig>
    </AbsoluteFill>
  );
};

/**
 * SHOT 3 (Global f204-268, 2.13s / 64f) — Tight Deadpan Reaction Close-Up
 * Mood: warm_diner_night (heightened rim-light) | Camera: slow_push_in (1.48 -> 1.64, centered on Kai)
 * Eye-lead glance (lookX: -0.2 -> +0.65 at f6-12), skeptical single-brow lift at f12,
 * calm 7-frame deadpan lip-sync at f16-52, rising foreground steam curls.
 */
const Shot3DeadpanCloseUp: React.FC = () => {
  const frame = useCurrentFrame();

  const lookX = interpolate(frame, [6, 12], [-0.2, 0.65], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const lookY = interpolate(frame, [6, 12], [0.22, -0.04], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const eyelidMood = frame >= 12 ? 'skeptical' : 'deadpan';
  const isTalking = frame >= 16 && frame <= 52;

  return (
    <AbsoluteFill>
      <Cinema2DCameraRig
        preset="slow_push_in"
        durationInFrames={64}
        fromX={155}
        toX={170}
        fromY={-110}
        toY={-130}
        fromZoom={1.48}
        toZoom={1.64}
        transformOrigin="36% 58%"
        handheldStrength={0.45}
      >
        <MidnightDinerInterior2D width={STAGE_W} height={STAGE_H}>
          <InkCraft2DCharacterRig
            {...KAI_BASE_PROPS}
            x={345}
            y={1495}
            scale={1.36}
            facing={1}
            view="three_quarter"
            action="talk_gesturing"
            eyelidMood={eyelidMood}
            mouth={frame > 52 ? 'smirk' : 'closed'}
            isTalking={isTalking}
            lookX={lookX}
            lookY={lookY}
            blinkOffsetFrames={90}
            rightHandProp="coffee_cup"
            lightDirection="right"
            rimLightColor="#FFE2A8"
            rimLightOpacity={0.86}
            shadowTint="rgba(26, 14, 18, 0.34)"
            showGroundShadow={false}
          />
        </MidnightDinerInterior2D>

        {/* PLANE 4: Blurred foreground coffee steam curling at lower-right edge */}
        <ParallaxPlane2D depth={1.4} blurPx={2.6}>
          <svg
            viewBox={`0 0 ${STAGE_W} ${STAGE_H}`}
            width="100%"
            height="100%"
            preserveAspectRatio="xMidYMid slice"
          >
            <SteamCurls2D x={700} y={1390} scale={1.75} />
          </svg>
        </ParallaxPlane2D>

        <Lighting2DRig
          mood="warm_diner_night"
          width={STAGE_W}
          height={STAGE_H}
          cones={[
            {
              x: 540,
              y: 650,
              spreadBottom: 720,
              length: 840,
              color: '#FFB25E',
              opacity: 0.64,
            },
          ]}
          pools={[
            { cx: 480, cy: 1360, rx: 340, ry: 78, color: '#FFD08A', opacity: 0.48 },
          ]}
        />

        <WeatherParticles2D mode="dust" count={24} width={STAGE_W} height={STAGE_H} />
        <CinemaVignetteOverlay strength={0.58} />
        <SubtleFilmGrainOverlay />
      </Cinema2DCameraRig>
    </AbsoluteFill>
  );
};

/**
 * Master 10-Second Demo Composition (300 Frames @ 30fps)
 * Non-overlapping <Series.Sequence> cuts to prevent any bleed-through.
 */
export const MidnightDinerDemo: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#09090D' }}>
      <Series>
        <Series.Sequence durationInFrames={96}>
          <Shot1RainyStreet />
        </Series.Sequence>
        <Series.Sequence durationInFrames={108}>
          <Shot2DinerBooth />
        </Series.Sequence>
        <Series.Sequence durationInFrames={64}>
          <Shot3DeadpanCloseUp />
        </Series.Sequence>
        <Series.Sequence durationInFrames={32}>
          <OpaqueLuxuryChapterCard chapterLabel="EPISODE I" title="THE MIDNIGHT DINER" />
        </Series.Sequence>
      </Series>
    </AbsoluteFill>
  );
};
