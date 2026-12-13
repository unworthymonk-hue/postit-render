import React from 'react';
import { useCurrentFrame, interpolate, Easing } from 'remotion';

export const WeatherParticles2D: React.FC<{
  mode: 'rain' | 'dust' | 'snow';
  count?: number;
  width?: number;
  height?: number;
  groundY?: number;
}> = ({ mode, count = 75, width = 1080, height = 1920, groundY = 1480 }) => {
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
          const y = ((seedY * height + frame * 38 * speed) % (height + 160)) - 80;
          const x = ((seedX * width - frame * 5.8 * speed) % width + width) % width;
          const len = 36 + (i % 28);
          return (
            <line
              key={i}
              x1={x}
              y1={y}
              x2={x - len * 0.16}
              y2={y + len}
              stroke="#C4DDF7"
              strokeWidth={i % 4 === 0 ? 2.1 : 1.4}
              strokeLinecap="round"
              opacity={i % 4 === 0 ? 0.42 : 0.28}
            />
          );
        }

        if (mode === 'dust') {
          const x = seedX * width + Math.sin(frame * 0.03 + i) * 28;
          const y = ((seedY * height - frame * 0.65 * speed) % height + height) % height;
          const r = 1.5 + (i % 3) * 0.9;
          return <circle key={i} cx={x} cy={y} r={r} fill="#FFE2A8" opacity={0.26 + Math.sin(frame * 0.08 + i) * 0.15} />;
        }

        const sx = (seedX * width + Math.sin(frame * 0.05 + i) * 24 + width) % width;
        const sy = (seedY * height + frame * 3.8 * speed) % height;
        return <circle key={i} cx={sx} cy={sy} r={2.2 + (i % 3)} fill="#EBF3FF" opacity={0.62} />;
      })}

      {mode === 'rain' &&
        Array.from({ length: 14 }).map((_, i) => {
          const cycle = (frame + i * 7) % 20;
          const p = cycle / 20;
          const rx = 5 + p * 28;
          const ry = 2 + p * 7.5;
          const cx = 80 + ((i * 183) % (width - 160));
          const cy = groundY + ((i * 67) % 260);
          return (
            <ellipse
              key={`rip-${i}`}
              cx={cx}
              cy={cy}
              rx={rx}
              ry={ry}
              fill="none"
              stroke="#CBE3FA"
              strokeWidth={1.5}
              opacity={(1 - p) * 0.44}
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

/**
 * Clean Viral Outlined Cinema Subtitles (ZERO ugly grey boxes!)
 */
export const CinemaSubtitle2D: React.FC<{
  words: Array<{ text: string; highlight?: 'red' | 'gold' }>;
  bottomPx?: number;
}> = ({ words, bottomPx = 220 }) => (
  <div
    style={{
      position: 'absolute',
      left: 56,
      right: 56,
      bottom: bottomPx,
      display: 'flex',
      flexWrap: 'wrap',
      justifyContent: 'center',
      gap: '0 14px',
      zIndex: 82,
      pointerEvents: 'none',
    }}
  >
    {words.map((w, i) => (
      <span
        key={i}
        style={{
          fontFamily: 'Impact, "Arial Black", sans-serif',
          fontSize: 54,
          lineHeight: 1.15,
          letterSpacing: 0.6,
          color: w.highlight === 'red' ? '#FF4D57' : w.highlight === 'gold' ? '#FFD166' : '#FFFFFF',
          WebkitTextStroke: '3.2px #0D0B12',
          textShadow: '0 6px 14px rgba(0, 0, 0, 0.78)',
        }}
      >
        {w.text}
      </span>
    ))}
  </div>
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
      <div style={{ width: ruleW, height: 2, backgroundColor: '#E0B864', marginTop: 26, opacity: 0.85 }} />
    </div>
  );
};
