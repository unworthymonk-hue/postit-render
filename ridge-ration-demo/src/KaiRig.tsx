import React from 'react';
import {ARM_L1, ARM_L2, KaiPose, Mouth, SHOULDER} from './poses';

const INK = '#1b1410';
const SKIN = '#eaae7c';
const SKIN_D = '#d89a68';
const JACKET = '#76773f';
const JACKET_D = '#5d5f35';
const JACKET_L = '#8a8a4c';
const PANTS = '#6b6c3d';
const PANTS_D = '#55562f';
const BOOT = '#3a2a1e';

/** Pelvis-to-ground distance in rig units. */
export const KAI_GROUND = 192;

const Limb: React.FC<{len: number; w: number; fill: string; sw?: number}> = ({
  len,
  w,
  fill,
  sw = 3,
}) => (
  <rect
    x={-w / 2}
    y={-w / 2}
    width={w}
    height={len + w}
    rx={w / 2}
    fill={fill}
    stroke={INK}
    strokeWidth={sw}
  />
);

const Leg: React.FC<{
  hx: number;
  thigh: number;
  shin: number;
  foot: number;
  dark?: boolean;
}> = ({hx, thigh, shin, foot, dark}) => {
  const c = dark ? PANTS_D : PANTS;
  return (
    <g transform={`translate(${hx},0) rotate(${thigh})`}>
      <Limb len={92} w={34} fill={c} />
      <path d="M-8 30 q8 4 16 0 M-6 70 q8 3 14 0" stroke={INK} strokeWidth={1.4} fill="none" />
      <g transform={`translate(0,92) rotate(${shin})`}>
        <Limb len={88} w={28} fill={c} />
        <path d="M-9 40 q9 5 18 0" stroke={INK} strokeWidth={1.3} fill="none" />
        <g transform={`translate(0,88) rotate(${foot})`}>
          <path
            d="M-15 -6 q0 -9 11 -9 l14 0 q8 6 32 9 q9 4 7 17 l-62 0 q-5 -8 -2 -17z"
            fill={BOOT}
            stroke={INK}
            strokeWidth={3.2}
          />
          <path d="M-17 12 l62 0" stroke="#150d08" strokeWidth={5} strokeLinecap="round" />
          <path d="M-4 -8 l16 0 M0 -2 l18 0" stroke="#6b4c34" strokeWidth={1.4} />
        </g>
      </g>
    </g>
  );
};

const MouthShape: React.FC<{m: Mouth; puff: number}> = ({m}) => {
  switch (m) {
    case 'wide_open':
      return (
        <path
          d="M-11 -2 Q0 -3 11 -2 Q10 15 0 15 Q-10 15 -11 -2Z"
          fill="#5a1f1a"
          stroke={INK}
          strokeWidth={2.6}
        />
      );
    case 'narrow_open':
      return <ellipse rx={9} ry={4.2} fill="#5a1f1a" stroke={INK} strokeWidth={2.4} />;
    case 'round_o':
      return <ellipse rx={6} ry={8} fill="#5a1f1a" stroke={INK} strokeWidth={2.6} />;
    case 'bite_closed':
      return <path d="M-12 0 Q0 -5 12 0" fill="none" stroke={INK} strokeWidth={3.4} strokeLinecap="round" />;
    case 'chew_mid':
      return <ellipse rx={8} ry={3} fill="#5a1f1a" stroke={INK} strokeWidth={2.4} />;
    case 'closed':
      return <path d="M-10 0 Q0 4 10 0" fill="none" stroke={INK} strokeWidth={3} strokeLinecap="round" />;
    default:
      return <path d="M-9 2 Q0 -3 9 2" fill="none" stroke={INK} strokeWidth={3} strokeLinecap="round" />;
  }
};

const Hand: React.FC<{pose: KaiPose; isR: boolean}> = ({pose, isR}) => {
  const open = isR && pose.handR === 'open';
  const grip = isR && pose.handR === 'grip';
  return (
    <g>
      {isR && pose.ration !== 'none' && (
        <g transform="translate(14,-6) rotate(68)">
          <rect
            x={pose.ration === 'whole' ? -24 : -18}
            y={-11}
            width={pose.ration === 'whole' ? 54 : 40}
            height={22}
            rx={10}
            fill="#d9a35c"
            stroke={INK}
            strokeWidth={2.8}
          />
          <path d="M-14 -4 q14 -5 28 0 M-14 5 q14 5 28 0" stroke={INK} strokeWidth={1.3} fill="none" />
          <path
            d="M-22 -10 q-6 10 0 20 M26 -10 q6 10 0 20"
            stroke={INK}
            strokeWidth={2}
            fill="#cdb98c"
          />
        </g>
      )}
      {isR && pose.coin && (
        <g transform={`translate(${open ? 6 : 12},${open ? -20 : -8})`}>
          <circle r={13} fill="#d6a531" stroke={INK} strokeWidth={2.6} />
          <circle r={8.5} fill="none" stroke={INK} strokeWidth={1.3} />
          <path d="M-7 -5 q6 -6 12 -2" fill="none" stroke="#fff3b0" strokeWidth={2.6} opacity={0.9} />
        </g>
      )}
      <circle r={12} fill={SKIN} stroke={INK} strokeWidth={2.6} />
      {open ? (
        <path d="M-9 8 q-2 10 0 16 M-3 10 q0 12 1 18 M4 10 q2 12 4 16 M10 6 q8 4 10 10" stroke={INK} strokeWidth={2.2} fill="none" strokeLinecap="round" />
      ) : grip ? (
        <path d="M-8 6 q8 8 16 0 M-7 0 q8 7 15 0 M12 -4 q6 -2 8 4" stroke={INK} strokeWidth={2} fill="none" strokeLinecap="round" />
      ) : (
        <path d="M8 2 q8 -2 9 6 M-8 8 q8 6 16 0" stroke={INK} strokeWidth={1.8} fill="none" strokeLinecap="round" />
      )}
      {isR && pose.crumbs > 0 && (
        <g fill="#d9a35c" stroke={INK} strokeWidth={1}>
          {[0, 1, 2].map((i) => (
            <circle
              key={i}
              cx={10 + i * 7 + pose.crumbs * 10}
              cy={-14 + pose.crumbs * (14 + i * 6)}
              r={2.4 - i * 0.4}
              opacity={1 - pose.crumbs}
            />
          ))}
        </g>
      )}
    </g>
  );
};

const Arm: React.FC<{u: number; fo: number; pose: KaiPose; isR: boolean}> = ({u, fo, pose, isR}) => {
  const fill = isR ? '#7b7c44' : JACKET_D;
  return (
    <g transform={`translate(${SHOULDER.x},${SHOULDER.y}) rotate(${u})`}>
      <Limb len={ARM_L1} w={26} fill={fill} />
      <path d="M-9 30 q9 5 18 0" stroke={INK} strokeWidth={1.4} fill="none" />
      <g transform={`translate(0,${ARM_L1}) rotate(${fo})`}>
        <Limb len={ARM_L2} w={22} fill={fill} />
        <path d="M-8 52 q8 4 16 0" stroke={INK} strokeWidth={1.4} fill="none" />
        <g transform={`translate(0,${ARM_L2 + 8})`}>
          <Hand pose={pose} isR={isR} />
        </g>
      </g>
    </g>
  );
};

export const KaiRig: React.FC<{
  pose: KaiPose;
  x: number;
  groundY: number;
  scale: number;
  rim?: number;
}> = ({pose, x, groundY, scale, rim = 0}) => {
  const py = groundY - KAI_GROUND * scale + pose.pelvisY * scale;
  const eyeRy = 14 * (1 - 0.5 * pose.narrow);
  const ex = pose.pupilX * 4;
  const ey = pose.pupilY * 4;
  return (
    <g>
      <ellipse
        cx={x + 12 * scale}
        cy={groundY + 4}
        rx={(76 - pose.pelvisY) * scale}
        ry={11 * scale}
        fill="#000"
        opacity={0.35}
      />
      <g transform={`translate(${x},${py}) scale(${scale})`}>
        <Leg hx={-4} thigh={pose.thighR} shin={pose.shinR} foot={pose.footR} dark />
        <Leg hx={6} thigh={pose.thighL} shin={pose.shinL} foot={pose.footL} />
        <rect x={-34} y={-16} width={72} height={20} rx={8} fill="#3b2a1a" stroke={INK} strokeWidth={3} />
        {/* torso */}
        <g transform={`translate(0,-4) rotate(${pose.lean}) scale(1,${1 + pose.breathe})`}>
          <g transform={`translate(-30,-120) rotate(${pose.packLag})`}>
            <rect x={-50} y={-34} width={52} height={96} rx={12} fill="#6b6a3c" stroke={INK} strokeWidth={3.2} />
            <rect x={-44} y={-6} width={26} height={38} rx={5} fill="#55542f" stroke={INK} strokeWidth={1.6} />
            <ellipse cx={-24} cy={-36} rx={28} ry={13} fill="#4b5a35" stroke={INK} strokeWidth={3} />
            <rect x={-54} y={52} width={60} height={14} rx={7} fill="#8a7a50" stroke={INK} strokeWidth={2.4} />
          </g>
          <Arm u={pose.armLU} fo={pose.armLF} pose={pose} isR={false} />
          <path
            d="M-34 0 L-38 -90 Q-36 -140 -10 -150 L24 -150 Q42 -138 40 -90 L36 0 Z"
            fill={JACKET}
            stroke={INK}
            strokeWidth={3.4}
            strokeLinejoin="round"
          />
          <path d="M-12 -150 Q6 -126 26 -150 L18 -132 Q6 -120 -4 -132Z" fill={JACKET_L} stroke={INK} strokeWidth={2.2} />
          <path d="M4 -128 L5 -4" stroke={INK} strokeWidth={1.6} fill="none" />
          <rect x={-22} y={-62} width={22} height={22} rx={3} fill={JACKET_D} stroke={INK} strokeWidth={1.7} />
          <path d="M-22 -100 q10 6 22 0 M-12 -30 q12 5 24 0 M14 -96 q8 4 16 0" fill="none" stroke={INK} strokeWidth={1.3} />
          <path d="M26 -140 q12 60 8 138" fill="none" stroke="#4a4b28" strokeWidth={9} opacity={0.3} />
          {/* head */}
          <g transform={`translate(10,-150) rotate(${pose.headTilt})`}>
            <rect x={-9} y={-14} width={18} height={24} rx={7} fill={SKIN_D} stroke={INK} strokeWidth={2.6} />
            <g transform="translate(8,-84)">
              <circle r={72} fill={SKIN} stroke={INK} strokeWidth={3.6} />
              <g transform={`rotate(${pose.hairLag},-58,-30)`}>
                <ellipse cx={-62} cy={-44} rx={17} ry={14} fill="#3a2a1c" stroke={INK} strokeWidth={3} />
              </g>
              <path
                d="M-72 0 A72 72 0 0 1 28 -66 Q-10 -50 -38 -24 Q-58 -16 -72 0 Z"
                fill="#3a2a1c"
                stroke={INK}
                strokeWidth={3.4}
                strokeLinejoin="round"
              />
              <path d="M-40 -52 q24 -16 54 -14 M-56 -26 q12 -10 26 -12" fill="none" stroke="#5a4430" strokeWidth={1.5} />
              <ellipse cx={42} cy={18} rx={22 * (1 + pose.cheekPuff * 2)} ry={12 * (1 + pose.cheekPuff)} fill="#e98a7a" opacity={0.55} />
              {pose.blink ? (
                <>
                  <path d="M28 -4 q10 5 20 0" stroke={INK} strokeWidth={3.4} fill="none" strokeLinecap="round" />
                  <path d="M-8 -2 q9 5 18 0" stroke={INK} strokeWidth={3.4} fill="none" strokeLinecap="round" />
                </>
              ) : (
                <>
                  <g transform={`translate(${ex},${ey})`}>
                    <ellipse cx={38} cy={-2} rx={10} ry={eyeRy} fill="#14100c" />
                    <circle cx={42} cy={-7} r={3.4} fill="#fff" />
                    <ellipse cx={2} cy={0} rx={9} ry={eyeRy - 1} fill="#14100c" />
                    <circle cx={6} cy={-5} r={3} fill="#fff" />
                  </g>
                  {pose.narrow > 0.05 && (
                    <path
                      d={`M26 ${-16 + pose.narrow * 6} L50 ${-12 + pose.narrow * 6} M-10 ${-14 + pose.narrow * 6} L14 ${-12 + pose.narrow * 6}`}
                      stroke={INK}
                      strokeWidth={3}
                      strokeLinecap="round"
                    />
                  )}
                </>
              )}
              <g transform={`translate(0,${-pose.browLift})`}>
                <path
                  d={`M28 ${-26 + pose.browFurrow * 4} Q42 ${-34} 56 ${-24 - pose.browFurrow * 4}`}
                  fill="none"
                  stroke={INK}
                  strokeWidth={7}
                  strokeLinecap="round"
                />
                <path
                  d={`M-12 ${-24 + pose.browFurrow * 4} Q2 ${-32} 16 ${-24 - pose.browFurrow * 3}`}
                  fill="none"
                  stroke={INK}
                  strokeWidth={6.5}
                  strokeLinecap="round"
                />
              </g>
              <g transform="translate(44,36)">
                <MouthShape m={pose.mouth} puff={pose.cheekPuff} />
              </g>
              {rim > 0 && (
                <path
                  d="M52 -50 A72 72 0 0 1 70 12"
                  fill="none"
                  stroke="#ffcf7e"
                  strokeWidth={5}
                  strokeLinecap="round"
                  opacity={rim}
                />
              )}
            </g>
          </g>
          <Arm u={pose.armRU} fo={pose.armRF} pose={pose} isR />
        </g>
      </g>
    </g>
  );
};
