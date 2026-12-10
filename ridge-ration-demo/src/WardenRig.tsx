import React from 'react';

const INK = '#0e0e12';

/**
 * Towering Bridge Warden. Drawn in the 600x1000 model-sheet space; head is intentionally
 * cropped (collar only) for low-angle shots. staffLift pulls the staff arm and staff up
 * (negative = up) so a damped slam can be keyed.
 */
export const WardenRig: React.FC<{
  x: number;
  groundY: number;
  scale: number;
  staffLift: number;
  breathe: number;
  sway: number;
}> = ({x, groundY, scale, staffLift, breathe, sway}) => {
  const hy = 530 + staffLift;
  return (
    <g transform={`translate(${x - 300 * scale},${groundY - 872 * scale}) scale(${scale})`}>
      <ellipse cx={300} cy={876} rx={190} ry={20} fill="#000" opacity={0.4} />
      <g transform={`rotate(${sway},300,872)`} stroke={INK} strokeLinejoin="round" strokeLinecap="round">
        {/* tattered cloak with 2-4f lag handled by sway */}
        <path
          d="M150 120 q-40 300 -20 560 l40 40 l20 -30 l30 36 l30 -40 l30 38 l40 -34 l30 30 l20 -40 q20 -280 -18 -560z"
          fill="#23252b"
          strokeWidth={3.4}
        />
        <path d="M200 620 l-10 250 l86 0 l14 -250z" fill="#2c2e35" strokeWidth={3.4} />
        <path d="M300 620 l10 250 l90 0 l-22 -250z" fill="#2c2e35" strokeWidth={3.4} />
        <path d="M214 700 q10 8 40 0 M320 704 q16 8 48 0" fill="none" strokeWidth={1.6} />
        <path d="M176 874 q0 -20 22 -22 l84 0 q18 6 12 34 l-6 20 l-110 0 q-6 -8 -2 -32z" fill="#4a3426" strokeWidth={3.4} />
        <path d="M300 878 q-2 -22 20 -26 l84 0 q20 8 14 34 l-4 20 l-110 0 q-6 -8 -4 -28z" fill="#4a3426" strokeWidth={3.4} />
        <g transform={`translate(0,${breathe})`}>
          <path d="M160 110 q140 -50 280 0 q14 220 10 520 l-300 0 q-6 -300 10 -520z" fill="#31333b" strokeWidth={3.6} />
          <path d="M300 110 l0 520" strokeWidth={2} fill="none" />
          <rect x={170} y={520} width={260} height={34} fill="#4c3a28" strokeWidth={3} />
          <rect x={290} y={524} width={24} height={26} fill="#b7a15a" strokeWidth={2.4} />
          <path d="M200 200 q40 40 90 20 M330 260 q40 30 80 10 M210 360 q50 30 100 6 M340 420 q30 20 70 4" fill="none" strokeWidth={1.5} />
          <path d="M160 110 q140 -50 280 0 l-14 34 q-126 -34 -252 0z" fill="#3e4049" strokeWidth={2.6} />
          <path d="M236 40 q64 -34 128 0 l24 76 q-88 -30 -176 0z" fill="#25272d" strokeWidth={3.2} />
        </g>
        {/* idle arm */}
        <path d="M164 130 q-46 90 -34 250 l46 6 q-4 -130 26 -230z" fill="#35373f" strokeWidth={3.4} />
        <path d="M130 386 l-6 150 l38 -4 l4 -148z" fill="#35373f" strokeWidth={3.4} />
        <path d="M122 530 q-6 40 12 52 l36 -4 q14 -26 0 -52z" fill="#1d1d22" strokeWidth={3} />
        {/* staff arm: stretchy sleeve follows the hand */}
        <path d={`M418 130 Q484 150 472 ${hy} L424 ${hy} Q446 280 418 130Z`} fill="#35373f" strokeWidth={3.4} />
        <path d={`M422 ${hy - 6} q-6 40 14 52 l36 -4 q12 -26 -2 -52z`} fill="#1d1d22" strokeWidth={3} />
        {/* iron staff */}
        <g transform={`translate(0,${staffLift})`}>
          <rect x={452} y={320} width={14} height={560} rx={5} fill="#5b5f66" strokeWidth={3} />
          <path d="M440 320 l38 0 l-6 -26 l-26 0z" fill="#7b7f87" strokeWidth={3} />
          <path d="M452 400 l14 0 M452 560 l14 0 M452 720 l14 0" strokeWidth={2.6} fill="none" />
        </g>
      </g>
      <path d="M170 150 q-20 120 -6 380" fill="none" stroke="#6fa8c8" strokeWidth={4} opacity={0.5} />
      <path d="M432 150 q20 120 8 380" fill="none" stroke="#e8a652" strokeWidth={4} opacity={0.55} />
    </g>
  );
};
