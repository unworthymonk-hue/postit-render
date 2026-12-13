import React from 'react';
import { AbsoluteFill, Series, interpolate, useCurrentFrame } from 'remotion';
import {
  Cinema2DCameraRig,
  FastForegroundWipe2D,
} from '../studio/2d-camera/Cinema2DCameraRig';
import {
  RainyAlleyStreet2D,
  MidnightDinerInterior2D,
} from '../studio/2d-world/Detailed2DWorldKit';
import { InkCraft2DCharacterRig } from '../studio/2d-characters/InkCraft2DCharacterRig';
import {
  BloomHalo2D,
  CinemaPostGrade2D,
} from '../studio/2d-lighting/Lighting2DRig';
import {
  WeatherParticles2D,
  SteamCurls2D,
  CinemaSubtitle2D,
  OpaqueLuxuryChapterCard,
} from '../studio/2d-atmosphere/Atmosphere2DVfx';
import { KAI_BASE, TALL_MAN_BASE } from '../characters/cast';

/**
 * SHOT 1 (f0-96, 3.2s): Deep 1-Point Perspective Rainy Alley & Diner
 * World-space streetlamp SoftVolumetricBeam2D + wet asphalt reflections + Kai walking with coffee cup
 * while The Tall Man watches from the misty right sidewalk under a red lantern glow.
 */
const Shot1RainyAlley: React.FC = () => {
  const frame = useCurrentFrame();

  const kaiX = interpolate(frame, [0, 95], [275, 420], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const kaiY = interpolate(frame, [0, 95], [1485, 1615], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const kaiScale = interpolate(frame, [0, 95], [0.98, 1.24], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#070913', overflow: 'hidden' }}>
      <Cinema2DCameraRig
        preset="tracking_follow"
        durationInFrames={96}
        fromZoom={1.0}
        toZoom={1.08}
        fromX={20}
        toX={-25}
        transformOrigin="46% 68%"
      >
        <RainyAlleyStreet2D width={1080} height={1920}>
          {/* World-space red lantern halo behind The Tall Man */}
          <BloomHalo2D
            cx={830}
            cy={1060}
            radius={85}
            color="#FF4048"
            intensity={0.78}
            flicker={true}
          />

          {/* The Tall Man watching from misty mid-distance */}
          <InkCraft2DCharacterRig
            {...TALL_MAN_BASE}
            x={790}
            y={1325}
            scale={0.62}
            facing={-1}
            view="three_quarter"
            action="idle_alive"
            eyelidMood="angry_v"
            mouth="frown"
            lookX={-0.65}
            lightDirection="right"
            ambientLightTint="#3B2430"
            ambientLightOpacity={0.26}
            rimLightColor="#FF5A5A"
            rimLightOpacity={0.85}
            showGroundShadow={true}
            hideLegsWhenSeated={false}
          />

          {/* Kai walking calmly toward foreground holding coffee cup */}
          <InkCraft2DCharacterRig
            {...KAI_BASE}
            x={kaiX}
            y={kaiY}
            scale={kaiScale}
            facing={1}
            view="three_quarter"
            action="walk_and_hold"
            rightHandProp="coffee_cup"
            eyelidMood="deadpan"
            mouth="closed"
            lookX={0.22}
            lightDirection="left"
            ambientLightTint="#3B5B8C"
            ambientLightOpacity={0.18}
            rimLightColor="#FFD89B"
            rimLightOpacity={0.84}
            showGroundShadow={true}
            hideLegsWhenSeated={false}
          />
        </RainyAlleyStreet2D>
      </Cinema2DCameraRig>

      <WeatherParticles2D
        mode="rain"
        count={68}
        width={1080}
        height={1920}
        groundY={1540}
      />
      <CinemaPostGrade2D mood="rainy_street_noir" />
      <FastForegroundWipe2D
        startFrame={89}
        durationFrames={7}
        direction="left"
        color="#0A0A12"
      />
    </AbsoluteFill>
  );
};

/**
 * SHOT 2 (f96-204, 3.6s): Ultra-Detailed Midnight Diner Booth
 * Clean seated blocking (hideLegsWhenSeated={true}):
 * Tall Man leans forward and slams table at local f52 (camera impactFrames={[52]});
 * Kai calmly sips coffee deadpan with zero flinch.
 */
const Shot2DinerBooth: React.FC = () => {
  const frame = useCurrentFrame();

  return (
    <AbsoluteFill style={{ backgroundColor: '#120D14', overflow: 'hidden' }}>
      <Cinema2DCameraRig
        preset="dialogue_drift"
        durationInFrames={108}
        fromZoom={1.0}
        toZoom={1.08}
        impactFrames={[52]}
        impactStrength={15}
        transformOrigin="50% 62%"
      >
        <MidnightDinerInterior2D
          width={1080}
          height={1920}
          foregroundTableOverlay={
            <SteamCurls2D x={398} y={1315} scale={1.15} />
          }
        >
          {/* Kai seated relaxed in left booth — zero flinch */}
          <InkCraft2DCharacterRig
            {...KAI_BASE}
            x={290}
            y={1460}
            scale={1.38}
            facing={1}
            view="three_quarter"
            action={frame >= 24 ? 'sip_drink' : 'sit_relaxed'}
            actionStartFrame={24}
            rightHandProp="coffee_cup"
            eyelidMood="deadpan"
            mouth={frame >= 30 && frame <= 78 ? 'sip_o' : 'closed'}
            lookX={0.55}
            lightDirection="top"
            ambientLightTint="#6B4226"
            ambientLightOpacity={0.18}
            rimLightColor="#FFD89B"
            rimLightOpacity={0.82}
            hideLegsWhenSeated={true}
            showGroundShadow={false}
          />

          {/* Tall Man leaning in and slamming table at f52 */}
          <InkCraft2DCharacterRig
            {...TALL_MAN_BASE}
            x={790}
            y={1445}
            scale={1.32}
            facing={-1}
            view="three_quarter"
            action={frame >= 40 ? 'slam_table' : 'lean_forward'}
            actionStartFrame={40}
            eyelidMood="angry_v"
            mouth={frame >= 52 ? 'wide_yell' : 'teeth_grit'}
            isTalking={frame >= 8 && frame <= 96}
            lookX={-0.72}
            lightDirection="top"
            ambientLightTint="#6B4226"
            ambientLightOpacity={0.2}
            rimLightColor="#FFB86C"
            rimLightOpacity={0.85}
            hideLegsWhenSeated={true}
            showGroundShadow={false}
          />
        </MidnightDinerInterior2D>
      </Cinema2DCameraRig>

      <WeatherParticles2D mode="dust" count={28} width={1080} height={1920} />

      {frame >= 14 && frame <= 98 && (
        <CinemaSubtitle2D
          bottomPx={235}
          words={[
            { text: 'YOU' },
            { text: 'OWE' },
            { text: 'ME' },
            { text: 'ANSWERS,', highlight: 'red' },
            { text: 'KID.' },
          ]}
        />
      )}

      <CinemaPostGrade2D mood="warm_diner_night" />
    </AbsoluteFill>
  );
};

/**
 * SHOT 3 (f204-268, 2.13s): Shallow-DOF Tight Deadpan Close-Up
 * Background blurred via bgBlurPx={3.5}; world-space pendant bloom stays 100% locked above!
 * Eye-lead glance (-0.15 -> +0.65 at f6) -> cocked skeptical brow (f12) -> 7-frame lip-sync (f18+).
 */
const Shot3DeadpanCloseUp: React.FC = () => {
  const frame = useCurrentFrame();

  const lookX = interpolate(frame, [6, 12], [-0.15, 0.65], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#120D14', overflow: 'hidden' }}>
      <Cinema2DCameraRig
        preset="slow_push_in"
        durationInFrames={64}
        fromZoom={1.58}
        toZoom={1.74}
        transformOrigin="34% 62%"
      >
        <MidnightDinerInterior2D
          width={1080}
          height={1920}
          bgBlurPx={3.5}
          foregroundTableOverlay={
            <SteamCurls2D x={398} y={1315} scale={1.25} />
          }
        >
          <InkCraft2DCharacterRig
            {...KAI_BASE}
            x={360}
            y={1470}
            scale={1.42}
            facing={1}
            view="three_quarter"
            action="sit_relaxed"
            rightHandProp="coffee_cup"
            eyelidMood={frame >= 12 ? 'skeptical' : 'deadpan'}
            mouth="smirk"
            isTalking={frame >= 18 && frame <= 58}
            lookX={lookX}
            lightDirection="top"
            ambientLightTint="#6B4226"
            ambientLightOpacity={0.18}
            rimLightColor="#FFD89B"
            rimLightOpacity={0.86}
            hideLegsWhenSeated={true}
            showGroundShadow={false}
          />
        </MidnightDinerInterior2D>
      </Cinema2DCameraRig>

      {frame >= 18 && frame <= 60 && (
        <CinemaSubtitle2D
          bottomPx={235}
          words={[
            { text: 'REFILLS' },
            { text: 'ARE' },
            { text: 'FREE', highlight: 'gold' },
            { text: 'AFTER' },
            { text: 'MIDNIGHT.' },
          ]}
        />
      )}

      <CinemaPostGrade2D mood="warm_diner_night" />
    </AbsoluteFill>
  );
};

/**
 * MODE A: 10-Second Post-Installation Demo (The Midnight Diner v2)
 * Total: 300 frames @ 30fps (10.0s) — 1080x1920 Vertical Cinema Master
 */
export const Demo10s: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: '#070913' }}>
      <Series>
        <Series.Sequence durationInFrames={96}>
          <Shot1RainyAlley />
        </Series.Sequence>
        <Series.Sequence durationInFrames={108}>
          <Shot2DinerBooth />
        </Series.Sequence>
        <Series.Sequence durationInFrames={64}>
          <Shot3DeadpanCloseUp />
        </Series.Sequence>
        <Series.Sequence durationInFrames={32}>
          <OpaqueLuxuryChapterCard
            chapterLabel="EPISODE I"
            title="THE MIDNIGHT DINER"
          />
        </Series.Sequence>
      </Series>
    </AbsoluteFill>
  );
};
