import React, { useId } from 'react';
import { useCurrentFrame } from 'remotion';
import { ParallaxPlane2D } from '../2d-camera/Cinema2DCameraRig';

const INK_BG = '#14111A';
const INK_DETAIL = '#241F2E';

/**
 * Reusable Perspective Checkered Floor (converging toward vanishing point vpX, vpY)
 */
export const PerspectiveCheckeredFloor2D: React.FC<{
  width: number;
  horizonY: number;
  bottomY: number;
  vpX?: number;
  cols?: number;
  rows?: number;
  colorA?: string;
  colorB?: string;
}> = ({
  width,
  horizonY,
  bottomY,
  vpX = width * 0.5,
  cols = 10,
  rows = 7,
  colorA = '#252229',
  colorB = '#7A7269',
}) => {
  const tiles: React.ReactNode[] = [];
  const totalH = bottomY - horizonY;
  for (let r = 0; r < rows; r++) {
    const t0 = Math.pow(r / rows, 1.55);
    const t1 = Math.pow((r + 1) / rows, 1.55);
    const y0 = horizonY + t0 * totalH;
    const y1 = horizonY + t1 * totalH;
    const spread0 = 0.35 + t0 * 1.45;
    const spread1 = 0.35 + t1 * 1.45;

    for (let c = -cols / 2; c < cols / 2; c++) {
      const x00 = vpX + (c / (cols / 2)) * (width * 0.65) * spread0;
      const x10 = vpX + ((c + 1) / (cols / 2)) * (width * 0.65) * spread0;
      const x11 = vpX + ((c + 1) / (cols / 2)) * (width * 0.65) * spread1;
      const x01 = vpX + (c / (cols / 2)) * (width * 0.65) * spread1;
      const isAlt = (r + Math.floor(c + cols)) % 2 === 0;
      tiles.push(
        <polygon
          key={`${r}-${c}`}
          points={`${x00},${y0} ${x10},${y0} ${x11},${y1} ${x01},${y1}`}
          fill={isAlt ? colorA : colorB}
          stroke={INK_BG}
          strokeWidth={1.2}
          opacity={0.95}
        />
      );
    }
  }
  return <g>{tiles}</g>;
};

/**
 * SET 1: Rainy Midnight Suburban/City Street (5-Plane Parallax)
 * Designed for 1080x1920 or 1920x1080 (normalized to 1080x1920 viewBox or scaled cleanly)
 */
export const RainyNightStreet2D: React.FC<{
  children?: React.ReactNode;
  width?: number;
  height?: number;
}> = ({ children, width = 1080, height = 1920 }) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const neonFlicker = frame % 47 === 0 || frame % 47 === 2 ? 0.52 : 1.0;

  return (
    <>
      {/* PLANE 0: Night Sky & Far Clouds */}
      <ParallaxPlane2D depth={0.15}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <defs>
            <linearGradient id={`sky-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#090E1A" />
              <stop offset="55%" stopColor="#152136" />
              <stop offset="100%" stopColor="#22304A" />
            </linearGradient>
          </defs>
          <rect width={width} height={height} fill={`url(#sky-${uid})`} />
          {/* Stylized layered night clouds */}
          <g fill="#1B2840" opacity={0.75}>
            <ellipse cx={220} cy={320} rx={260} ry={68} />
            <ellipse cx={760} cy={260} rx={310} ry={78} />
            <ellipse cx={520} cy={440} rx={340} ry={58} />
          </g>
          {/* Distant treeline silhouettes */}
          <path
            d="M 0 1120 Q 120 960 250 1080 Q 380 940 520 1070 Q 700 920 880 1060 Q 980 980 1080 1090 L 1080 1260 L 0 1260 Z"
            fill="#101828"
          />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 1: Buildings, Glowing Apartment Windows & Diner Facade */}
      <ParallaxPlane2D depth={0.5}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {/* Left apartment block */}
          <rect x={-40} y={540} width={420} height={680} fill="#1A2233" stroke={INK_BG} strokeWidth={3} />
          <rect x={-40} y={540} width={420} height={24} fill="#121826" stroke={INK_BG} strokeWidth={2.5} />
          {/* Glowing warm & dark apartment windows */}
          {[
            { x: 40, y: 630, lit: true },
            { x: 185, y: 630, lit: false },
            { x: 40, y: 800, lit: false },
            { x: 185, y: 800, lit: true },
            { x: 40, y: 970, lit: true },
            { x: 185, y: 970, lit: false },
          ].map((w, i) => (
            <g key={i}>
              <rect
                x={w.x}
                y={w.y}
                width={92}
                height={118}
                rx={3}
                fill={w.lit ? '#F5B95B' : '#0E1421'}
                stroke={INK_BG}
                strokeWidth={3}
              />
              <line x1={w.x + 46} y1={w.y} x2={w.x + 46} y2={w.y + 118} stroke={INK_BG} strokeWidth={2.5} />
              <line x1={w.x} y1={w.y + 59} x2={w.x + 92} y2={w.y + 59} stroke={INK_BG} strokeWidth={2.5} />
            </g>
          ))}

          {/* Right Midnight Diner Exterior */}
          <rect x={470} y={760} width={650} height={470} fill="#26242E" stroke={INK_BG} strokeWidth={3.5} />
          {/* Diner metal trim & red stripe */}
          <rect x={470} y={760} width={650} height={36} fill="#7A242D" stroke={INK_BG} strokeWidth={3} />
          <rect x={470} y={796} width={650} height={14} fill="#A8B0BA" stroke={INK_BG} strokeWidth={2} />
          {/* Glowing Diner Panoramic Window */}
          <rect x={515} y={850} width={470} height={250} rx={6} fill="#4A3628" stroke={INK_BG} strokeWidth={3.5} />
          {/* Interior booth silhouettes visible through glass */}
          <rect x={540} y={960} width={120} height={140} fill="#2A1C19" />
          <rect x={760} y={960} width={120} height={140} fill="#2A1C19" />
          {/* Glass diagonal reflection glints */}
          <polygon points="560,850 615,850 535,1100 515,1100" fill="#FFFFFF" opacity={0.09} />
          <polygon points="650,850 675,850 595,1100 570,1100" fill="#FFFFFF" opacity={0.07} />

          {/* Neon DINER rooftop sign */}
          <g transform="translate(650, 665)" opacity={neonFlicker}>
            <rect x={0} y={0} width={280} height={74} rx={8} fill="#1B1622" stroke="#FF4D5E" strokeWidth={4} />
            <text
              x={140}
              y={51}
              textAnchor="middle"
              fill="#FF6B7A"
              fontFamily="Georgia, serif"
              fontWeight="bold"
              fontSize={44}
              letterSpacing={8}
            >
              DINER
            </text>
          </g>
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 2: Wet Asphalt Street, Curb, Storm Drain & Streetlamp */}
      <ParallaxPlane2D depth={0.85}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {/* Sidewalk */}
          <rect x={0} y={1200} width={width} height={210} fill="#323847" stroke={INK_BG} strokeWidth={3} />
          {/* Sidewalk concrete slab expansion joints */}
          {[160, 380, 600, 820, 1020].map((sx) => (
            <line key={sx} x1={sx} y1={1200} x2={sx - 60} y2={1410} stroke={INK_DETAIL} strokeWidth={2.4} />
          ))}
          {/* Curb face */}
          <rect x={0} y={1410} width={width} height={42} fill="#222733" stroke={INK_BG} strokeWidth={3} />
          {/* Dark Storm Drain */}
          <rect x={140} y={1414} width={170} height={34} fill="#07080D" stroke={INK_BG} strokeWidth={2.5} />

          {/* Wet Reflective Asphalt Road */}
          <rect x={0} y={1452} width={width} height={470} fill="#141824" />
          {/* Road reflection streaks from amber streetlamp & red diner neon */}
          <ellipse cx={290} cy={1560} rx={170} ry={28} fill="#FFB35C" opacity={0.14} />
          <ellipse cx={790} cy={1590} rx={210} ry={34} fill="#FF5A6E" opacity={0.12} />
          {/* Dashed road center line */}
          <rect x={80} y={1680} width={170} height={14} rx={3} fill="#6B664E" opacity={0.65} />
          <rect x={420} y={1680} width={170} height={14} rx={3} fill="#6B664E" opacity={0.65} />
          <rect x={760} y={1680} width={170} height={14} rx={3} fill="#6B664E" opacity={0.65} />

          {/* Hero Streetlamp Post */}
          <g transform="translate(275, 420)">
            <rect x={-12} y={0} width={24} height={830} fill="#232836" stroke={INK_BG} strokeWidth={3} />
            <path d="M 0 20 Q 10 -30 95 -20 L 115 -6 L 65 -6 Z" fill="#232836" stroke={INK_BG} strokeWidth={3} />
            <ellipse cx={92} cy={-2} rx={26} ry={9} fill="#FFE2A8" />
          </g>
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 3: Character Acting Stage */}
      <ParallaxPlane2D depth={1.0}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {children}
        </svg>
      </ParallaxPlane2D>
    </>
  );
};

/**
 * SET 2: Ultra-Detailed Midnight Diner Interior (5-Plane Parallax)
 * Includes perspective checkered floor, night rain window, framed menu board,
 * red vinyl booths, pendant lamp, and tabletop Rule-of-3s prop cluster.
 */
export const MidnightDinerInterior2D: React.FC<{
  children?: React.ReactNode;
  foregroundTableOverlay?: React.ReactNode;
  width?: number;
  height?: number;
}> = ({ children, foregroundTableOverlay, width = 1080, height = 1920 }) => {
  return (
    <>
      {/* PLANE 0: Night Exterior Through Diner Window */}
      <ParallaxPlane2D depth={0.15}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <rect width={width} height={height} fill="#0F1726" />
          <path
            d="M 0 940 Q 160 790 340 910 Q 540 760 760 900 Q 940 810 1080 910 L 1080 1200 L 0 1200 Z"
            fill="#162236"
          />
          {/* Distant glowing streetlamp dot */}
          <circle cx={260} cy={780} r={14} fill="#FFBE66" opacity={0.85} />
          <circle cx={260} cy={780} r={42} fill="#FFBE66" opacity={0.18} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 1: Diner Architectural Shell + Perspective Checkered Floor */}
      <ParallaxPlane2D depth={0.55}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {/* Upper wall + Wainscoting + Window Cutout */}
          <path
            d={`M 0 0 L ${width} 0 L ${width} 1260 L 0 1260 Z M 130 560 L 950 560 L 950 1020 L 130 1020 Z`}
            fill="#3B3135"
            fillRule="evenodd"
          />
          {/* Wood wainscoting lower wall */}
          <rect x={0} y={1020} width={width} height={240} fill="#2A2022" stroke={INK_BG} strokeWidth={3} />
          {/* Horizontal retro chrome wall trim */}
          <rect x={0} y={1008} width={width} height={16} fill="#8E96A0" stroke={INK_BG} strokeWidth={2.5} />
          {/* Window mullions & glass reflection glints */}
          <rect x={130} y={560} width={820} height={460} fill="none" stroke={INK_BG} strokeWidth={6} />
          <line x1={405} y1={560} x2={405} y2={1020} stroke={INK_BG} strokeWidth={5} />
          <line x1={675} y1={560} x2={675} y2={1020} stroke={INK_BG} strokeWidth={5} />
          <polygon points="200,560 260,560 170,1020 130,1020" fill="#FFFFFF" opacity={0.06} />
          <polygon points="730,560 770,560 680,1020 640,1020" fill="#FFFFFF" opacity={0.05} />

          {/* Wall Clock & Framed Vintage Menu Board */}
          <g transform="translate(880, 390)">
            <circle cx={0} cy={0} r={54} fill="#E6DFD2" stroke={INK_BG} strokeWidth={4} />
            <circle cx={0} cy={0} r={46} fill="none" stroke="#8C2A32" strokeWidth={3} />
            <line x1={0} y1={0} x2={0} y2={-30} stroke={INK_BG} strokeWidth={4} strokeLinecap="round" />
            <line x1={0} y1={0} x2={22} y2={8} stroke={INK_BG} strokeWidth={3.5} strokeLinecap="round" />
          </g>
          <g transform="translate(150, 320)">
            <rect x={0} y={0} width={250} height={170} rx={6} fill="#1E1B22" stroke="#8F6A44" strokeWidth={6} />
            <text x={125} y={42} textAnchor="middle" fill="#F2C879" fontFamily="Georgia, serif" fontSize={24} fontWeight="bold">
              NIGHT SPECIALS
            </text>
            <line x1={24} y1={56} x2={226} y2={56} stroke="#F2C879" strokeWidth={1.5} opacity={0.6} />
            <text x={26} y={92} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>BURGER & FRIES .... $8</text>
            <text x={26} y={124} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>BLACK COFFEE ...... $2</text>
            <text x={26} y={154} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>CHERRY PIE ........ $4</text>
          </g>

          {/* Perspective Checkered Floor */}
          <PerspectiveCheckeredFloor2D width={width} horizonY={1260} bottomY={height} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 2: Red Vinyl Diner Booths & Hanging Enamel Pendant Lamp */}
      <ParallaxPlane2D depth={0.85}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {/* Left Red Vinyl Booth Back */}
          <path d="M 40 990 L 340 990 L 360 1440 L 40 1440 Z" fill="#7D262D" stroke={INK_BG} strokeWidth={3.5} />
          <line x1={140} y1={995} x2={145} y2={1435} stroke="#4F151A" strokeWidth={3} />
          <line x1={240} y1={995} x2={250} y2={1435} stroke="#4F151A" strokeWidth={3} />
          {/* Right Red Vinyl Booth Back */}
          <path d="M 740 990 L 1040 990 L 1040 1440 L 720 1440 Z" fill="#7D262D" stroke={INK_BG} strokeWidth={3.5} />
          <line x1={840} y1={995} x2={830} y2={1435} stroke="#4F151A" strokeWidth={3} />
          <line x1={940} y1={995} x2={935} y2={1435} stroke="#4F151A" strokeWidth={3} />

          {/* Hanging Red Enamel Pendant Lamp */}
          <g transform="translate(540, 0)">
            <line x1={0} y1={0} x2={0} y2={620} stroke={INK_BG} strokeWidth={5} />
            <path d="M -92 675 Q 0 585 92 675 Z" fill="#9E2A33" stroke={INK_BG} strokeWidth={3.5} />
            <ellipse cx={0} cy={676} rx={88} ry={14} fill="#FFE2A3" stroke={INK_BG} strokeWidth={2.5} />
          </g>
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 3: Characters + Foreground Diner Table & Clutter Props */}
      <ParallaxPlane2D depth={1.0}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {children}

          {/* Diner Booth Table (overlaps seated characters' lower bodies naturally) */}
          <g transform="translate(540, 1340)">
            {/* Table leg shadow + chrome pedestal */}
            <ellipse cx={0} cy={290} rx={180} ry={26} fill="rgba(8, 7, 14, 0.55)" />
            <rect x={-18} y={35} width={36} height={250} fill="#7B828E" stroke={INK_BG} strokeWidth={3.2} />
            <ellipse cx={0} cy={282} rx={95} ry={18} fill="#59606B" stroke={INK_BG} strokeWidth={3} />
            {/* Tabletop */}
            <ellipse cx={0} cy={0} rx={305} ry={58} fill="#C9BEB0" stroke={INK_BG} strokeWidth={3.8} />
            <path d="M -305 0 L -305 22 A 305 58 0 0 0 305 22 L 305 0 A 305 58 0 0 1 -305 0 Z" fill="#8D8478" stroke={INK_BG} strokeWidth={3.5} />

            {/* Rule-of-3s Tabletop Prop Cluster */}
            {/* Napkin Dispenser */}
            <rect x={-26} y={-52} width={52} height={48} rx={4} fill="#9AA3B0" stroke={INK_BG} strokeWidth={2.8} />
            <rect x={-16} y={-44} width={32} height={32} fill="#EAE4D8" stroke={INK_DETAIL} strokeWidth={1.6} />
            {/* Ketchup & Mustard Bottles */}
            <rect x={44} y={-58} width={22} height={52} rx={6} fill="#B83232" stroke={INK_BG} strokeWidth={2.6} />
            <polygon points="51,-72 59,-72 62,-58 48,-58" fill="#B83232" stroke={INK_BG} strokeWidth={2.2} />
            <rect x={74} y={-54} width={20} height={48} rx={6} fill="#D9A638" stroke={INK_BG} strokeWidth={2.6} />
            {/* Burger on Plate */}
            <g transform="translate(-140, -10)">
              <ellipse cx={0} cy={8} rx={58} ry={16} fill="#E6E1D6" stroke={INK_BG} strokeWidth={2.6} />
              <ellipse cx={0} cy={2} rx={36} ry={10} fill="#C88D4B" stroke={INK_BG} strokeWidth={2.4} />
              <rect x={-36} y={-10} width={72} height={12} rx={5} fill="#5C3222" stroke={INK_BG} strokeWidth={2.4} />
              <path d="M -38 -10 Q 0 -38 38 -10 Z" fill="#D4954E" stroke={INK_BG} strokeWidth={2.6} />
            </g>
          </g>
          {foregroundTableOverlay}
        </svg>
      </ParallaxPlane2D>
    </>
  );
};
