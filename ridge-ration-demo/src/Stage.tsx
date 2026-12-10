import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {hash} from './lib';

export interface StageProps {
  bg: string;
  bgScale: number;
  bgX0?: number;
  bgY0?: number;
  travel?: number; // horizontal camera travel in px (drives parallax)
  tilt?: number; // vertical camera tilt in px (scene shifts down when tilting up)
  zoom?: number;
  rot?: number;
  shakeX?: number;
  shakeY?: number;
  bgBlur?: number;
  charBlur?: number;
  rain?: boolean;
  grass?: boolean;
  mist?: boolean;
  warm?: number;
  children: React.ReactNode;
}

const Rain: React.FC = () => {
  const f = useCurrentFrame();
  const drops = Array.from({length: 110}, (_, i) => {
    const x = hash(i) * 2300 - 200;
    const speed = 36 + hash(i + 7) * 20;
    const y = ((hash(i + 99) * 1300 + f * speed) % 1300) - 120;
    const len = 34 + hash(i + 3) * 34;
    return (
      <line
        key={i}
        x1={x}
        y1={y}
        x2={x - len * 0.25}
        y2={y + len}
        stroke="#cfe0ea"
        strokeWidth={1.6 + hash(i + 5)}
        opacity={0.28 + hash(i + 11) * 0.3}
        strokeLinecap="round"
      />
    );
  });
  return (
    <svg width={1920} height={1080} style={{position: 'absolute', inset: 0}}>
      {drops}
    </svg>
  );
};

const GrassBlades: React.FC<{offset: number; tilt: number}> = ({offset, tilt}) => {
  const f = useCurrentFrame();
  const wrap = 2100;
  const x0 = -(((offset % wrap) + wrap) % wrap);
  const tufts = (dx: number) =>
    Array.from({length: 16}, (_, i) => {
      const bx = dx + i * 140 + hash(i + 40) * 70;
      const h = 120 + hash(i + 50) * 170;
      const sway = Math.sin(f / 16 + i) * 10 + 14;
      const w = 22 + hash(i + 60) * 18;
      return (
        <path
          key={`${dx}-${i}`}
          d={`M${bx} 1100 Q${bx + sway * 0.4} ${1100 - h * 0.6} ${bx + sway + 26} ${1100 - h} Q${bx + sway * 0.5 + w} ${1100 - h * 0.5} ${bx + w} 1100Z`}
          fill={i % 3 === 0 ? '#6e9a42' : '#3f6428'}
          stroke="#0b1308"
          strokeWidth={2}
        />
      );
    });
  return (
    <svg
      width={1920}
      height={1080}
      style={{position: 'absolute', inset: 0, filter: 'blur(3.5px)', transform: `translateY(${tilt}px)`}}
    >
      {tufts(x0)}
      {tufts(x0 + wrap)}
    </svg>
  );
};

export const Stage: React.FC<StageProps> = ({
  bg,
  bgScale,
  bgX0 = 0,
  bgY0 = 0,
  travel = 0,
  tilt = 0,
  zoom = 1,
  rot = 0,
  shakeX = 0,
  shakeY = 0,
  bgBlur = 0,
  charBlur = 0,
  rain = false,
  grass = false,
  mist = false,
  warm = 0,
  children,
}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: '#10151a', overflow: 'hidden'}}>
      <AbsoluteFill
        style={{
          transformOrigin: '50% 50%',
          transform: `translate(${shakeX}px,${shakeY}px) rotate(${rot}deg) scale(${zoom})`,
        }}
      >
        {/* Layer 0/1: standalone background plate (0.65x parallax) */}
        <Img
          src={staticFile(bg)}
          style={{
            position: 'absolute',
            left: bgX0 - travel * 0.65,
            top: bgY0 + tilt * 0.65,
            width: 1920 * bgScale,
            height: 1080 * bgScale,
            filter: bgBlur > 0 ? `blur(${bgBlur}px)` : undefined,
          }}
        />
        {mist && (
          <svg width={1920} height={1080} style={{position: 'absolute', inset: 0, opacity: 0.35}}>
            {[0, 1, 2, 3].map((i) => (
              <ellipse
                key={i}
                cx={(((i * 640 + f * (1.2 + i * 0.4)) % 2600) - 300)}
                cy={760 + i * 70}
                rx={520}
                ry={50}
                fill="#b8c9e2"
                opacity={0.5}
              />
            ))}
          </svg>
        )}
        {/* Layer 2: rigged characters (1.0x) */}
        <svg
          width={1920}
          height={1080}
          style={{position: 'absolute', inset: 0, overflow: 'visible', filter: charBlur > 0 ? `blur(${charBlur}px)` : undefined}}
        >
          <g transform={`translate(0,${tilt})`}>{children}</g>
        </svg>
        {/* Layer 3: foreground occluders + weather (1.25x) */}
        {grass && <GrassBlades offset={travel * 1.25} tilt={tilt * 1.25} />}
        {rain && <Rain />}
      </AbsoluteFill>
      {warm > 0 && (
        <AbsoluteFill
          style={{
            background:
              'radial-gradient(ellipse at 82% 52%, rgba(255,190,100,0.75) 0%, rgba(255,160,70,0.0) 55%)',
            mixBlendMode: 'screen',
            opacity: warm,
          }}
        />
      )}
      <AbsoluteFill
        style={{background: 'radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)'}}
      />
    </AbsoluteFill>
  );
};
