import React from 'react';
import { AbsoluteFill, Series, interpolate, useCurrentFrame } from 'remotion';
import { Cinema2DCameraRig, FastForegroundWipe2D } from './studio/2d-camera/Cinema2DCameraRig';
import { InkCraft2DCharacterRig } from './studio/2d-characters/InkCraft2DCharacterRig';
import { RainyNightStreet2D, MidnightDinerInterior2D } from './studio/2d-world/Detailed2DWorldKit';
import { Lighting2DRig, PracticalCone2D, FloorLightPool2D } from './studio/2d-lighting/Lighting2DRig';
import {
  WeatherParticles2D,
  SteamCurls2D,
  CinemaVignetteOverlay,
  OpaqueLuxuryChapterCard,
} from './studio/2d-atmosphere/Atmosphere2DVfx';

// Mode A: The Midnight Diner (300 frames @ 30fps, 1080x1920)
const W = 1080;
const H = 1920;
const clamp = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };

const KAI = {
  archetype: 'youth' as const,
  skinColor: '#D9A88A',
  hairColor: '#1E1B24',
  jacketColor: '#23314A',
  pantsColor: '#1A1F2B',
  eyeColor: '#2B211B',
  hasBeanie: true,
  beanieColor: '#1D2434',
  beanieStripeColor: '#E8B84B',
  hasHoodieStrings: true,
};

const TALL_MAN = {
  archetype: 'brute' as const,
  skinColor: '#B8C2C8',
  hairColor: '#16181F',
  jacketColor: '#243026',
  pantsColor: '#1C1917',
  eyeColor: '#E6B84C',
  hasShearlingCollar: true,
};

const streetCones: PracticalCone2D[] = [
  { x: 367, y: 430, spreadBottom: 380, length: 1150, color: '#FFB35C', opacity: 0.55, flicker: true },
  { x: 650, y: 700, spreadBottom: 160, length: 520, color: '#FF5A6E', opacity: 0.22 },
];
const streetPools: FloorLightPool2D[] = [
  { cx: 367, cy: 1520, rx: 300, ry: 80, color: '#FFB35C', opacity: 0.55 },
];
const dinerCones: PracticalCone2D[] = [
  { x: 540, y: 690, spreadBottom: 430, length: 1050, color: '#FFA64D', opacity: 0.6 },
];
const dinerPools: FloorLightPool2D[] = [
  { cx: 540, cy: 1340, rx: 360, ry: 110, color: '#FFA64D', opacity: 0.5 },
];

// Shot 1 · f0–96 · rainy street, tracking walk, wipe at f89–96
const Shot1: React.FC = () => {
  const frame = useCurrentFrame();
  const kaiX = interpolate(frame, [0, 96], [860, 330], clamp);
  return (
    <Cinema2DCameraRig
      preset="tracking_follow"
      durationInFrames={96}
      fromX={40}
      toX={-35}
      fromZoom={1.0}
      toZoom={1.06}
    >
      <RainyNightStreet2D width={W} height={H}>
        <WeatherParticles2D mode="rain" groundY={1560} />
        <InkCraft2DCharacterRig
          {...TALL_MAN}
          x={840}
          y={1260}
          scale={0.92}
          facing={-1}
          view="profile"
          action="idle_alive"
          eyelidMood="deadpan"
          blinkOffsetFrames={37}
          lookX={-0.4}
          rimLightColor="#7CCBFF"
          lightDirection="left"
        />
        <InkCraft2DCharacterRig
          {...KAI}
          x={kaiX}
          y={1560}
          scale={1.05}
          facing={-1}
          view="three_quarter"
          action="walk_and_hold"
          rightHandProp="coffee_cup"
          eyelidMood="deadpan"
          rimLightColor="#FFD89B"
          lightDirection="top"
        />
        <Lighting2DRig mood="rainy_street_noir" cones={streetCones} pools={streetPools} />
      </RainyNightStreet2D>
      <FastForegroundWipe2D startFrame={89} durationFrames={7} direction="right" color="#07080C" />
    </Cinema2DCameraRig>
  );
};

// Shot 2 · f96–204 · diner booth confrontation, slam impact at local f52 (= global f148)
const Shot2: React.FC = () => {
  const frame = useCurrentFrame();
  const kaiSipping = frame >= 20 && frame <= 65;
  const tallSlam = frame >= 52 && frame < 90;
  const tallAction = frame < 52 ? 'lean_forward' : tallSlam ? 'slam_table' : 'talk_gesturing';
  const tallActionStart = frame < 52 ? 0 : tallSlam ? 52 : 90;
  return (
    <Cinema2DCameraRig
      preset="dialogue_drift"
      durationInFrames={108}
      fromZoom={1.0}
      toZoom={1.09}
      impactFrames={[52]}
    >
      <MidnightDinerInterior2D width={W} height={H}>
        <SteamCurls2D x={470} y={1290} scale={0.8} />
        <InkCraft2DCharacterRig
          {...TALL_MAN}
          x={790}
          y={1300}
          scale={0.95}
          facing={-1}
          view="three_quarter"
          action={tallAction}
          actionStartFrame={tallActionStart}
          eyelidMood="angry_v"
          isTalking={frame < 100}
          lookX={-0.5}
          rimLightColor="#FFD79A"
          lightDirection="top"
        />
        <InkCraft2DCharacterRig
          {...KAI}
          x={250}
          y={1640}
          scale={1.12}
          facing={1}
          view="three_quarter"
          action={kaiSipping ? 'sip_drink' : 'sit_relaxed'}
          actionStartFrame={kaiSipping ? 20 : 0}
          eyelidMood="deadpan"
          rightHandProp="coffee_cup"
          rimLightColor="#FFD79A"
          lightDirection="top"
        />
        <Lighting2DRig mood="warm_diner_night" cones={dinerCones} pools={dinerPools} />
        <WeatherParticles2D mode="dust" count={40} />
      </MidnightDinerInterior2D>
    </Cinema2DCameraRig>
  );
};

// Shot 3 · f204–268 · tight deadpan reaction on Kai, eye-lead glance then skeptical brow
const Shot3: React.FC = () => {
  const frame = useCurrentFrame();
  const glance = interpolate(frame, [0, 6], [-0.2, 0.65], clamp);
  const talking = frame >= 16 && frame <= 52;
  return (
    <Cinema2DCameraRig
      preset="slow_push_in"
      durationInFrames={64}
      fromZoom={1.48}
      toZoom={1.64}
      transformOrigin="23% 68%"
    >
      <MidnightDinerInterior2D width={W} height={H}>
        <SteamCurls2D x={470} y={1290} scale={0.8} />
        <InkCraft2DCharacterRig
          {...KAI}
          x={250}
          y={1640}
          scale={1.12}
          facing={1}
          view="three_quarter"
          action="talk_gesturing"
          isTalking={talking}
          eyelidMood={frame < 12 ? 'deadpan' : 'skeptical'}
          lookX={glance}
          rightHandProp="coffee_cup"
          rimLightColor="#FFD79A"
          lightDirection="top"
        />
        <Lighting2DRig mood="warm_diner_night" cones={dinerCones} pools={dinerPools} />
      </MidnightDinerInterior2D>
    </Cinema2DCameraRig>
  );
};

export const Demo10s: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#0A0B10' }}>
    <Series>
      <Series.Sequence durationInFrames={96}>
        <Shot1 />
      </Series.Sequence>
      <Series.Sequence durationInFrames={108}>
        <Shot2 />
      </Series.Sequence>
      <Series.Sequence durationInFrames={64}>
        <Shot3 />
      </Series.Sequence>
      <Series.Sequence durationInFrames={32}>
        <OpaqueLuxuryChapterCard chapterLabel="EPISODE I" title="THE MIDNIGHT DINER" />
      </Series.Sequence>
    </Series>
    <CinemaVignetteOverlay strength={0.5} />
  </AbsoluteFill>
);
