import React from "react";
import { interpolate, useCurrentFrame } from "remotion";

const INK = "#161412";

/**
 * Detailed Illustrated Vertical Assault Rifle (for EdgeAnchoredReachingArm children)
 * Centered at hand grip socket (0, 0) — NEVER a plain broomstick rectangle!
 */
export const VectorRifle: React.FC<{ scale?: number }> = ({ scale = 1 }) => (
  <g transform={`scale(${scale})`}>
    {/* Upper Barrel + Gas Tube + Front Sight Post */}
    <rect x={-7} y={-340} width={14} height={220} fill="#363B42" stroke={INK} strokeWidth={2.4} />
    <rect x={-10} y={-360} width={20} height={22} rx={2} fill="#25292E" stroke={INK} strokeWidth={2.2} />
    {/* Front Sight Hood */}
    <path d="M -7 -328 L -34 -322 L -34 -308 L -7 -304 Z" fill="#2A2E34" stroke={INK} strokeWidth={2.2} />
    <rect x={-28} y={-338} width={6} height={18} fill="#2A2E34" stroke={INK} strokeWidth={1.8} />

    {/* Wooden Handguard (where the fist grips at y=0) */}
    <path
      d="M -19 -128 L 21 -128 L 24 68 L -18 68 Z"
      fill="#8D5832"
      stroke={INK}
      strokeWidth={2.6}
      strokeLinejoin="round"
    />
    {/* Wood grain & cooling slots */}
    <line x1={-8} y1={-104} x2={-8} y2={48} stroke="#5E391F" strokeWidth={2} />
    <line x1={10} y1={-96} x2={10} y2={52} stroke="#5E391F" strokeWidth={2} />
    <rect x={-21} y={-136} width={44} height={12} fill="#32373D" stroke={INK} strokeWidth={2.2} />

    {/* Steel Receiver Body */}
    <rect x={-24} y={68} width={52} height={215} rx={3} fill="#434A54" stroke={INK} strokeWidth={2.6} />
    <rect x={-16} y={84} width={18} height={175} fill="#565F6B" opacity={0.55} />
    {/* Charging Handle & Selector */}
    <rect x={-38} y={118} width={16} height={11} rx={2} fill="#25292E" stroke={INK} strokeWidth={2} />
    <circle cx={6} cy={225} r={5} fill="#25292E" stroke={INK} strokeWidth={1.6} />

    {/* Curved Ribbed Magazine protruding right */}
    <path
      d="M 28 112 L 155 150 L 140 202 L 28 176 Z"
      fill="#2B3038"
      stroke={INK}
      strokeWidth={2.6}
      strokeLinejoin="round"
    />
    <line x1={62} y1={124} x2={52} y2={181} stroke="#555E6B" strokeWidth={2.2} />
    <line x1={96} y1={134} x2={85} y2={189} stroke="#555E6B" strokeWidth={2.2} />
    <line x1={128} y1={143} x2={117} y2={196} stroke="#555E6B" strokeWidth={2.2} />

    {/* Trigger Guard & Wooden Pistol Grip */}
    <path d="M 28 214 Q 62 222 58 256 L 28 256" fill="none" stroke={INK} strokeWidth={3} />
    <path d="M 38 228 Q 48 238 42 246" fill="none" stroke={INK} strokeWidth={2.4} />
    <path d="M 26 254 L 116 268 L 110 306 L 26 286 Z" fill="#8D5832" stroke={INK} strokeWidth={2.5} strokeLinejoin="round" />

    {/* Lower Wooden Buttstock */}
    <path d="M -22 283 L 24 283 L 38 470 L -34 470 Z" fill="#7D4C29" stroke={INK} strokeWidth={2.6} strokeLinejoin="round" />
    <line x1={-6} y1={300} x2={-12} y2={455} stroke="#57331A" strokeWidth={2} />
  </g>
);

/**
 * Detailed Spoked Bicycle Prop (rubber tires, rims, 12 radial spokes, chainring, handlebars, saddle)
 */
export const SpokedBicycle: React.FC<{ x: number; y: number; scale?: number }> = ({
  x,
  y,
  scale = 1,
}) => {
  const wheel = (cx: number, cy: number) => (
    <g transform={`translate(${cx}, ${cy})`}>
      <circle cx={0} cy={0} r={88} fill="none" stroke="#2D3136" strokeWidth={14} />
      <circle cx={0} cy={0} r={88} fill="none" stroke={INK} strokeWidth={2.5} />
      <circle cx={0} cy={0} r={79} fill="none" stroke="#B8BCC0" strokeWidth={4} />
      {Array.from({ length: 12 }).map((_, i) => {
        const a = (i * Math.PI) / 6;
        return (
          <line
            key={i}
            x1={0}
            y1={0}
            x2={Math.cos(a) * 78}
            y2={Math.sin(a) * 78}
            stroke="#7B828A"
            strokeWidth={1.6}
          />
        );
      })}
      <circle cx={0} cy={0} r={9} fill="#8C939C" stroke={INK} strokeWidth={2} />
    </g>
  );

  return (
    <g transform={`translate(${x}, ${y}) scale(${scale})`}>
      <ellipse cx={165} cy={88} rx={210} ry={14} fill={INK} opacity={0.22} />
      {/* Mudguards */}
      <path d="M -92 0 A 96 96 0 0 1 88 -38" fill="none" stroke="#7E3530" strokeWidth={9} />
      <path d="M 244 -38 A 96 96 0 0 1 424 0" fill="none" stroke="#7E3530" strokeWidth={9} />
      {wheel(0, 0)}
      {wheel(330, 0)}
      {/* Tubular Frame */}
      <g stroke="#7E3530" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" fill="none">
        <line x1={0} y1={0} x2={140} y2={0} />
        <line x1={0} y1={0} x2={98} y2={-122} />
        <line x1={140} y1={0} x2={98} y2={-122} />
        <line x1={98} y1={-122} x2={278} y2={-122} />
        <line x1={140} y1={0} x2={278} y2={-122} />
        <line x1={330} y1={0} x2={266} y2={-162} />
      </g>
      {/* Crisp Frame Outlines */}
      <g stroke={INK} strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round" fill="none">
        <line x1={0} y1={0} x2={140} y2={0} />
        <line x1={0} y1={0} x2={98} y2={-122} />
        <line x1={98} y1={-122} x2={278} y2={-122} />
        <line x1={140} y1={0} x2={278} y2={-122} />
        <line x1={330} y1={0} x2={266} y2={-162} />
      </g>
      {/* Saddle & Handlebars */}
      <path d="M 62 -136 Q 98 -144 122 -132 Q 100 -122 66 -126 Z" fill="#3B2B22" stroke={INK} strokeWidth={2.4} />
      <path d="M 244 -162 Q 268 -172 296 -156" fill="none" stroke="#363A40" strokeWidth={8} strokeLinecap="round" />
      {/* Chainring & Pedal */}
      <circle cx={140} cy={0} r={24} fill="#9AA1A8" stroke={INK} strokeWidth={2.4} />
      <line x1={140} y1={0} x2={166} y2={38} stroke="#50565E" strokeWidth={6} strokeLinecap="round" />
      <rect x={154} y={34} width={28} height={9} rx={3} fill="#25282C" stroke={INK} strokeWidth={2} />
    </g>
  );
};

/**
 * Full 12-Prop Story of X Lived-In Village Exterior Set (Zero gaps, animated pecking chicken!)
 */
export const VillageExteriorSet: React.FC = () => {
  const frame = useCurrentFrame();
  // Animated pecking chicken cycle
  const peckCycle = (frame % 48) / 48;
  const peckAngle = peckCycle < 0.28 ? Math.sin((peckCycle / 0.28) * Math.PI) * 34 : 0;
  const cloudDrift = (frame * 0.45) % 420;

  return (
    <g>
      <defs>
        <linearGradient id="village_sky" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor="#6E828E" />
          <stop offset="100%" stopColor="#B8C4BF" />
        </linearGradient>
        <linearGradient id="village_ground" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor="#C9B99B" />
          <stop offset="100%" stopColor="#B4A181" />
        </linearGradient>
      </defs>

      {/* L0 Sky & Drifting Soft Clouds */}
      <rect x={0} y={0} width={1920} height={820} fill="url(#village_sky)" />
      <g opacity={0.35} transform={`translate(${cloudDrift - 120}, 0)`}>
        <ellipse cx={1420} cy={120} rx={120} ry={28} fill="#EAE6DC" />
        <ellipse cx={1660} cy={165} rx={95} ry={22} fill="#EAE6DC" />
      </g>

      {/* L1 Gap-Free Layered Rolling Hills + Distant Gabled Cottages */}
      <path d="M 1100 310 Q 1480 185 1960 285 L 1960 850 L 1100 850 Z" fill="#6F7D5B" />
      <path d="M 1150 430 Q 1520 320 1960 400 L 1960 850 L 1150 850 Z" fill="#7D8C65" />
      {/* Winding dirt footpath up the hill */}
      <path d="M 1640 810 Q 1600 620 1690 480 Q 1730 390 1660 270 L 1710 270 Q 1785 390 1750 490 Q 1675 620 1740 810 Z" fill="#BFA988" opacity={0.85} />

      {/* 3 Detailed Distant Gabled Cottages (Roof + Body + Door + Window) */}
      {[
        { cx: 1410, cy: 270, s: 0.9 },
        { cx: 1525, cy: 295, s: 0.72 },
        { cx: 1730, cy: 245, s: 0.96 },
      ].map((c, idx) => (
        <g key={idx} transform={`translate(${c.cx}, ${c.cy}) scale(${c.s})`}>
          <rect x={-34} y={0} width={68} height={44} fill="#E4DCCB" stroke="#4D4840" strokeWidth={1.5} />
          <polygon points="-42,2 0,-28 42,2" fill="#9E4E3B" stroke="#4D4840" strokeWidth={1.5} />
          <rect x={-8} y={18} width={14} height={26} fill="#6E5847" />
          <rect x={12} y={12} width={12} height={12} fill="#50626B" />
        </g>
      ))}

      {/* Wooden Slat Fence with Posts & Diagonal Cross-Braces (Right Side) */}
      <g transform="translate(1320, 525)">
        <rect x={0} y={50} width={600} height={18} fill="#7A593B" stroke={INK} strokeWidth={2.4} />
        <rect x={0} y={155} width={600} height={18} fill="#7A593B" stroke={INK} strokeWidth={2.4} />
        <line x1={230} y1={165} x2={430} y2={60} stroke="#6A4C32" strokeWidth={16} />
        <line x1={230} y1={165} x2={430} y2={60} stroke={INK} strokeWidth={2.4} />
        {[20, 110, 210, 320, 430, 530].map((px, i) => (
          <path
            key={i}
            d={`M ${px} 285 L ${px} 12 L ${px + 18} -8 L ${px + 36} 12 L ${px + 36} 285 Z`}
            fill="#876342"
            stroke={INK}
            strokeWidth={2.5}
          />
        ))}
      </g>

      {/* L2 Main Ground Plane */}
      <rect x={0} y={805} width={1920} height={280} fill="url(#village_ground)" />
      <line x1={0} y1={805} x2={1920} y2={805} stroke={INK} strokeWidth={2.4} />

      {/* Main Village Stucco House (Tiled Roof Overhang + Wall + Cracks + Mortared Bricks) */}
      <rect x={0} y={52} width={1355} height={753} fill="#DDD2BE" stroke={INK} strokeWidth={3} />
      {/* Roof Eave / Terracotta Overhang */}
      <polygon points="-20,58 1395,58 1370,0 -20,0" fill="#8C4838" stroke={INK} strokeWidth={3} />
      <rect x={0} y={54} width={1355} height={14} fill="#5C3227" opacity={0.45} />

      {/* Exposed Mortared Brick Patch (Individual staggered bricks!) */}
      <g transform="translate(650, 445)">
        <path d="M 4 0 L 96 -8 L 106 88 L 0 98 Z" fill="#C4B499" />
        {[
          { x: 10, y: 6, w: 38 }, { x: 52, y: 6, w: 40 },
          { x: 4, y: 26, w: 28 }, { x: 36, y: 26, w: 42 }, { x: 82, y: 26, w: 18 },
          { x: 12, y: 46, w: 40 }, { x: 56, y: 46, w: 38 },
          { x: 6, y: 66, w: 34 }, { x: 44, y: 66, w: 42 },
        ].map((b, i) => (
          <rect key={i} x={b.x} y={b.y} width={b.w} height={16} rx={1} fill="#A65E46" stroke="#7A4230" strokeWidth={1.3} />
        ))}
      </g>

      {/* Hairline Plaster Cracks */}
      <path d="M 1275 310 L 1255 368 L 1272 415" fill="none" stroke="#8C7E69" strokeWidth={2.2} strokeLinecap="round" />

      {/* Weathered Teal Plank Door + Frame + Handle + Weathering Spots */}
      <rect x={145} y={68} width={350} height={620} fill="#E6DFD1" stroke={INK} strokeWidth={3} />
      <rect x={170} y={76} width={300} height={606} fill="#5C8078" stroke={INK} strokeWidth={2.8} />
      {/* Vertical Door Planks */}
      {[230, 290, 350, 410].map((dx) => (
        <line key={dx} x1={dx} y1={76} x2={dx} y2={682} stroke="#435E58" strokeWidth={1.8} />
      ))}
      {/* Horizontal Kick Rail + Weathering Rust Patches */}
      <rect x={170} y={506} width={300} height={24} fill="#46635D" stroke={INK} strokeWidth={2.4} />
      <rect x={252} y={180} width={36} height={54} rx={8} fill="#9C6B43" opacity={0.5} />
      <rect x={346} y={372} width={32} height={44} rx={7} fill="#9C6B43" opacity={0.45} />
      {/* Door Handle & Keyhole */}
      <rect x={428} y={248} width={16} height={52} rx={6} fill="#25282C" stroke={INK} strokeWidth={2} />
      <circle cx={436} cy={322} r={5} fill="#25282C" />

      {/* 3 Shaded Concrete Door Steps */}
      <rect x={95} y={672} width={455} height={46} fill="#CCC4B5" stroke={INK} strokeWidth={2.6} />
      <rect x={70} y={718} width={505} height={46} fill="#C2B9A9" stroke={INK} strokeWidth={2.6} />
      <rect x={45} y={764} width={555} height={46} fill="#B6AD9C" stroke={INK} strokeWidth={2.6} />

      {/* Hanging Metal Wall Lantern */}
      <g transform="translate(525, 118)">
        <path d="M 0 0 L 42 0 L 42 32" fill="none" stroke={INK} strokeWidth={3.5} />
        <rect x={26} y={32} width={32} height={54} rx={3} fill="#D8D2C3" stroke={INK} strokeWidth={2.6} />
        <rect x={22} y={26} width={40} height={10} fill="#2B2E33" stroke={INK} strokeWidth={2.2} />
        <rect x={22} y={82} width={40} height={10} fill="#2B2E33" stroke={INK} strokeWidth={2.2} />
      </g>

      {/* Framed Wooden Window + Curtains + Potted Red Flowers */}
      <g transform="translate(765, 92)">
        <rect x={0} y={0} width={285} height={295} fill="#6F5139" stroke={INK} strokeWidth={3} />
        <rect x={18} y={18} width={249} height={259} fill="#5C747D" stroke={INK} strokeWidth={2.5} />
        {/* Window Curtain Triangles */}
        <polygon points="18,18 142,18 18,165" fill="#E3D9C6" stroke={INK} strokeWidth={2.2} />
        <polygon points="267,18 142,18 267,165" fill="#E3D9C6" stroke={INK} strokeWidth={2.2} />
        {/* Window Mullions */}
        <line x1={142} y1={18} x2={142} y2={277} stroke={INK} strokeWidth={5} />
        <line x1={18} y1={148} x2={267} y2={148} stroke={INK} strokeWidth={5} />
        {/* Potted Plant on Sill */}
        <g transform="translate(185, 224)">
          <circle cx={14} cy={-26} r={16} fill="#467A52" stroke={INK} strokeWidth={2.2} />
          <circle cx={38} cy={-32} r={18} fill="#467A52" stroke={INK} strokeWidth={2.2} />
          <circle cx={56} cy={-22} r={15} fill="#467A52" stroke={INK} strokeWidth={2.2} />
          <circle cx={16} cy={-36} r={9} fill="#C8463B" stroke={INK} strokeWidth={2} />
          <circle cx={38} cy={-44} r={10} fill="#C8463B" stroke={INK} strokeWidth={2} />
          <circle cx={54} cy={-32} r={9} fill="#C8463B" stroke={INK} strokeWidth={2} />
          <polygon points="4,0 68,0 58,52 14,52" fill="#B6633D" stroke={INK} strokeWidth={2.4} />
        </g>
        {/* Concrete Sill */}
        <polygon points="-24,295 309,295 295,318 -10,318" fill="#DBD3C4" stroke={INK} strokeWidth={2.6} />
      </g>

      {/* Detailed Spoked Bicycle Leaning Against Wall */}
      <SpokedBicycle x={745} y={718} scale={0.96} />

      {/* Ground Grass Tufts */}
      {[625, 1300, 1485].map((gx, i) => (
        <path
          key={i}
          d={`M ${gx} 808 L ${gx - 8} 775 L ${gx + 2} 802 L ${gx + 8} 768 L ${gx + 14} 802 L ${gx + 24} 778 L ${gx + 20} 808 Z`}
          fill="#62754A"
          stroke={INK}
          strokeWidth={2}
        />
      ))}

      {/* Animated Pecking Village Chicken */}
      <g transform="translate(1545, 922)">
        <ellipse cx={10} cy={38} rx={42} ry={9} fill={INK} opacity={0.22} />
        {/* Legs */}
        <line x1={2} y1={10} x2={2} y2={36} stroke={INK} strokeWidth={2.6} />
        <line x1={18} y1={10} x2={22} y2={36} stroke={INK} strokeWidth={2.6} />
        <line x1={-6} y1={36} x2={10} y2={36} stroke={INK} strokeWidth={2.4} />
        <line x1={14} y1={36} x2={30} y2={36} stroke={INK} strokeWidth={2.4} />
        {/* Rotating Pecking Body */}
        <g transform={`rotate(${-peckAngle})`}>
          <path
            d="M -42 -12 C -46 -32, -22 -42, 4 -34 C 24 -30, 42 -42, 54 -56 L 46 -26 L 62 -34 L 46 -8 C 36 16, -24 22, -42 -12 Z"
            fill="#D8D4CC"
            stroke={INK}
            strokeWidth={2.5}
          />
          {/* Comb & Beak */}
          <circle cx={-38} cy={-26} r={6} fill="#C43B33" stroke={INK} strokeWidth={1.8} />
          <polygon points="-44,-14 -60,-8 -44,-2" fill="#D49A3A" stroke={INK} strokeWidth={2} />
          <circle cx={-36} cy={-16} r={2.5} fill={INK} />
        </g>
      </g>
    </g>
  );
};

/**
 * Bokeh-Ready Burning War Village Backdrop (Flickering Fire Windows + Organic Rising Smoke Plumes)
 */
export const WarBurningVillageBackdrop: React.FC<{ bgBlurPx?: number }> = ({
  bgBlurPx = 7,
}) => {
  const frame = useCurrentFrame();
  const flicker = 0.78 + Math.sin(frame * 0.65) * 0.22;
  const smokeRise = (frame * 1.4) % 240;

  return (
    <g style={{ filter: bgBlurPx > 0 ? `blur(${bgBlurPx}px)` : undefined }}>
      <defs>
        <linearGradient id="war_sky" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stopColor="#1E1115" />
          <stop offset="55%" stopColor="#4F211B" />
          <stop offset="100%" stopColor="#7C3822" />
        </linearGradient>
      </defs>

      <rect x={-40} y={-40} width={2000} height={1160} fill="url(#war_sky)" />

      {/* Organic Billowing Smoke Columns (Layered multi-lobed clouds, NOT polka dots) */}
      {[380, 1290, 1620].map((sx, idx) => (
        <g key={idx} transform={`translate(${sx}, ${-smokeRise * 0.55})`} opacity={0.48}>
          <path
            d="M -60 720 C -110 620, -40 530, -90 430 C -140 310, -30 220, -60 90 C 10 20, 110 80, 95 210 C 145 310, 80 420, 110 530 C 130 620, 70 700, 50 740 Z"
            fill={idx % 2 === 0 ? "#241E21" : "#383033"}
          />
        </g>
      ))}

      {/* Distant Mountain Ridge */}
      <path d="M -40 560 L 280 390 L 580 510 L 960 340 L 1380 490 L 1720 370 L 1980 520 L 1980 1120 L -40 1120 Z" fill="#2A1D1F" />
      <rect x={-40} y={660} width={2000} height={460} fill="#362A22" />

      {/* 4 Gabled Village Cottages with Flickering Firelight */}
      {[
        { x: 180, y: 690, s: 1.15, burning: true },
        { x: 630, y: 635, s: 0.78, burning: false },
        { x: 1120, y: 615, s: 0.72, burning: true },
        { x: 1580, y: 695, s: 1.2, burning: true },
      ].map((h, i) => (
        <g key={i} transform={`translate(${h.x}, ${h.y}) scale(${h.s})`}>
          <rect x={-120} y={0} width={240} height={170} fill="#8A7C6A" stroke="#1E1715" strokeWidth={4} />
          <polygon points="-140,4 0,-105 140,4" fill="#5A2A22" stroke="#1E1715" strokeWidth={4} />
          {/* Lit/Burning Windows */}
          <rect x={-78} y={42} width={44} height={54} fill={h.burning ? "#E87A24" : "#221D1A"} opacity={h.burning ? flicker : 0.9} />
          <rect x={34} y={42} width={44} height={54} fill={h.burning ? "#F4A236" : "#221D1A"} opacity={h.burning ? flicker : 0.9} />
          {h.burning && (
            <g opacity={flicker}>
              <path d="M -55 -40 Q -20 -115 15 -50 Q 45 -125 75 -35 Q 20 -15 -55 -40 Z" fill="#E86A1C" />
              <path d="M -25 -35 Q 5 -90 35 -35 Z" fill="#F9C74F" />
            </g>
          )}
        </g>
      ))}
    </g>
  );
};

/**
 * Editorial Europe & Adriatic Map with Closed Coastlines, Wavy Sea, Pinned Polaroid,
 * Animated Sea Route, and a Real Blurred Human Silhouette Shadow (NEVER an egg oval!)
 */
export const EditorialEuropeMap: React.FC<{
  routeStartFrame?: number;
  routeDurationFrames?: number;
}> = ({ routeStartFrame = 14, routeDurationFrames = 34 }) => {
  const frame = useCurrentFrame();
  const routeProgress = interpolate(
    frame,
    [routeStartFrame, routeStartFrame + routeDurationFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const shadowDriftX = Math.sin(frame * 0.03) * 14;

  return (
    <g>
      <defs>
        <pattern id="sea_waves_pat" width="60" height="28" patternUnits="userSpaceOnUse">
          <path d="M 8 14 Q 16 10 24 14 Q 32 18 40 14" fill="none" stroke="#647F91" strokeWidth={1.3} opacity={0.45} />
        </pattern>
        <filter id="human_shadow_blur">
          <feGaussianBlur stdDeviation="16" />
        </filter>
        <filter id="polaroid_drop" x="-20%" y="-20%" width="150%" height="150%">
          <feDropShadow dx="4" dy="8" stdDeviation="6" floodColor="#101214" floodOpacity="0.42" />
        </filter>
      </defs>

      {/* Ocean Base + Wavy Texture */}
      <rect x={0} y={0} width={1920} height={1080} fill="#7D98A8" />
      <rect x={0} y={0} width={1920} height={1080} fill="url(#sea_waves_pat)" />

      {/* Closed Recognizable Polygonal Landmasses (Europe, Iberia, France, Italy Boot, Balkans, Scandinavia, UK) */}
      <g fill="#D5C5A3" stroke="#1B1E23" strokeWidth={2.8} strokeLinejoin="round">
        {/* Mainland Europe + Italy + Balkans */}
        <path d="M 1180 -20 L 1960 -20 L 1960 690 L 1710 660 L 1540 695 L 1445 780 L 1385 835 L 1350 960 L 1285 1015 L 1225 900 L 1165 810 L 1075 745 L 1010 735 L 1110 850 L 1185 955 L 1130 985 L 1045 920 L 960 805 L 870 760 L 760 765 L 650 820 L 580 950 L 420 965 L 265 925 L 285 775 L 445 760 L 470 675 L 395 620 L 485 570 L 570 505 L 690 485 L 745 405 L 795 450 L 820 370 L 870 365 L 885 455 L 1040 445 L 1190 410 L 1245 365 L 1385 330 L 1240 285 L 1300 225 L 1350 115 L 1220 115 L 1115 245 L 1020 340 L 915 345 L 895 255 L 985 190 L 1025 105 Z" />
        {/* Great Britain */}
        <path d="M 385 335 L 475 335 L 535 455 L 555 540 L 400 570 L 445 505 L 395 435 Z" />
        {/* Ireland */}
        <path d="M 270 435 L 355 425 L 365 510 L 285 515 Z" />
        {/* Corsica & Sardinia */}
        <path d="M 800 815 L 835 815 L 832 872 L 798 872 Z" />
        <path d="M 792 890 L 842 890 L 836 968 L 790 964 Z" />
        {/* Sicily */}
        <path d="M 945 965 L 1030 965 L 1015 1012 L 960 995 Z" />
        {/* Turkey / Black Sea South Coast */}
        <path d="M 1480 865 L 1960 855 L 1960 1095 L 1515 1095 L 1465 950 Z" />
      </g>

      {/* Mountain Chevron Ticks */}
      <g fill="none" stroke="#8C7E62" strokeWidth={2.2} strokeLinecap="round" strokeLinejoin="round">
        {[
          [750, 710], [835, 695], [925, 690], [1010, 700],
          [1245, 705], [1310, 745], [565, 815], [630, 810],
          [1040, 145], [965, 225],
        ].map(([mx, my], i) => (
          <path key={i} d={`M ${mx - 14} ${my + 12} L ${mx} ${my - 10} L ${mx + 14} ${my + 12}`} />
        ))}
      </g>

      {/* Tracked Map Labels */}
      <g fontFamily="Inter, Montserrat, system-ui, sans-serif" letterSpacing="0.28em" fontWeight={600}>
        <text x={785} y={620} fontSize={44} fill="#8C7D5E">EUROPE</text>
        <text x={610} y={395} fontSize={20} fill="#465D6C">NORTH SEA</text>
        <text x={200} y={715} fontSize={21} fill="#465D6C">ATLANTIC</text>
        <text x={1015} y={815} fontSize={14} fill="#3F5665" transform="rotate(38 1015 815)">ADRIATIC</text>
        <text x={600} y={965} fontSize={22} fill="#465D6C">MEDITERRANEAN</text>
        <text x={1560} y={785} fontSize={20} fill="#465D6C">BLACK SEA</text>
      </g>

      {/* Animated Curved Crimson Crossing Route Across the Adriatic Sea */}
      <path
        d="M 1190 790 Q 1125 818 1062 855"
        fill="none"
        stroke="#B8292F"
        strokeWidth={6}
        strokeDasharray="14 10"
        strokeDashoffset={220 * (1 - routeProgress)}
        strokeLinecap="round"
      />

      {/* Glossy 3D Red Pushpin Destination Marker */}
      <g transform="translate(1060, 855)">
        <ellipse cx={5} cy={10} rx={17} ry={13} fill="#101214" opacity={0.35} />
        <circle cx={0} cy={0} r={17} fill="#A82026" stroke={INK} strokeWidth={2.5} />
        <circle cx={-5} cy={-5} r={5} fill="#E57373" opacity={0.75} />
      </g>

      {/* Real Tilted Pinned Polaroid Portrait on the Balkans */}
      <g transform="translate(1195, 765) rotate(-4)" filter="url(#polaroid_drop)">
        <rect x={-74} y={-88} width={148} height={176} rx={3} fill="#F4EFE4" stroke={INK} strokeWidth={2.4} />
        <rect x={-60} y={-74} width={120} height={122} fill="#8C99A3" stroke={INK} strokeWidth={1.8} />
        {/* Mini portrait inside Polaroid */}
        <path d="M -28 48 C -26 22, -16 14, 0 14 C 16 14, 26 22, 28 48 Z" fill="#2A3138" stroke={INK} strokeWidth={2} />
        <ellipse cx={0} cy={-16} rx={21} ry={27} fill="#D8A684" stroke={INK} strokeWidth={2} />
        <path d="M -21 -22 C -21 -44, 21 -44, 21 -22 C 12 -32, -12 -32, -21 -22 Z" fill="#241C18" />
        <circle cx={-7} cy={-18} r={2.2} fill={INK} />
        <circle cx={7} cy={-18} r={2.2} fill={INK} />
        <path d="M -7 -2 Q 0 -5 7 -2" fill="none" stroke={INK} strokeWidth={1.8} />
        {/* Red Polaroid Pin */}
        <circle cx={0} cy={-86} r={9} fill="#C42B2F" stroke={INK} strokeWidth={2} />
        <circle cx={-2.5} cy={-88.5} r={2.6} fill="#F29B9B" />
      </g>

      {/* Real Blurred Human Head-and-Shoulders Looming Shadow (NEVER an egg oval!) */}
      <g
        transform={`translate(${shadowDriftX}, 0)`}
        filter="url(#human_shadow_blur)"
        opacity={0.48}
        style={{ pointerEvents: "none" }}
      >
        <path
          d="M 1520 -40 C 1380 40, 1345 180, 1360 310 C 1365 390, 1320 420, 1335 480 C 1355 560, 1410 610, 1420 685 C 1280 740, 1210 860, 1185 1120 L 2040 1120 L 2040 -40 Z"
          fill="#110E0C"
        />
      </g>
    </g>
  );
};

/**
 * Properly Scaled, Tilted, Softly Faded Floating Memory Helmet for Sunburst Portraits
 */
export const FloatingMemoryHelmet: React.FC<{ x: number; y: number; scale?: number }> = ({
  x,
  y,
  scale = 1.25,
}) => {
  const frame = useCurrentFrame();
  const floatY = Math.sin(frame * 0.09) * 10;
  const floatRot = -28 + Math.sin(frame * 0.06) * 3;

  return (
    <g
      transform={`translate(${x}, ${y + floatY}) rotate(${floatRot}) scale(${scale})`}
      opacity={0.44}
    >
      <path
        d="M -78 20 C -78 -56, -42 -84, 0 -84 C 42 -84, 78 -56, 78 20 L 86 30 Q 0 42 -86 30 Z"
        fill="#4D5A66"
        stroke="#1C242E"
        strokeWidth={3}
      />
      <path d="M -80 22 Q 0 32 80 22" fill="none" stroke="#1C242E" strokeWidth={2} />
      <circle cx={0} cy={-24} r={14} fill="#8A7C52" stroke="#1C242E" strokeWidth={2.2} />
    </g>
  );
};
