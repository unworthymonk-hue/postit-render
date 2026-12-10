import { INK, P, capsule, ik } from './lib';

/** Two-segment limb drawn outline-first then fill, so joints bend without seams. */
export const Limb = ({ a, j, b, r, fill, fill2 = fill, w = 11 }: { a: P; j: P; b: P; r: [number, number, number]; fill: string; fill2?: string; w?: number }) => {
  const u = capsule(a, j, r[0], r[1]), l = capsule(j, b, r[1], r[2]);
  return (
    <g>
      <path d={u} fill={INK} stroke={INK} strokeWidth={w} strokeLinejoin="round" />
      <path d={l} fill={INK} stroke={INK} strokeWidth={w} strokeLinejoin="round" />
      <path d={u} fill={fill} /><path d={l} fill={fill2} />
      <path d={`M${j[0] - r[1] * 0.7} ${j[1] - 3} q${r[1] * 0.6} 7 ${r[1] * 1.2} 1`} stroke={INK} strokeWidth={2.5} fill="none" fillOpacity={0.7} strokeOpacity={0.7} />
    </g>
  );
};

/** Rim light on the silhouette edge, inside the ink line. */
export const RimFilter = ({ id, color, dx = -8, dy = 6 }: { id: string; color: string; dx?: number; dy?: number }) => (
  <filter id={id} x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
    <feMorphology in="SourceAlpha" operator="erode" radius="5" result="core" />
    <feOffset in="core" dx={dx} dy={dy} result="off" />
    <feComposite in="core" in2="off" operator="out" result="edge" />
    <feFlood floodColor={color} floodOpacity="0.75" result="col" />
    <feComposite in="col" in2="edge" operator="in" result="rim" />
    <feMerge><feMergeNode in="SourceGraphic" /><feMergeNode in="rim" /></feMerge>
  </filter>
);

/* ───────── KAI ───────── */
export type Mouth = 'closed' | 'narrow' | 'wide' | 'o' | 'frown' | 'smile' | 'bite' | 'chewA' | 'chewB';
export type Face = { mouth: Mouth; blink?: boolean; px?: number; py?: number; furrow?: number; lift?: number; lid?: number };
export type Foot = { x: number; y: number; a: number };
export type KaiPose = {
  hip: P; lean: number; headRot: number; feet: [Foot, Foot]; // [far, near]
  hand: P; farHand: P; face: Face; tuft?: number; pack?: number; prop?: 'ration' | 'bitten' | 'coin' | null;
};

const SKIN = '#dca37b', JACKET = '#75683a', JACKET_D = '#574d2c', TROUSER = '#56503a', TROUSER_D = '#403b2c', HAIR = '#3d2417';

const mouths: Record<Mouth, JSX.Element> = {
  closed: <path d="M44 44 q11 3 22 -2" />,
  narrow: <path d="M44 42 q12 -3 23 -1 q-5 11 -13 11 q-8 0 -10 -10z" fill="#6e2420" />,
  wide: <path d="M42 38 q14 -5 28 -1 q-3 24 -15 24 q-12 -1 -13 -23z" fill="#6e2420" />,
  o: <ellipse cx="56" cy="46" rx="8" ry="11" fill="#6e2420" />,
  frown: <path d="M44 49 q11 -9 23 -3" />,
  smile: <path d="M42 41 q13 12 27 -3" />,
  bite: <path d="M42 45 l9 -3 9 4 9 -4" />,
  chewA: <path d="M45 44 q9 8 19 0" />,
  chewB: <path d="M45 43 q10 8 19 0 q-9 -4 -19 0z" fill="#6e2420" />,
};

export const KaiHead = ({ face, tuft = 0, uid }: { face: Face; tuft?: number; uid: string }) => {
  const { mouth, blink, px = 0, py = 0, furrow = 0, lift = 0, lid = 0 } = face;
  const puff = mouth === 'chewA';
  return (
    <g transform={puff ? 'scale(1.03 0.98)' : undefined}>
      <g transform={`rotate(${tuft} -76 -40)`}>
        <path d="M-72 -50 C-100 -66 -112 -42 -110 -24 C-98 -38 -90 -34 -76 -22Z" fill={HAIR} stroke={INK} strokeWidth="5" strokeLinejoin="round" />
      </g>
      <clipPath id={`h${uid}`}><circle r="88" /></clipPath>
      <circle r="88" fill={SKIN} />
      <g clipPath={`url(#h${uid})`}>
        <path d="M-95 -10 C-70 55 -10 82 60 74 L60 100 L-95 100Z" fill="#b97d5b" fillOpacity="0.75" strokeOpacity="0.75" />
        <ellipse cx="30" cy="34" rx="18" ry="9" fill="#e5735f" fillOpacity="0.6" strokeOpacity="0.6" />
      </g>
      <path d="M52 -71 C34 -58 4 -62 -14 -42 C-28 -24 -20 -2 -40 14 C-54 26 -64 38 -74 48 A88 88 0 0 1 52 -71Z" fill={HAIR} stroke={INK} strokeWidth="3" />
      <path d="M-66 -34 q18 -34 54 -42 M-70 -10 q6 -24 30 -40 M-6 -68 q18 -9 38 -5" stroke="#6b432a" strokeWidth="3.5" fill="none" strokeLinecap="round" />
      <ellipse cx="-30" cy="16" rx="11" ry="15" fill={SKIN} stroke={INK} strokeWidth="3.5" />
      <path d="M-33 10 q9 5 2 15" stroke={INK} strokeWidth="2.5" fill="none" />
      <circle r="88" fill="none" stroke={INK} strokeWidth="6.5" />
      {[{ x: 30, rx: 9 }, { x: 68, rx: 6.5 }].map((e) => blink
        ? <path key={e.x} d={`M${e.x - e.rx - 1} 6 q${e.rx + 1} 7 ${2 * e.rx + 2} 0`} stroke={INK} strokeWidth="4.5" fill="none" strokeLinecap="round" />
        : <g key={e.x} transform={`translate(${px} ${py})`}>
            <ellipse cx={e.x} cy={4 + lid * 4} rx={e.rx} ry={13 * (1 - lid * 0.45)} fill={INK} />
            <circle cx={e.x + 3} cy={-1 + lid * 6} r={e.rx * 0.38} fill="#fff" />
          </g>)}
      <g stroke={INK} strokeWidth="8.5" fill="none" strokeLinecap="round">
        <path d={`M13 ${-20 - lift - furrow * 0.3} Q31 ${-28 - lift} 46 ${-20 - lift + furrow}`} />
        <path d={`M60 ${-20 - lift + furrow} Q70 ${-28 - lift} 80 ${-22 - lift - furrow * 0.3}`} />
      </g>
      <g stroke={INK} strokeWidth="4.5" fill="none" strokeLinecap="round" strokeLinejoin="round">{mouths[mouth]}</g>
    </g>
  );
};

export const Ration = ({ bitten = false }) => (
  <g stroke={INK} strokeWidth="4" strokeLinejoin="round">
    <path d={bitten ? 'M-24 -17 q8 2 5 11 q10 3 3 12 q6 7 -2 11 L-22 18 L22 18 L26 -17Z' : 'M-30 -14 Q-12 -28 24 -17 L22 18 L-24 17Q-36 4 -30 -14Z'} fill="#d69a4e" />
    <path d="M-4 -19 L26 -17 L22 18 L-8 18Z" fill="#cdbf99" />
    <path d="M7 -19 L5 18 M-6 1 L24 0" stroke="#7a4a2a" fill="none" />
  </g>
);
export const Coin = () => (
  <g stroke={INK} strokeWidth="4">
    <circle r="21" fill="#e5b64d" /><circle r="13" fill="#f6d57c" strokeWidth="2.5" />
    <path d="M-6 4 L0 -7 L6 4Z" fill="#b98324" strokeWidth="2" />
  </g>
);

const Hand = ({ at, fill = SKIN }: { at: P; fill?: string }) => (
  <g transform={`translate(${at[0]} ${at[1]})`} fill={fill} stroke={INK} strokeWidth="4.5">
    <ellipse rx="13" ry="14" />
    <path d="M6 -8 q14 -8 14 2 q-2 8 -11 8" />
    <path d="M-5 5 h10 M-6 -2 h9" strokeWidth="2" />
  </g>
);

const Boot = ({ at, a, fill }: { at: P; a: number; fill: string }) => (
  <g transform={`translate(${at[0]} ${at[1]}) rotate(${a})`} strokeLinejoin="round">
    <path d="M-17 -12 L12 -12 Q14 -3 24 -2 Q42 1 40 16 L-18 16 Q-22 0 -17 -12Z" fill={fill} stroke={INK} strokeWidth="5.5" />
    <path d="M-17 9 H39" stroke={INK} strokeWidth="4" />
    <path d="M-2 -7 l12 5 M-3 0 l12 4 M25 4 l8 3" stroke="#b08e6d" strokeWidth="2.5" fill="none" />
  </g>
);

export const Kai = ({ p, uid }: { p: KaiPose; uid: string }) => {
  const [hx, hy] = p.hip;
  const rot = (x: number, y: number): P => {
    const a = (p.lean * Math.PI) / 180;
    return [hx + x * Math.cos(a) - y * Math.sin(a), hy + x * Math.sin(a) + y * Math.cos(a)];
  };
  const leg = (i: 0 | 1) => {
    const f = p.feet[i], h: P = [hx + (i ? -8 : 10), hy];
    const [knee, ankle] = ik(h, [f.x, f.y - 16], 92, 88, -1);
    return <g><Limb a={h} j={knee} b={ankle} r={[21, 15, 12]} fill={i ? TROUSER : TROUSER_D} /><Boot at={ankle} a={f.a} fill={i ? '#4a3326' : '#35241b'} /></g>;
  };
  const arm = (near: boolean) => {
    const sh = rot(near ? -10 : 14, -103);
    const [el, wr] = ik(sh, near ? p.hand : p.farHand, 64, 58, 1);
    return (
      <g>
        <Limb a={sh} j={el} b={wr} r={[17, 13, 10]} fill={near ? JACKET : JACKET_D} />
        {near && p.prop && <g transform={`translate(${wr[0] + (p.prop === 'coin' ? 12 : 2)} ${wr[1] - (p.prop === 'coin' ? 22 : 16)}) scale(1.12)`}>{p.prop === 'coin' ? <Coin /> : <Ration bitten={p.prop === 'bitten'} />}</g>}
        <Hand at={wr} fill={near ? SKIN : '#b97d5b'} />
      </g>
    );
  };
  const neck = rot(0, -125);
  return (
    <g>
      {arm(false)}
      {leg(0)}
      <g transform={`translate(${hx} ${hy}) rotate(${p.lean + (p.pack ?? 0)})`} stroke={INK} strokeWidth="5.5" strokeLinejoin="round">
        <rect x="-96" y="-122" width="76" height="110" rx="24" fill="#7f7650" />
        <rect x="-92" y="-146" width="68" height="34" rx="17" fill="#596044" />
        <rect x="-104" y="-70" width="40" height="50" rx="12" fill="#665e3f" />
        <path d="M-104 -52 h40 M-72 -146 v34 M-48 -146 v34" fill="none" strokeWidth="3.5" />
        <circle cx="-84" cy="-52" r="4" fill="#d3a650" strokeWidth="2" />
      </g>
      {leg(1)}
      <g transform={`translate(${hx} ${hy}) rotate(${p.lean})`} strokeLinejoin="round">
        <path d="M-32 8 C-42 -40 -38 -96 -20 -119 C-8 -132 16 -132 26 -117 C38 -96 34 -40 34 8Z" fill={JACKET} stroke={INK} strokeWidth="5.5" />
        <path d="M-30 4 C-38 -40 -35 -90 -20 -114 C-22 -70 -14 -30 -8 4Z" fill={JACKET_D} />
        <path d="M12 -120 Q22 -60 18 8" stroke={INK} strokeWidth="3" fill="none" />
        <path d="M17 -105 Q27 -57 23 4" stroke="#b5a66b" strokeWidth="2" strokeDasharray="5 6" fill="none" />
        <path d="M-12 -122 L10 -104 L22 -124" fill="#8b7c48" stroke={INK} strokeWidth="4" />
        <path d="M-8 -46 h22 v20 h-22z M-8 -39 h22" fill="none" stroke={INK} strokeWidth="2.5" />
        <path d="M-33 -4 Q2 5 34 -4 L34 9 Q2 17 -33 9Z" fill="#3f2c20" stroke={INK} strokeWidth="4" />
        <path d="M-16 -112 Q-30 -76 -26 -36" stroke="#3f3a26" strokeWidth="11" fill="none" />
      </g>
      <g transform={`translate(${neck[0]} ${neck[1]}) rotate(${p.lean + p.headRot}) translate(6 -76)`}>
        <KaiHead face={p.face} tuft={p.tuft} uid={uid} />
      </g>
      {arm(true)}
    </g>
  );
};

/* ───────── BRIDGE WARDEN (drawn facing +x; mirror with scale(-1,1)) ───────── */
export const Staff = () => (
  <g stroke={INK} strokeWidth="6" strokeLinejoin="round">
    <path d="M-12 0 L-14 -900 H14 L12 0Z" fill="#555b64" />
    <path d="M3 -20 V-880" stroke="#8b929c" strokeWidth="4" />
    <path d="M-30 -900 L-38 -965 L0 -1010 L38 -965 L30 -900Z" fill="#454a53" />
    <path d="M0 -1010 V-900 M-38 -965 H38" strokeWidth="3" />
    {[-40, -300, -760, -885].map((y) => <rect key={y} x="-18" y={y} width="36" height="22" rx="4" fill="#7b5a3a" />)}
  </g>
);

export const Warden = ({ breathe = 0, lift = 0, hem = 0, blink = false, staff = true }) => {
  const by = breathe;
  const shoulder: P = [40, -820 + by], hand: P = [215, -560 - lift];
  const [elbow, wrist] = ik(shoulder, staff ? hand : [150, -480], 190, 175, 1);
  const leg = (x: number, near: boolean) => (
    <g>
      <Limb a={[x, -500]} j={[x + 8, -265]} b={[x + 4, -50]} r={[62, 48, 40]} fill={near ? '#2e3039' : '#22242b'} w={13} />
      <path d={`M${x - 20} -420 q16 90 12 150 M${x - 12} -235 q24 24 6 62 M${x - 30} -120 q30 18 54 4`} stroke="#14151a" strokeWidth="5" fill="none" />
      <path d={`M${x - 48} -76 L${x + 46} -76 Q${x + 52} -44 ${x + 90} -40 Q${x + 128} -32 ${x + 122} 0 L${x - 50} 0 Q${x - 60} -40 ${x - 48} -76Z`} fill="#4b362a" stroke={INK} strokeWidth="7" />
      <path d={`M${x - 52} -17 H${x + 120} M${x} -66 l36 14 M${x - 2} -48 l36 12`} stroke={INK} strokeWidth="6" fill="none" />
    </g>
  );
  return (
    <g strokeLinejoin="round" transform="scale(1.14 1)">
      {leg(40, false)}
      <Limb a={[-40, -815 + by]} j={[-100, -650]} b={[-85, -500]} r={[50, 38, 30]} fill="#23252d" w={13} />
      {leg(-55, true)}
      <path d={`M-96 -862 C-150 -760 -118 -540 ${-165 + hem} -250 L-122 -292 L${-100 + hem} -235 L-66 -300 L${-35 + hem} -260 L-20 -500 L40 -500 L${78 + hem} -272 L105 -318 L${140 + hem} -260 C122 -500 150 -720 96 -852 Q0 ${-905 + by} -96 -862Z`} fill="#343844" stroke={INK} strokeWidth="8" />
      <path d={`M-94 -850 C-140 -720 -108 -520 ${-150 + hem} -275 L-92 -300 C-78 -520 -85 -720 -45 -872Z`} fill="#242730" />
      <path d="M-35 -865 L8 -740 L62 -865 M8 -740 L18 -505 M-70 -640 q30 20 62 6 M48 -690 q34 6 62 -18 M60 -450 q20 70 14 130" stroke={INK} strokeWidth="5" fill="none" />
      <path d="M-118 -548 Q8 -522 128 -552 L128 -498 Q8 -470 -116 -494Z" fill="#59402c" stroke={INK} strokeWidth="7" />
      <rect x="-5" y="-536" width="46" height="40" rx="5" fill="#a88a4c" stroke={INK} strokeWidth="5" />
      <rect x="-103" y="-512" width="62" height="74" rx="10" fill="#4a3626" stroke={INK} strokeWidth="6" />
      <g transform={`translate(0 ${by})`}>
        <path d="M-108 -825 Q-96 -900 -40 -905 L60 -902 Q120 -885 118 -820 Q10 -790 -108 -825Z" fill="#272a33" stroke={INK} strokeWidth="8" />
        <path d="M-62 -892 C-100 -970 -66 -1070 20 -1075 C95 -1068 112 -990 88 -905 Q15 -868 -62 -892Z" fill="#2b2e38" stroke={INK} strokeWidth="8" />
        <path d="M5 -1035 C62 -1045 98 -1000 82 -925 Q50 -895 8 -915 C-20 -950 -18 -1015 5 -1035Z" fill="#9b6c54" stroke={INK} strokeWidth="5" />
        <path d="M2 -1030 C50 -1048 90 -1020 90 -975 L2 -968Z" fill="#17131a" fillOpacity="0.7" strokeOpacity="0.7" />
        <path d="M18 -982 L46 -972 M60 -972 L84 -981" stroke={INK} strokeWidth="9" strokeLinecap="round" />
        {!blink && <g fill="#f2e6c8"><circle cx="38" cy="-961" r="4" /><circle cx="70" cy="-961" r="4" /></g>}
        <path d="M44 -928 q17 -10 34 0 M52 -955 l10 18" stroke={INK} strokeWidth="5" fill="none" />
      </g>
      {staff && <g transform={`translate(215 ${-lift})`}><Staff /></g>}
      <Limb a={shoulder} j={elbow} b={wrist} r={[56, 40, 30]} fill="#3b3f4c" w={13} />
      <g transform={`translate(${wrist[0]} ${wrist[1]})`} fill="#5a3f2d" stroke={INK} strokeWidth="6">
        <ellipse rx="34" ry="38" /><path d="M-8 -16 h38 M-10 2 h40 M-8 20 h34" strokeWidth="4" />
      </g>
    </g>
  );
};
