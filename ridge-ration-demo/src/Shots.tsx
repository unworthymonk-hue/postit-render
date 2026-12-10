import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {KaiRig} from './KaiRig';
import {WardenRig} from './WardenRig';
import {Stage} from './Stage';
import {damped, easeInOut, easeIn, easeOut, hash, seg} from './lib';
import {kaiShot1, kaiShot2, kaiShot3} from './poses';

const KAI_SCALE = 1.25;
const STRIDE_PX = 2 * 180 * Math.sin((26 * Math.PI) / 180) * KAI_SCALE; // px per step
export const TRAVEL_PER_FRAME = (STRIDE_PX * 2) / 24;

/** SHOT 1 (0.0-3.4s): side-tracking pan, walk + eat in the rain. */
export const Shot1: React.FC = () => {
  const f = useCurrentFrame();
  const pose = kaiShot1(f);
  const kaiX = 560 + 70 * seg(f, 0, 102, easeOut);
  const micro = {x: Math.sin(f / 9) * 1.5, y: Math.sin(f / 13) * 1, r: Math.sin(f / 21) * 0.12};
  return (
    <Stage
      bg="bg01_stormy_ridge.svg"
      bgScale={1.45}
      bgY0={1080 - 1080 * 1.45}
      travel={f * TRAVEL_PER_FRAME * 0.6}
      zoom={1.02 + 0.0004 * f}
      shakeX={micro.x}
      shakeY={micro.y}
      rot={micro.r}
      rain
      grass
    >
      <KaiRig pose={pose} x={kaiX} groundY={930} scale={KAI_SCALE} />
    </Stage>
  );
};

/** SHOT 2 (3.4-6.6s): anticipation stop -> eye-led look up -> low-angle tilt -> staff slam. */
export const Shot2: React.FC = () => {
  const f = useCurrentFrame();
  const pose = kaiShot2(f);
  const kaiX = 520 + 30 * seg(f, 0, 10, easeOut);

  const IMPACT = 52;
  const lift = -150 * seg(f, 28, 47, easeOut);
  const slam = seg(f, 47, IMPACT, easeIn);
  const rebound = f >= IMPACT ? damped(f - IMPACT, -10, 0.45, 1.9) : 0;
  const staffLift = f < 47 ? lift : -150 * (1 - slam) + rebound;

  const tilt = 200 * seg(f, 24, 62, easeInOut);
  const t = f - IMPACT;
  const shakeX = damped(t, 14, 0.35, 2.1);
  const shakeY = damped(t, 10, 0.35, 1.6);
  const drift = {x: Math.sin(f / 8) * 2, y: Math.sin(f / 11) * 1.4};

  // splash particles at impact (deterministic)
  const splash = t >= 0 && t < 16 ? t : -1;

  return (
    <Stage
      bg="bg01_stormy_ridge.svg"
      bgScale={1.45}
      bgY0={1080 - 1080 * 1.45}
      travel={102 * TRAVEL_PER_FRAME * 0.6 + f * 2}
      tilt={tilt}
      zoom={1.03}
      shakeX={shakeX + drift.x}
      shakeY={shakeY + drift.y}
      rain
      grass
    >
      <WardenRig
        x={1330}
        groundY={930}
        scale={1.4}
        staffLift={staffLift}
        breathe={Math.sin(f / 22) * 3}
        sway={Math.sin(f / 30) * 0.3 + (f >= IMPACT ? damped(t, 0.8, 0.3, 1.5) : 0)}
      />
      {splash >= 0 && (
        <g>
          {Array.from({length: 14}, (_, i) => {
            const a = -Math.PI * (0.1 + hash(i) * 0.8);
            const v = 5 + hash(i + 20) * 9;
            const px = 1330 + 90 + Math.cos(a) * v * splash * 1.6;
            const py = 930 + Math.sin(a) * v * splash + 0.45 * splash * splash;
            return (
              <circle
                key={i}
                cx={px}
                cy={py}
                r={3 + hash(i + 40) * 4}
                fill="#a58a63"
                stroke="#2a1f13"
                strokeWidth={1.2}
                opacity={1 - splash / 16}
              />
            );
          })}
          <ellipse cx={1330 + 90} cy={934} rx={20 + splash * 9} ry={4 + splash * 1.2} fill="none" stroke="#cfe0ea" strokeWidth={2} opacity={1 - splash / 16} />
        </g>
      )}
      <KaiRig pose={pose} x={kaiX} groundY={930} scale={KAI_SCALE} />
    </Stage>
  );
};

/** SHOT 3 (6.6-10.0s): twilight two-shot, rack focus, spoken line, coin gesture, amber rim light. */
export const Shot3: React.FC = () => {
  const f = useCurrentFrame();
  const pose = kaiShot3(f);
  const push = 1 + 0.07 * seg(f, 0, 102, easeInOut);
  const rack = 7 * seg(f, 0, 24, easeInOut);
  const rim = seg(f, 6, 40, easeOut) * 0.95;
  return (
    <Stage
      bg="bg02_bridge_approach.svg"
      bgScale={1.15}
      bgX0={-80}
      bgY0={-110}
      travel={f * 0.6}
      zoom={push}
      shakeX={Math.sin(f / 10) * 2.4}
      shakeY={Math.sin(f / 14) * 1.6}
      rot={Math.sin(f / 24) * 0.2}
      bgBlur={rack}
      mist
      warm={0.2 + 0.35 * seg(f, 4, 40)}
    >
      <g style={{filter: `blur(${rack * 0.75}px)`}}>
        <WardenRig
          x={1560}
          groundY={1440}
          scale={1.8}
          staffLift={0}
          breathe={Math.sin(f / 22) * 3}
          sway={Math.sin(f / 30) * 0.3}
        />
      </g>
      <KaiRig pose={pose} x={600} groundY={1200} scale={1.6} rim={rim} />
    </Stage>
  );
};

/** Dark foreground stone sweeping across the frame to bridge shot 2 -> shot 3. */
export const StoneWipe: React.FC = () => {
  const f = useCurrentFrame();
  const x0 = -2300 + 4600 * (f / 20);
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
        <path
          transform={`translate(${x0},0)`}
          d="M0 0 L2300 0 L2300 1080 L0 1080 Q-120 900 -40 700 Q-160 500 -60 300 Q-140 140 0 0Z"
          fill="#0a0c10"
          stroke="#2b3342"
          strokeWidth={6}
        />
        <path
          transform={`translate(${x0},0)`}
          d="M-30 200 Q60 120 140 170 M-40 640 Q50 580 120 620"
          stroke="#4b5870"
          strokeWidth={4}
          fill="none"
          opacity={0.6}
        />
      </svg>
    </AbsoluteFill>
  );
};

const LINES: {a: number; b: number; text: string}[] = [
  {a: 6, b: 100, text: 'Narrator: "Most travelers dropped their packs before the ridge."'},
  {a: 108, b: 196, text: 'Narrator: "Nobody wanted to meet what guarded the bridge."'},
  {a: 210, b: 276, text: 'Kai: "Good thing I\u2019m not turning back."'},
];

/** Placeholder captions (stand-in for the real voiceover). Remove when voiceover is supplied. */
export const Captions: React.FC = () => {
  const f = useCurrentFrame();
  const line = LINES.find((l) => f >= l.a && f < l.b);
  if (!line) return null;
  const o = Math.min(seg(f, line.a, line.a + 5), 1 - seg(f, line.b - 5, line.b));
  return (
    <AbsoluteFill style={{justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 54}}>
      <div
        style={{
          fontFamily: 'Georgia, serif',
          fontSize: 38,
          color: '#fff6e0',
          background: 'rgba(8,10,14,0.55)',
          padding: '10px 26px',
          borderRadius: 10,
          opacity: o,
        }}
      >
        {line.text}
      </div>
    </AbsoluteFill>
  );
};
