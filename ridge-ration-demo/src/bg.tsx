import { INK, rand } from './lib';

const arr = (n: number) => Array.from({ length: n }, (_, i) => i);

export const Grass = ({ x, y, s = 1, f = 0, c = '#6d8a42', seed = 0 }: { x: number; y: number; s?: number; f?: number; c?: string; seed?: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {arr(7).map((i) => {
      const bx = (i - 3) * 7, h = 28 + rand(seed + i) * 42, w = Math.sin(f / 13 + seed + i * 0.4) * 5 + 10 + (i - 3) * 5;
      return <path key={i} d={`M${bx - 4} 0 Q${bx} ${-h * 0.7} ${bx + w} ${-h} Q${bx + 6} ${-h * 0.55} ${bx + 5} 0Z`} fill={i % 3 ? c : '#97a653'} stroke={INK} strokeWidth="2" />;
    })}
  </g>
);

export const Stone = ({ x, y, s = 1, seed = 0, rim = '#c9b38a' }: { x: number; y: number; s?: number; seed?: number; rim?: string }) => (
  <g transform={`translate(${x} ${y}) scale(${s * (rand(seed) > 0.5 ? 1 : -1)} ${s})`} stroke={INK} strokeWidth="3.5" strokeLinejoin="round">
    <ellipse cx="6" cy="4" rx="70" ry="12" fill="#000" fillOpacity="0.35" strokeOpacity="0.35" stroke="none" />
    <path d="M-62 4 L-48 -34 L-14 -56 L28 -46 L60 -18 L66 6Z" fill="#69716c" />
    <path d="M-48 -34 L-14 -56 L28 -46 L4 -26Z" fill="#959b8d" />
    <path d="M4 -26 L28 -46 L60 -18 L66 6 L14 5Z" fill="#464f50" />
    <path d="M-42 -35 Q-28 -52 -12 -53 Q-4 -42 2 -45 L-8 -34 Q-24 -42 -42 -35Z" fill="#69813c" strokeWidth="2" />
    <path d="M4 -26 L14 5 M-30 -14 l12 8 -3 10" fill="none" strokeWidth="2" />
    <path d="M-12 -53 L26 -44 L56 -18" fill="none" stroke={rim} strokeWidth="3" />
  </g>
);

const Cloud = ({ x: left, y, s, fill, under, drift = 0 }: { x: number; y: number; s: number; fill: string; under: string; drift?: number }) => {
  const x = left;
  const blobs = [[-210, 18, 70], [-130, -18, 95], [-20, -45, 120], [100, -15, 100], [200, 15, 75], [30, 28, 100], [-80, 30, 90]].map((b, i) => [b[0] + (rand(x + i) - 0.5) * 70, b[1] + (rand(y + i) - 0.5) * 36, b[2] * (0.7 + rand(x + y + i) * 0.55)]);
  return (
    <g transform={`translate(${x + drift} ${y}) scale(${s} ${s * 0.55})`}>
      <g fill={under}>{blobs.map((b, i) => <circle key={i} cx={b[0] + 6} cy={b[1] + 14} r={b[2]} />)}</g>
      <g fill={fill}>{blobs.map((b, i) => <circle key={i} cx={b[0]} cy={b[1]} r={b[2]} />)}</g>
    </g>
  );
};

/** smooth rolling skyline */
const ridge = (base: number, amp: number, seed: number) => {
  const y = (i: number) => base - rand(seed + i) * amp;
  return `M-900 1100 L-900 ${y(0)} ` + arr(18).map((i) => { const x = -900 + i * 290; return `Q${x + 145 + rand(seed + i + 60) * 60} ${y(i) - (i % 2) * amp * 0.35} ${x + 290} ${(y(i) + y(i + 1)) / 2}`; }).join(' ') + ' L4300 1100Z';
};

/** layer offsets are applied by the caller; this draws one depth layer in world space */
export type Layer = 'sky' | 'far' | 'mid' | 'ground' | 'fore';

export const Ridge = ({ layer, f = 0, uid = '' }: { layer: Layer; f?: number; uid?: string }) => {
  if (layer === 'sky') return (
    <g>
      <linearGradient id={`rsky${uid}`} x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#0f1822" /><stop offset="0.5" stopColor="#2d4150" /><stop offset="0.64" stopColor="#59676b" /><stop offset="0.76" stopColor="#e5994d" /><stop offset="1" stopColor="#f7cf86" />
      </linearGradient>
      <radialGradient id={`sun${uid}`}><stop offset="0" stopColor="#fff0c0" /><stop offset="0.2" stopColor="#ffc873" stopOpacity="0.8" /><stop offset="1" stopColor="#ffa84a" stopOpacity="0" /></radialGradient>
      <rect x="-900" y="-500" width="4000" height="1300" fill={`url(#rsky${uid})`} />
      <ellipse cx="1430" cy="540" rx="520" ry="330" fill={`url(#sun${uid})`} />
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M1420 470 L${850 + i * 330} 900 L${990 + i * 330} 900Z`} fill="#ffd18a" fillOpacity="0.14" strokeOpacity="0.14" />)}
      {[['#a9785a', 22], ['#1c2935', 0]].map(([c, dy]) => <path key={c} transform={`translate(0 ${dy})`} fill={c as string} d={'M-900 -500 H3100 V190 ' + arr(22).map((i) => `Q${3000 - i * 185} ${250 + rand(i + 8) * 150} ${2915 - i * 185} ${170 + rand(i + 30) * 110}`).join(' ') + ' L-900 200Z'} />)}
      {[[150, 150, 1.4], [700, 60, 1.2], [1260, 220, 0.95], [1900, 100, 1.5], [2500, 190, 1.2]].map(([x, y, s], i) => <Cloud key={i} x={x} drift={f * 0.5} y={y} s={s} fill={i % 2 ? '#2c3c49' : '#354753'} under="#a9785a" />)}
      {[[420, 390, 0.7], [1680, 420, 0.8]].map(([x, y, s], i) => <Cloud key={i} x={x} drift={f} y={y} s={s} fill="#526672" under="#e9a461" />)}
    </g>
  );
  if (layer === 'far') return <g><path d={ridge(700, 110, 3)} fill="#5a6c72" /><path d={ridge(760, 60, 9)} fill="#4b6161" /><rect x="-900" y="700" width="5000" height="110" fill="#c9a77d" fillOpacity="0.18" strokeOpacity="0.18" /></g>;
  if (layer === 'mid') return (
    <g>
      <path d={ridge(805, 55, 21)} fill="#435939" stroke={INK} strokeWidth="3" />
      {arr(30).map((i) => <Stone key={i} x={-600 + i * 150 + rand(i) * 80} y={815 + rand(i + 5) * 25} s={0.3 + rand(i + 9) * 0.3} seed={i} />)}
      {arr(70).map((i) => <Grass key={i} x={-600 + i * 62} y={830 + rand(i + 2) * 20} s={0.4} f={f} c="#526b36" seed={i} />)}
    </g>
  );
  if (layer === 'ground') return (
    <g>
      <linearGradient id={`soil${uid}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#53663a" /><stop offset="0.4" stopColor="#5d4a32" /><stop offset="1" stopColor="#2a1f18" /></linearGradient>
      <path d="M-900 850 Q0 825 700 852 T2300 840 T4300 855 V1500 H-900Z" fill={`url(#soil${uid})`} stroke={INK} strokeWidth="4" />
      <path d="M-900 905 Q100 882 900 908 T2700 900 T4300 910 V1005 Q3000 1025 1900 992 T-900 1008Z" fill="#6a5037" />
      {arr(240).map((i) => <ellipse key={i} cx={-700 + rand(i) * 3800} cy={870 + rand(i + 300) * 200} rx={3 + rand(i + 7) * 9} ry={2 + rand(i + 8) * 4} fill={i % 3 ? '#38291e' : '#9a8062'} />)}
      {arr(11).map((i) => {
        const x = -300 + i * 330 + rand(i) * 90, y = 955 + rand(i + 3) * 60, r = (f + i * 11) % 24;
        return <g key={i}><ellipse cx={x} cy={y} rx={110} ry={17} fill="#6f8086" stroke={INK} strokeWidth="2.5" /><path d={`M${x - 70} ${y - 2} h90 M${x - 20} ${y + 6} h70`} stroke="#f2b874" strokeWidth="4" strokeLinecap="round" /><ellipse cx={x + 30} cy={y} rx={r * 2} ry={r * 0.35} fill="none" stroke="#d5e3e6" strokeWidth="2" fillOpacity={1 - r / 24} strokeOpacity={1 - r / 24} /></g>;
      })}
      {arr(14).map((i) => <Stone key={i} x={-500 + i * 290 + rand(i + 50) * 130} y={862 + rand(i + 60) * 18} s={0.55 + rand(i + 70) * 0.55} seed={i + 4} />)}
      {arr(46).map((i) => <Grass key={i} x={-600 + i * 90 + rand(i) * 40} y={875 - rand(i + 1) * 15} s={0.7 + rand(i + 4) * 0.4} f={f} seed={i + 80} />)}
    </g>
  );
  return (
    <g>
      {arr(12).map((i) => <Grass key={i} x={-500 + i * 390 + rand(i) * 160} y={1115} s={2.3 + rand(i + 2)} f={f} c="#34492b" seed={i + 200} />)}
      {arr(4).map((i) => <Stone key={i} x={80 + i * 1150} y={1100} s={1.9} seed={i + 31} rim="#e5ae6a" />)}
    </g>
  );
};

export const Bridge = ({ layer, f = 0, uid = '' }: { layer: Layer; f?: number; uid?: string }) => {
  if (layer === 'sky') return (
    <g>
      <linearGradient id={`bsky${uid}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#101a35" /><stop offset="0.5" stopColor="#35537f" /><stop offset="0.74" stopColor="#e18a4e" /><stop offset="1" stopColor="#f5bd74" /></linearGradient>
      <rect x="-900" y="-700" width="4000" height="1500" fill={`url(#bsky${uid})`} />
      {arr(60).map((i) => <circle key={i} cx={rand(i) * 2400 - 200} cy={rand(i + 90) * 330 - 150} r={1 + rand(i + 4) * 2} fill="#e6efff" fillOpacity={0.4 + 0.4 * Math.sin(f / 9 + i)} strokeOpacity={0.4 + 0.4 * Math.sin(f / 9 + i)} />)}
      {[[300, 250, 1], [1100, 130, 0.8], [1850, 300, 1.1]].map(([x, y, s], i) => <Cloud key={i} x={x} drift={f * 0.4} y={y} s={s} fill="#283b63" under="#b9696a" />)}
    </g>
  );
  if (layer === 'far') return <g><path d={ridge(680, 150, 14)} fill="#344a72" /><path d={ridge(750, 80, 5)} fill="#2d3f5f" /></g>;
  if (layer === 'mid') return (
    <g stroke={INK} strokeWidth="4" strokeLinejoin="round">
      <path d="M820 835 L860 650 Q1400 560 2300 610 V900 H2050 Q1960 700 1810 880 H1640 Q1520 680 1380 880 H1220 Q1100 710 990 850Z" fill="#4c566d" />
      <path d="M860 650 Q1400 560 2300 610 V645 Q1400 595 852 685Z" fill="#78809a" />
      {arr(42).map((i) => { const x = 880 + (i % 14) * 100 + Math.floor(i / 14) * 33, y = 690 - Math.sin(((i % 14) / 14) * 2.4) * 40 + Math.floor(i / 14) * 36; return <path key={`m${i}`} d={`M${x} ${y} h${50 + rand(i) * 30} m-12 0 v22`} fill="none" strokeWidth="2.5" strokeOpacity="0.55" />; })}
      <path d="M1000 668 l22 40 -14 26 20 44 M1900 640 l-16 34 20 30" fill="none" strokeWidth="3" />
      {arr(13).map((i) => <path key={i} d={`M${900 + i * 108} ${648 - Math.sin((i / 13) * 2.4) * 48} v-66 h34 v66`} fill="#566078" />)}
      <path d="M880 585 Q1400 500 2300 548" fill="none" stroke="#7b849d" strokeWidth="20" />
      {arr(5).map((i) => <ellipse key={i} cx={((i * 520 + f * 1.6) % 2600) - 200} cy={830 + (i % 2) * 30} rx="420" ry="45" fill="#a9bfe0" fillOpacity="0.2" strokeOpacity="0.2" stroke="none" />)}
    </g>
  );
  if (layer === 'ground') {
    const rows = [855, 880, 912, 952, 1002, 1066, 1146, 1250, 1380];
    return (
      <g stroke={INK} strokeLinejoin="round">
        <rect x="-900" y="852" width="5000" height="700" fill="#262a36" />
        {rows.slice(0, -1).map((y, r) => arr(34).map((i) => {
          const w = 130 + r * 18, x = -900 + i * w + (r % 2) * w * 0.5, h = rows[r + 1] - y, s = i * 13 + r;
          return <g key={`${r}-${i}`}>
            <path d={`M${x + 5} ${y + 3} L${x + w - 6} ${y + 5} L${x + w - 3 - rand(s) * 10} ${y + h - 3} L${x + 4 + rand(s + 1) * 9} ${y + h - 4}Z`} fill={['#5b6172', '#666b7a', '#515869', '#70717b'][Math.floor(rand(s + 2) * 4)]} strokeWidth="3" />
            <path d={`M${x + 14} ${y + 8} h${w * 0.55}`} stroke="#b59a86" strokeWidth="2.5" fillOpacity="0.7" strokeOpacity="0.7" />
            {rand(s + 3) > 0.7 && <path d={`M${x + w * 0.4} ${y + 4} l12 ${h * 0.4} -9 ${h * 0.25} 14 ${h * 0.3}`} fill="none" strokeWidth="2" />}
          </g>;
        }))}
        {arr(34).map((i) => <Grass key={i} x={-500 + rand(i + 11) * 3000} y={rows[1 + (i % 4)] + 5} s={0.35 + rand(i) * 0.25} f={f} c="#5c7444" seed={i} />)}
      </g>
    );
  }
  return (
    <g stroke={INK} strokeWidth="6" strokeLinejoin="round">
      <g transform="translate(290 0)">
      <path d="M-420 1120 V420 L-390 380 H-140 L-105 420 V1120Z" fill="#2c3040" />
      {arr(8).map((i) => <path key={i} d={`M-420 ${500 + i * 82} H-105 M${-340 + (i % 2) * 130} ${500 + i * 82} v82`} fill="none" strokeWidth="4" />)}
      <path d="M-105 430 V1110" stroke="#d98d58" />
      <path d="M-440 425 Q-390 340 -270 365 Q-150 340 -90 425 Q-130 455 -170 430 Q-190 490 -225 430 Q-300 455 -330 430 Q-360 470 -385 430Z" fill="#4b6338" />
      </g>
      {arr(7).map((i) => <Grass key={i} x={-140 + i * 400} y={1120} s={1.8} f={f} c="#26382e" seed={i + 9} />)}
    </g>
  );
};

export const Mist = ({ f, uid = '' }: { f: number; uid?: string }) => (
  <g>
    <radialGradient id={`mist${uid}`}><stop offset="0" stopColor="#c3d3ee" stopOpacity="0.3" /><stop offset="1" stopColor="#c3d3ee" stopOpacity="0" /></radialGradient>
    {arr(6).map((i) => <ellipse key={i} cx={((i * 430 + f * 2) % 2600) - 340} cy={850 + (i % 3) * 25} rx="450" ry="90" fill={`url(#mist${uid})`} />)}
  </g>
);

export const Rain = ({ f, n = 150, color = '#cfe3ee' }: { f: number; n?: number; color?: string }) => (
  <g stroke={color} strokeWidth="2.5" strokeLinecap="round">
    {arr(n).map((i) => {
      const x = ((((rand(i) * 2300 - f * 7) % 2300) + 2300) % 2300) - 150, y = ((rand(i + 500) * 1200 + f * (38 + rand(i + 2) * 12)) % 1200) - 80;
      return <path key={i} d={`M${x} ${y} l-7 ${32 + rand(i + 3) * 22}`} fillOpacity={0.18 + rand(i + 4) * 0.32} strokeOpacity={0.18 + rand(i + 4) * 0.32} />;
    })}
    {arr(34).map((i) => {
      const t = (f + Math.floor(rand(i) * 9)) % 9, k = Math.floor((f + Math.floor(rand(i) * 9)) / 9) * 37 + i;
      if (t > 4) return null;
      const x = rand(k) * 1920, y = 890 + rand(k + 1) * 180;
      return <path key={`s${i}`} d={`M${x - 3} ${y} l${-t * 3} ${-8 + t} M${x + 3} ${y} l${t * 3} ${-8 + t} M${x} ${y - 3} v-${6 - t}`} fillOpacity="0.7" strokeOpacity="0.7" />;
    })}
  </g>
);
