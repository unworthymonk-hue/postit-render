import React, { useId } from 'react';
import { useCurrentFrame } from 'remotion';
import { ParallaxPlane2D } from '../2d-camera/Cinema2DCameraRig';
import { BloomHalo2D, SoftVolumetricBeam2D, SurfaceReflectionPool2D } from '../2d-lighting/Lighting2DRig';

const INK_BG = '#14111A';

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
  rows = 8,
  colorA = '#1E1B24',
  colorB = '#6E675E',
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
          strokeWidth={1.1}
        />
      );
    }
  }
  return <g>{tiles}</g>;
};

/**
 * SET 1 (v2): Deep 1-Point Perspective Rainy Alley & Midnight Diner
 * Converges toward vanishing point (540, 1080) with wet reflections, utility wires,
 * atmospheric depth mist, 3-pass optical bloom, and world-space soft volumetric beams.
 */
export const RainyAlleyStreet2D: React.FC<{
  children?: React.ReactNode;
  width?: number;
  height?: number;
}> = ({ children, width = 1080, height = 1920 }) => {
  const uid = useId().replace(/:/g, '');
  const frame = useCurrentFrame();
  const neonFlicker = frame % 53 === 0 || frame % 53 === 2 ? 0.58 : 1.0;

  return (
    <>
      {/* PLANE 0: Deep Night Sky & Far City Mist */}
      <ParallaxPlane2D depth={0.15}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <defs>
            <linearGradient id={`sky2-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#070B16" />
              <stop offset="48%" stopColor="#132038" />
              <stop offset="100%" stopColor="#263858" />
            </linearGradient>
          </defs>
          <rect width={width} height={height} fill={`url(#sky2-${uid})`} />
          <g fill="#1B2A44" opacity={0.55}>
            <ellipse cx={250} cy={280} rx={300} ry={65} />
            <ellipse cx={820} cy={350} rx={340} ry={75} />
          </g>
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 1: 1-Point Perspective Converging Street, Buildings, Utility Poles & Wet Reflections */}
      <ParallaxPlane2D depth={0.58}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <defs>
            <linearGradient id={`road-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#1E2B42" />
              <stop offset="35%" stopColor="#141C2B" />
              <stop offset="100%" stopColor="#0C101A" />
            </linearGradient>
            <linearGradient id={`mist-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#2A3E60" stopOpacity={0} />
              <stop offset="50%" stopColor="#2A3E60" stopOpacity={0.52} />
              <stop offset="100%" stopColor="#121A2B" stopOpacity={0} />
            </linearGradient>
          </defs>

          {/* Wet Reflective Asphalt Road converging to (540, 1080) */}
          <polygon points="0,1920 1080,1920 660,1080 420,1080" fill={`url(#road-${uid})`} />
          {/* Left & Right Perspective Sidewalks */}
          <polygon points="0,1920 0,1360 420,1080 445,1080 185,1920" fill="#2A3244" stroke={INK_BG} strokeWidth={2.5} />
          <polygon points="1080,1920 1080,1360 660,1080 635,1080 895,1920" fill="#2A3244" stroke={INK_BG} strokeWidth={2.5} />
          {/* Curb highlight lines */}
          <line x1={185} y1={1920} x2={445} y2={1080} stroke="#495670" strokeWidth={3} />
          <line x1={895} y1={1920} x2={635} y2={1080} stroke="#495670" strokeWidth={3} />
          {/* Converging road dashes */}
          <polygon points="532,1200 548,1200 552,1310 528,1310" fill="#6E6A52" opacity={0.55} />
          <polygon points="524,1420 556,1420 564,1600 516,1600" fill="#6E6A52" opacity={0.62} />

          {/* LEFT PERSPECTIVE BUILDING ROW */}
          <polygon points="0,240 420,860 420,1080 0,1380" fill="#171F30" stroke={INK_BG} strokeWidth={3} />
          {/* Perspective Glowing Left Windows */}
          <polygon points="45,560 155,660 155,820 45,760" fill="#F7BE63" stroke={INK_BG} strokeWidth={2.8} />
          <polygon points="210,705 290,775 290,900 210,855" fill="#101724" stroke={INK_BG} strokeWidth={2.4} />
          <polygon points="45,860 155,935 155,1095 45,1060" fill="#F2B252" stroke={INK_BG} strokeWidth={2.8} />
          <polygon points="210,960 290,1005 290,1110 210,1085" fill="#F2B252" stroke={INK_BG} strokeWidth={2.4} />

          {/* RIGHT PERSPECTIVE DINER & APARTMENTS */}
          <polygon points="1080,260 660,860 660,1080 1080,1380" fill="#1C202E" stroke={INK_BG} strokeWidth={3} />
          {/* Diner Perspective Red Canopy + Warm Window */}
          <polygon points="1080,920 740,1010 740,1045 1080,980" fill="#8C2632" stroke={INK_BG} strokeWidth={2.8} />
          <polygon points="1050,1005 765,1055 765,1170 1050,1275" fill="#593B28" stroke={INK_BG} strokeWidth={3} />
          <polygon points="880,680 990,600 990,760 880,810" fill="#F5BA5E" stroke={INK_BG} strokeWidth={2.6} />

          {/* Red Neon DINER Sign (Perspective Skewed) */}
          <g transform="translate(830, 815) skewY(-14)" opacity={neonFlicker}>
            <rect x={0} y={0} width={205} height={62} rx={8} fill="#1A131E" stroke="#FF4E63" strokeWidth={3.8} />
            <text x={102} y={44} textAnchor="middle" fill="#FF6E80" fontFamily="Georgia, serif" fontWeight="bold" fontSize={36} letterSpacing={6}>
              DINER
            </text>
          </g>

          {/* Receding Utility Poles & Drooping Catenary Wires */}
          <g stroke={INK_BG} fill="none">
            <rect x={370} y={760} width={11} height={340} fill="#191E2B" strokeWidth={2} />
            <rect x={700} y={770} width={11} height={330} fill="#191E2B" strokeWidth={2} />
            <path d="M 0 380 Q 200 660 375 785" strokeWidth={2.2} opacity={0.75} />
            <path d="M 1080 410 Q 890 675 705 795" strokeWidth={2.2} opacity={0.75} />
            <path d="M 375 785 Q 540 865 705 795" strokeWidth={1.8} opacity={0.65} />
          </g>

          {/* Atmospheric Horizon Depth Mist */}
          <rect x={0} y={840} width={width} height={460} fill={`url(#mist-${uid})`} />

          {/* Wet Asphalt Blurred Vertical Reflections of Windows, Lamp & Neon */}
          <SurfaceReflectionPool2D cx={260} cy={1560} rx={120} ry={175} color="#FFBE66" opacity={0.28} blurStdDev={20} />
          <SurfaceReflectionPool2D cx={840} cy={1520} rx={140} ry={185} color="#FF4E63" opacity={0.26} blurStdDev={22} />
          <SurfaceReflectionPool2D cx={540} cy={1260} rx={95} ry={120} color="#7DA8E8" opacity={0.18} blurStdDev={18} />

          {/* Glowing Optical Blooms on Windows & Neon */}
          <BloomHalo2D cx={100} cy={700} radius={75} color="#FFB854" intensity={0.42} />
          <BloomHalo2D cx={930} cy={830} radius={115} color="#FF4E63" intensity={0.55 * neonFlicker} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 2: Hero Streetlamp + World-Space Soft Volumetric Beam */}
      <ParallaxPlane2D depth={0.85}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {/* Hero Streetlamp Post */}
          <g transform="translate(145, 380)">
            <rect x={-12} y={0} width={24} height={1160} fill="#1E2432" stroke={INK_BG} strokeWidth={3.2} />
            <path d="M 0 18 Q 16 -34 125 -22 L 146 -6 L 86 -6 Z" fill="#1E2432" stroke={INK_BG} strokeWidth={3} />
            <ellipse cx={116} cy={-2} rx={28} ry={10} fill="#FFF4D4" />
          </g>
          {/* World-Space Locked Soft Volumetric Streetlamp Beam & Bloom */}
          <SoftVolumetricBeam2D x={260} y={385} topWidth={74} bottomWidth={560} length={1120} color="#FFBE68" opacity={0.40} blurStdDev={30} />
          <BloomHalo2D cx={260} cy={380} radius={115} color="#FFBE68" intensity={0.85} />
          <SurfaceReflectionPool2D cx={275} cy={1495} rx={210} ry={58} color="#FFBE68" opacity={0.38} blurStdDev={16} />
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
 * SET 2 (v2): Ultra-Detailed Midnight Diner Interior
 * Features Corner Ambient Occlusion, Warm Wall Light-Falloff, Bokeh Rain Window,
 * Tufted Red Booths, Perspective Checkered Floor, and WORLD-SPACE LOCKED Pendant Lighting
 * so Shot 3 tight zooms keep lighting 100% anchored to the lamp!
 */
export const MidnightDinerInterior2D: React.FC<{
  children?: React.ReactNode;
  foregroundTableOverlay?: React.ReactNode;
  /** Optional shallow depth-of-field blur for background planes on tight close-ups */
  bgBlurPx?: number;
  width?: number;
  height?: number;
}> = ({ children, foregroundTableOverlay, bgBlurPx = 0, width = 1080, height = 1920 }) => {
  const uid = useId().replace(/:/g, '');

  return (
    <>
      {/* PLANE 0: Night Rainy Street & Soft Bokeh Lights Outside Diner Window */}
      <ParallaxPlane2D depth={0.15} blurPx={bgBlurPx + 1.5}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <rect width={width} height={height} fill="#0B1220" />
          <path d="M 0 940 Q 170 780 360 910 Q 560 760 770 900 Q 940 810 1080 910 L 1080 1200 L 0 1200 Z" fill="#131E32" />
          <BloomHalo2D cx={255} cy={780} radius={65} color="#FFBE66" intensity={0.8} />
          <BloomHalo2D cx={825} cy={835} radius={52} color="#FF5E70" intensity={0.65} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 1: Diner Architectural Shell + Corner AO + Wall Light Falloff + Perspective Floor */}
      <ParallaxPlane2D depth={0.55} blurPx={bgBlurPx}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <defs>
            {/* Warm wall radial falloff emanating from center pendant lamp */}
            <radialGradient id={`wall-falloff-${uid}`} cx="50%" cy="38%" r="62%">
              <stop offset="0%" stopColor="#5A4542" />
              <stop offset="52%" stopColor="#382B2E" />
              <stop offset="100%" stopColor="#1B1419" />
            </radialGradient>
            {/* Ceiling Ambient Occlusion Shadow */}
            <linearGradient id={`ceil-ao-${uid}`} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#09070D" stopOpacity={0.78} />
              <stop offset="100%" stopColor="#09070D" stopOpacity={0} />
            </linearGradient>
          </defs>

          {/* Upper wall with warm lamp falloff + window cutout */}
          <path
            d={`M 0 0 L ${width} 0 L ${width} 1260 L 0 1260 Z M 120 555 L 960 555 L 960 1020 L 120 1020 Z`}
            fill={`url(#wall-falloff-${uid})`}
            fillRule="evenodd"
          />
          <rect x={0} y={0} width={width} height={240} fill={`url(#ceil-ao-${uid})`} />

          {/* Wood wainscoting lower wall + chrome trim */}
          <rect x={0} y={1020} width={width} height={240} fill="#241B1D" stroke={INK_BG} strokeWidth={3} />
          <rect x={0} y={1008} width={width} height={15} fill="#9BA3AE" stroke={INK_BG} strokeWidth={2.5} />

          {/* Window frame, mullions & rain streaks on glass */}
          <rect x={120} y={555} width={840} height={465} fill="none" stroke={INK_BG} strokeWidth={7} />
          <line x1={400} y1={555} x2={400} y2={1020} stroke={INK_BG} strokeWidth={5} />
          <line x1={680} y1={555} x2={680} y2={1020} stroke={INK_BG} strokeWidth={5} />
          <polygon points="190,555 255,555 165,1020 120,1020" fill="#FFFFFF" opacity={0.05} />
          <polygon points="730,555 775,555 685,1020 640,1020" fill="#FFFFFF" opacity={0.04} />

          {/* Framed Night Specials Menu & Vintage Clock */}
          <g transform="translate(885, 385)">
            <circle cx={0} cy={0} r={54} fill="#E4DDD0" stroke={INK_BG} strokeWidth={4} />
            <circle cx={0} cy={0} r={46} fill="none" stroke="#8C2A32" strokeWidth={3} />
            <line x1={0} y1={0} x2={0} y2={-30} stroke={INK_BG} strokeWidth={4} strokeLinecap="round" />
            <line x1={0} y1={0} x2={22} y2={8} stroke={INK_BG} strokeWidth={3.5} strokeLinecap="round" />
          </g>
          <g transform="translate(135, 310)">
            <rect x={0} y={0} width={255} height={175} rx={6} fill="#1A171F" stroke="#8F6A44" strokeWidth={6} />
            <text x={127} y={42} textAnchor="middle" fill="#F2C879" fontFamily="Georgia, serif" fontSize={23} fontWeight="bold">
              NIGHT SPECIALS
            </text>
            <line x1={22} y1={56} x2={233} y2={56} stroke="#F2C879" strokeWidth={1.5} opacity={0.55} />
            <text x={24} y={92} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>BURGER & FRIES .... $8</text>
            <text x={24} y={124} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>BLACK COFFEE ...... $2</text>
            <text x={24} y={154} fill="#D8D2C8" fontFamily="sans-serif" fontSize={18}>CHERRY PIE ........ $4</text>
          </g>

          {/* Perspective Checkered Floor + Soft Floor Light Bounce */}
          <PerspectiveCheckeredFloor2D width={width} horizonY={1260} bottomY={height} />
          <SurfaceReflectionPool2D cx={540} cy={1640} rx={360} ry={110} color="#FFBE6B" opacity={0.22} blurStdDev={26} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 2: Tufted Red Vinyl Booths (with Shadow Gradients) */}
      <ParallaxPlane2D depth={0.85} blurPx={bgBlurPx * 0.5}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          <defs>
            <linearGradient id={`booth-l-${uid}`} x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#4F151A" />
              <stop offset="65%" stopColor="#82262E" />
              <stop offset="100%" stopColor="#A1363F" />
            </linearGradient>
            <linearGradient id={`booth-r-${uid}`} x1="1" y1="0" x2="0" y2="0">
              <stop offset="0%" stopColor="#4F151A" />
              <stop offset="65%" stopColor="#82262E" />
              <stop offset="100%" stopColor="#A1363F" />
            </linearGradient>
          </defs>
          <path d="M 35 985 L 345 985 L 365 1475 L 35 1475 Z" fill={`url(#booth-l-${uid})`} stroke={INK_BG} strokeWidth={3.5} />
          <line x1={140} y1={990} x2={145} y2={1470} stroke="#3D0F13" strokeWidth={3} />
          <line x1={245} y1={990} x2={252} y2={1470} stroke="#3D0F13" strokeWidth={3} />

          <path d="M 735 985 L 1045 985 L 1045 1475 L 715 1475 Z" fill={`url(#booth-r-${uid})`} stroke={INK_BG} strokeWidth={3.5} />
          <line x1={840} y1={990} x2={832} y2={1470} stroke="#3D0F13" strokeWidth={3} />
          <line x1={940} y1={990} x2={935} y2={1470} stroke="#3D0F13" strokeWidth={3} />
        </svg>
      </ParallaxPlane2D>

      {/* PLANE 3: Characters + Booth Table + WORLD-SPACE LOCKED Pendant Lamp & Volumetric Beam */}
      <ParallaxPlane2D depth={1.0}>
        <svg viewBox={`0 0 ${width} ${height}`} width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
          {children}

          {/* Diner Booth Table (cleanly overlaps seated characters) */}
          <g transform="translate(540, 1345)">
            <ellipse cx={0} cy={295} rx={190} ry={28} fill="rgba(6, 5, 14, 0.60)" />
            <rect x={-18} y={35} width={36} height={255} fill="#7B828E" stroke={INK_BG} strokeWidth={3.2} />
            <ellipse cx={0} cy={286} rx={96} ry={18} fill="#59606B" stroke={INK_BG} strokeWidth={3} />
            <ellipse cx={0} cy={0} rx={310} ry={60} fill="#CFC4B6" stroke={INK_BG} strokeWidth={3.8} />
            <path d="M -310 0 L -310 22 A 310 60 0 0 0 310 22 L 310 0 A 310 60 0 0 1 -310 0 Z" fill="#8C8276" stroke={INK_BG} strokeWidth={3.5} />

            {/* Soft Tabletop Pool from Overhead Lamp */}
            <SurfaceReflectionPool2D cx={0} cy={-4} rx={235} ry={42} color="#FFD28A" opacity={0.48} blurStdDev={16} />

            {/* Rule-of-3s Tabletop Props */}
            <rect x={-26} y={-52} width={52} height={48} rx={4} fill="#9AA3B0" stroke={INK_BG} strokeWidth={2.8} />
            <rect x={-16} y={-44} width={32} height={32} fill="#EAE4D8" stroke="#241F2E" strokeWidth={1.6} />
            <rect x={44} y={-58} width={22} height={52} rx={6} fill="#B83232" stroke={INK_BG} strokeWidth={2.6} />
            <polygon points="51,-72 59,-72 62,-58 48,-58" fill="#B83232" stroke={INK_BG} strokeWidth={2.2} />
            <rect x={74} y={-54} width={20} height={48} rx={6} fill="#D9A638" stroke={INK_BG} strokeWidth={2.6} />
            <g transform="translate(-142, -10)">
              <ellipse cx={0} cy={8} rx={58} ry={16} fill="#E6E1D6" stroke={INK_BG} strokeWidth={2.6} />
              <ellipse cx={0} cy={2} rx={36} ry={10} fill="#C88D4B" stroke={INK_BG} strokeWidth={2.4} />
              <rect x={-36} y={-10} width={72} height={12} rx={5} fill="#5C3222" stroke={INK_BG} strokeWidth={2.4} />
              <path d="M -38 -10 Q 0 -38 38 -10 Z" fill="#D4954E" stroke={INK_BG} strokeWidth={2.6} />
            </g>
          </g>

          {/* Hanging Enamel Pendant Lamp + WORLD-SPACE LOCKED Soft Volumetric Beam & Bloom */}
          <g transform="translate(540, 0)">
            <line x1={0} y1={0} x2={0} y2={615} stroke={INK_BG} strokeWidth={5} />
            <path d="M -96 675 Q 0 582 96 675 Z" fill="#9E2A33" stroke={INK_BG} strokeWidth={3.5} />
            <ellipse cx={0} cy={676} rx={90} ry={14} fill="#FFF2CE" stroke={INK_BG} strokeWidth={2.5} />
          </g>
          <SoftVolumetricBeam2D x={540} y={676} topWidth={130} bottomWidth={780} length={740} color="#FFBE6B" opacity={0.38} blurStdDev={30} />
          <BloomHalo2D cx={540} cy={676} radius={135} color="#FFBE6B" intensity={0.85} />

          {foregroundTableOverlay}
        </svg>
      </ParallaxPlane2D>
    </>
  );
};
