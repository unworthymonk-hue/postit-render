import React from 'react';
import { useCurrentFrame, interpolate, Easing } from 'remotion';

export const WeatherParticles2D: React.FC<{
  mode: 'rain' | 'dust' | 'snow';
  count?: number;
  width?: number;
  height?: number;
  groundY?: number;
}> = ({ mode, count = 65, width = 1080, height = 1920, groundY = 1480 }) => {
  const frame = useCurrentFrame();

  return (
    <svg
      viewBox={`0 0 ${width} ${height}`}
      width="100%"
      height="100%"
      preserveAspectRatio="xMidYMid slice"
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 55 }}
    >
      {Array.from({ length: count }).map((_, i) => {
        const seedX = ((i * 197.3) % 1000) / 1000;
        const seedY = ((i * 353.7) % 1000) / 1000;
        const speed = 0.75 + ((i * 73) % 100) / 160;

        if (mode === 'rain') {
          const y = ((seedY * height + frame * 36 * speed) % (height + 160)) - 80;
          const x = ((seedX * width - frame * 5.5 * speed) % width + width) % width;
          const len = 34 + (i % 24);
          return (
            <line
              key={i}
              x1={x}
              y1={y}
              x2={x - len * 0.16}
              y2={y + len}
              stroke="#B8D4F2"
              strokeWidth={1.6}
              strokeLinecap="round"
              opacity={0.34}
            />
          );
        }

        if (mode === 'dust') {
          const x = seedX * width + Math.sin(frame * 0.03 + i) * 28;
          const y = ((seedY * height - frame * 0.65 * speed) % height + height) % height;
          const r = 1.6 + (i % 3) * 0.9;
          return <circle key={i} cx={x} cy={y} r={r} fill="#FFE2A8" opacity={0.28 + Math.sin(frame * 0.08 + i) * 0.14} />;
        }

        const sx = (seedX * width + Math.sin(frame * 0.05 + i) * 24 + width) % width;
        const sy = (seedY * height + frame * 3.8 * speed) % height;
        return <circle key={i} cx={sx} cy={sy} r={2.2 + (i % 3)} fill="#EBF3FF" opacity={0.62} />;
      })}

      {/* Puddle splash ripples on rain shots */}
      {mode === 'rain' &&
        Array.from({ length: 12 }).map((_, i) => {
          const cycle = (frame + i * 7) % 20;
          const p = cycle / 20;
          const rx = 5 + p * 26;
          const ry = 2 + p * 7;
          const cx = 80 + ((i * 183) % (width - 160));
          const cy = groundY + ((i * 67) % 240);
          return (
            <ellipse
              key={`rip-${i}`}
              cx={cx}
              cy={cy}
              rx={rx}
              ry={ry}
              fill="none"
              stroke="#C4DEF8"
              strokeWidth={1.4}
              opacity={(1 - p) * 0.4}
            />
          );
        })}
    </svg>
  );
};

export const SteamCurls2D: React.FC<{ x: number; y: number; scale?: number }> = ({ x, y, scale = 1 }) => {
  const frame = useCurrentFrame();
  return (
    <g transform={`translate(${x}, ${y}) scale(${scale})`} opacity={0.38}>
      {[0, 1, 2].map((i) => {
        const drift = ((frame * 1.4 + i * 24) % 72) / 72;
        const dy = -drift * 95;
        const dx = Math.sin(drift * 6 + i) * 10;
        return (
          <path
            key={i}
            d={`M ${dx + (i - 1) * 12} ${dy} Q ${dx - 10} ${dy - 20} ${dx + 6} ${dy - 42}`}
            fill="none"
            stroke="#F5EFE6"
            strokeWidth={3.5}
            strokeLinecap="round"
            opacity={Math.sin(drift * Math.PI)}
          />
        );
      })}
    </g>
  );
};

export const CinemaVignetteOverlay: React.FC<{ strength?: number }> = ({ strength = 0.52 }) => (
  <div
    style={{
      position: 'absolute',
      inset: 0,
      pointerEvents: 'none',
      zIndex: 65,
      background: `radial-gradient(circle at 50% 48%, transparent 52%, rgba(6, 5, 12, ${strength}) 100%)`,
    }}
  />
);

export const OpaqueLuxuryChapterCard: React.FC<{
  chapterLabel: string;
  title: string;
}> = ({ chapterLabel, title }) => {
  const frame = useCurrentFrame();
  const opacity = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' });
  const ruleW = interpolate(frame, [4, 20], [0, 260], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: 'radial-gradient(circle at 50% 45%, #17151E 0%, #09090D 100%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        zIndex: 100,
        opacity,
      }}
    >
      <div
        style={{
          width: 14,
          height: 14,
          backgroundColor: '#E0B864',
          transform: 'rotate(45deg)',
          marginBottom: 22,
          boxShadow: '0 0 18px rgba(224, 184, 100, 0.45)',
        }}
      />
      <div
        style={{
          color: '#E0B864',
          fontFamily: 'Georgia, serif',
          fontSize: 22,
          letterSpacing: 10,
          textTransform: 'uppercase',
          marginBottom: 14,
        }}
      >
        {chapterLabel}
      </div>
      <div
        style={{
          color: '#F5F0E6',
          fontFamily: 'Georgia, serif',
          fontSize: 56,
          fontWeight: 700,
          letterSpacing: 4,
          textAlign: 'center',
          padding: '0 40px',
        }}
      >
        {title}
      </div>
      <div
        style={{
          width: ruleW,
          height: 2,
          backgroundColor: '#E0B864',
          marginTop: 26,
          opacity: 0.85,
        }}
      />
    </div>
  );
};
