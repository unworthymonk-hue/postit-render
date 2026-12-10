import React from "react";
import { ThreeCanvas } from "@remotion/three";
import { useVideoConfig } from "remotion";
import {
  BandedBarrel3D,
  CampTent3D,
  CampfireWithLightPool3D,
  ConcentricMoon3D,
  LayeredPineTree3D,
  Matte3DMaterial,
  SlattedCrate3D,
  SteppedCliffBlock3D,
  seededRandom,
} from "./Matte3DWorldAndCamera";

type V3 = [number, number, number];

/** Shared ThreeCanvas wrapper: shadows on, background colour, depth fog. */
export const Stage: React.FC<{
  bg: string;
  fog?: [string, number, number];
  children: React.ReactNode;
}> = ({ bg, fog, children }) => {
  const { width, height } = useVideoConfig();
  return (
    <ThreeCanvas
      width={width}
      height={height}
      shadows
      camera={{ fov: 40, position: [0, 2, 10], near: 0.1, far: 160 }}
    >
      <color attach="background" args={[bg]} />
      {fog ? <fog attach="fog" args={fog} /> : null}
      {children}
    </ThreeCanvas>
  );
};

export const SceneLights: React.FC<{ mood: "day" | "night" }> = ({ mood }) => {
  const day = mood === "day";
  return (
    <>
      <ambientLight color={day ? "#FFF4E2" : "#7F93C0"} intensity={day ? 0.95 : 0.9} />
      <directionalLight
        position={day ? [6, 12, 8] : [-5, 12, 9]}
        color={day ? "#FFF1D6" : "#A9BEE8"}
        intensity={day ? 1.35 : 1.2}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-16}
        shadow-camera-right={16}
        shadow-camera-top={16}
        shadow-camera-bottom={-16}
        shadow-camera-near={0.5}
        shadow-camera-far={50}
        shadow-bias={-0.0004}
      />
    </>
  );
};

export const Ground3D: React.FC<{ color: string; radius?: number }> = ({ color, radius = 40 }) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
    <circleGeometry args={[radius, 40]} />
    <Matte3DMaterial color={color} />
  </mesh>
);

export const Boulder3D: React.FC<{ position: V3; scale?: number; color?: string }> = ({
  position,
  scale = 1,
  color = "#59616F",
}) => (
  <mesh
    position={[position[0], position[1] + 0.32 * scale, position[2]]}
    scale={scale}
    rotation={[0.3, 0.6, 0]}
    castShadow
    receiveShadow
  >
    <icosahedronGeometry args={[0.6, 0]} />
    <Matte3DMaterial color={color} />
  </mesh>
);

export const FenceRun3D: React.FC<{ from: V3; count: number; gap?: number }> = ({
  from,
  count,
  gap = 1.5,
}) => (
  <group position={from}>
    {Array.from({ length: count }).map((_, i) => (
      <mesh key={i} position={[i * gap, 0.55, 0]} castShadow receiveShadow>
        <boxGeometry args={[0.18, 1.1, 0.18]} />
        <Matte3DMaterial color="#5A4331" />
      </mesh>
    ))}
    {[0.45, 0.85].map((ry) => (
      <mesh key={ry} position={[((count - 1) * gap) / 2, ry, 0]} castShadow>
        <boxGeometry args={[(count - 1) * gap, 0.1, 0.09]} />
        <Matte3DMaterial color="#6B5039" />
      </mesh>
    ))}
  </group>
);

/** Faceted low-poly mountain row with snow caps (true 3D cones, not a flat backdrop). */
export const MountainRange3D: React.FC<{
  z: number;
  color: string;
  snow: string;
  count: number;
  spread: number;
  seed: number;
  heightBase?: number;
}> = ({ z, color, snow, count, spread, seed, heightBase = 7 }) => (
  <group>
    {Array.from({ length: count }).map((_, i) => {
      const x = (i / Math.max(1, count - 1) - 0.5) * spread;
      const h = heightBase + seededRandom(i * 7 + seed) * heightBase;
      const r = 5 + seededRandom(i * 13 + seed) * 3.5;
      const zz = z + seededRandom(i * 19 + seed) * 4;
      return (
        <group key={i} position={[x, 0, zz]}>
          <mesh position={[0, h / 2, 0]}>
            <coneGeometry args={[r, h, 5]} />
            <Matte3DMaterial color={color} />
          </mesh>
          <mesh position={[0, h * 0.8, 0]}>
            <coneGeometry args={[r * 0.28, h * 0.4, 5]} />
            <Matte3DMaterial color={snow} />
          </mesh>
        </group>
      );
    })}
  </group>
);

const CAMP_PINES: V3[] = [
  [-8, 0, -5], [-6.5, 0, -8], [-10, 0, -3.5], [7.5, 0, -6],
  [9.5, 0, -3], [2, 0, -9], [-2, 0, -10], [5, 0, -10.5],
];

export const CampSet: React.FC<{ backdrop?: boolean; groundRadius?: number }> = ({
  backdrop = true,
  groundRadius = 40,
}) => (
  <group>
    <Ground3D color="#A9B8A4" radius={groundRadius} />
    {backdrop && <MountainRange3D z={-36} color="#6F8794" snow="#DCE5EE" count={7} spread={80} seed={3} />}
    {backdrop && <MountainRange3D z={-27} color="#7E9788" snow="#E4ECF2" count={6} spread={66} seed={9} heightBase={5} />}
    <CampfireWithLightPool3D position={[0.5, 0, -0.8]} />
    <CampTent3D position={[-4.6, 0, -3.2]} rotationY={0.35} />
    <CampTent3D position={[5.0, 0, -3.8]} rotationY={-0.4} color="#A98E69" />
    <BandedBarrel3D position={[-2.9, 0, -2.0]} />
    <SlattedCrate3D position={[2.9, 0, -1.9]} />
    <SlattedCrate3D position={[2.9, 0.85, -1.9]} size={0.7} />
    <SlattedCrate3D position={[3.8, 0, -1.5]} size={0.7} />
    <Boulder3D position={[-5.8, 0, -0.6]} scale={0.9} />
    <Boulder3D position={[6.2, 0, 0.4]} scale={1.2} />
    {CAMP_PINES.map((p, i) => (
      <LayeredPineTree3D key={i} position={p} scale={0.9 + seededRandom(i + 40) * 0.5} foliageColor="#2E4A3A" />
    ))}
  </group>
);

const FORTRESS_WINDOWS: [number, number][] = [[-2.5, 4.2], [0, 4.2], [2.5, 4.2], [-1.2, 2.3], [1.2, 2.3]];

export const DistantFortress3D: React.FC<{ position: V3 }> = ({ position }) => (
  <group position={position}>
    <mesh position={[0, 3.5, 0]}>
      <boxGeometry args={[9, 7, 3.2]} />
      <Matte3DMaterial color="#232C43" />
    </mesh>
    {[-5.2, 5.2].map((tx) => (
      <group key={tx} position={[tx, 0, 0]}>
        <mesh position={[0, 5.5, 0]}>
          <cylinderGeometry args={[1.1, 1.2, 11, 6]} />
          <Matte3DMaterial color="#2A3450" />
        </mesh>
        <mesh position={[0, 12.1, 0]}>
          <coneGeometry args={[1.5, 2.2, 6]} />
          <Matte3DMaterial color="#2C3A55" />
        </mesh>
      </group>
    ))}
    {FORTRESS_WINDOWS.map(([wx, wy], i) => (
      <mesh key={i} position={[wx, wy, 1.64]}>
        <boxGeometry args={[0.5, 0.9, 0.08]} />
        <Matte3DMaterial color="#F6C46B" emissive="#FFB84A" emissiveIntensity={1.8} />
      </mesh>
    ))}
  </group>
);

/** Stepped 3D snow cliffs, distant glowing fortress, concentric moon, night mountains. */
export const CliffSet: React.FC<{ backdrop?: boolean; groundRadius?: number }> = ({
  backdrop = true,
  groundRadius = 70,
}) => (
  <group>
    <Ground3D color="#B8C4D6" radius={groundRadius} />
    {backdrop && <MountainRange3D z={-44} color="#20293F" snow="#6D7C9A" count={8} spread={110} seed={5} heightBase={9} />}
    {backdrop && <DistantFortress3D position={[-14, 0, -34]} />}
    {backdrop && <ConcentricMoon3D position={[6, 16, -62]} scale={2.4} />}
    <SteppedCliffBlock3D position={[-2.0, 0, -1.0]} size={[4.6, 1.3, 2.6]} />
    <SteppedCliffBlock3D position={[0.6, 0, -2.8]} size={[3.4, 2.5, 2.6]} />
    <SteppedCliffBlock3D position={[3.4, 0, -4.5]} size={[4.4, 3.7, 2.6]} />
    <LayeredPineTree3D position={[-8.5, 0, -4]} scale={1.1} />
    <LayeredPineTree3D position={[-11, 0, -8]} scale={1.3} />
    <LayeredPineTree3D position={[9, 0, -2]} scale={1.0} />
    <LayeredPineTree3D position={[11.5, 0, -7]} scale={1.2} />
  </group>
);

/** Snowy forest clearing: pines, fence run, boulders. */
export const ClearingSet: React.FC<{ backdrop?: boolean; groundRadius?: number }> = ({
  backdrop = true,
  groundRadius = 40,
}) => (
  <group>
    <Ground3D color="#C7D1DE" radius={groundRadius} />
    {backdrop && <MountainRange3D z={-36} color="#26304A" snow="#7586A6" count={7} spread={90} seed={11} heightBase={8} />}
    {[
      [-7, 0, -4], [-9.5, 0, -7], [7.5, 0, -5], [9, 0, -8], [-4, 0, -10], [4, 0, -11], [0, 0, -13],
    ].map((p, i) => (
      <LayeredPineTree3D key={i} position={p as V3} scale={1 + seededRandom(i + 70) * 0.4} />
    ))}
    <FenceRun3D from={[-6.5, 0, -3.2]} count={5} />
    <Boulder3D position={[-4.5, 0, -1.8]} scale={1.2} color="#5E6877" />
    <Boulder3D position={[4.8, 0, -2.2]} scale={1.0} color="#5E6877" />
  </group>
);
