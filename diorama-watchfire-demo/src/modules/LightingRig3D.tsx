import React from "react";
import { useCurrentFrame } from "remotion";
const LocalMatte3D: React.FC<{
  color: string;
  emissive?: string;
  emissiveIntensity?: number;
}> = ({ color, emissive = "#000000", emissiveIntensity = 0 }) => (
  <meshStandardMaterial
    color={color}
    emissive={emissive}
    emissiveIntensity={emissiveIntensity}
    roughness={0.93}
    metalness={0.0}
    flatShading
  />
);

export type LightingMood =
  | "twilight_camp"
  | "midnight_snow"
  | "golden_sunset"
  | "stormy_overcast"
  | "cozy_interior";

const LIGHTING_PRESETS: Record<
  LightingMood,
  {
    hemiSky: string;
    hemiGround: string;
    hemiInt: number;
    keyColor: string;
    keyInt: number;
    keyPos: [number, number, number];
    rimColor: string;
    rimInt: number;
    rimPos: [number, number, number];
  }
> = {
  twilight_camp: {
    hemiSky: "#4B628E",
    hemiGround: "#1C1B24",
    hemiInt: 0.36,
    keyColor: "#89A9DB",
    keyInt: 0.72,
    keyPos: [-8, 12, 8],
    rimColor: "#9ABAE8",
    rimInt: 0.58,
    rimPos: [6, 7, -10],
  },
  midnight_snow: {
    hemiSky: "#4A5E8A",
    hemiGround: "#1E2536",
    hemiInt: 0.42,
    keyColor: "#A5C0EC",
    keyInt: 0.92,
    keyPos: [-9, 14, 9],
    rimColor: "#8BAEE6",
    rimInt: 0.65,
    rimPos: [7, 8, -11],
  },
  golden_sunset: {
    hemiSky: "#7D5B78",
    hemiGround: "#2E2220",
    hemiInt: 0.44,
    keyColor: "#FFB46E",
    keyInt: 1.35,
    keyPos: [12, 8, 7],
    rimColor: "#FFD7A6",
    rimInt: 0.7,
    rimPos: [-8, 6, -9],
  },
  stormy_overcast: {
    hemiSky: "#5A6F82",
    hemiGround: "#252B2E",
    hemiInt: 0.46,
    keyColor: "#9DB5C9",
    keyInt: 0.85,
    keyPos: [-7, 13, 7],
    rimColor: "#C5DBE8",
    rimInt: 0.52,
    rimPos: [8, 6, -9],
  },
  cozy_interior: {
    hemiSky: "#4F3B32",
    hemiGround: "#1F1612",
    hemiInt: 0.32,
    keyColor: "#FFC685",
    keyInt: 0.8,
    keyPos: [5, 8, 6],
    rimColor: "#6B86B0",
    rimInt: 0.42,
    rimPos: [-6, 5, -7],
  },
};

/**
 * 4-Light Cinema Rig (Hemisphere Fill + Calibrated Shadow Key + Rim Separation)
 * Note: Import LocalMatte3D from your project's src/world/Matte3DWorldKit when copying into a project.
 */
export const CinematicLightingRig: React.FC<{ mood: LightingMood }> = ({ mood }) => {
  const p = LIGHTING_PRESETS[mood];
  return (
    <>
      <hemisphereLight args={[p.hemiSky, p.hemiGround, p.hemiInt]} />
      <directionalLight
        position={p.keyPos}
        color={p.keyColor}
        intensity={p.keyInt}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-near={1}
        shadow-camera-far={45}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
        shadow-bias={-0.0005}
      />
      <directionalLight position={p.rimPos} color={p.rimColor} intensity={p.rimInt} />
    </>
  );
};

/**
 * Motivated Warm Campfire with Real Flickering PointLight + Ground Glow Pool
 * Shines warm 2300K orange light onto surrounding 2D characters and 3D crates/tents!
 */
export const CampfireWithLightPool3D: React.FC<{
  position: [number, number, number];
  intensity?: number;
}> = ({ position, intensity = 6.8 }) => {
  const frame = useCurrentFrame();
  const flicker = 1 + Math.sin(frame * 0.62) * 0.14 + Math.cos(frame * 1.07) * 0.08;

  return (
    <group position={position}>
      {/* Crossed Logs */}
      <mesh position={[0, 0.09, 0]} rotation={[0, 0.5, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.08, 0.09, 0.9, 6]} />
        <LocalMatte3D color="#462F20" />
      </mesh>
      <mesh position={[0, 0.09, 0]} rotation={[0, -0.7, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.08, 0.09, 0.9, 6]} />
        <LocalMatte3D color="#462F20" />
      </mesh>
      {/* Stone Ring */}
      {Array.from({ length: 7 }).map((_, i) => {
        const a = (i * Math.PI * 2) / 7;
        return (
          <mesh key={i} position={[Math.cos(a) * 0.45, 0.08, Math.sin(a) * 0.45]}>
            <dodecahedronGeometry args={[0.13, 0]} />
            <LocalMatte3D color="#4C525E" />
          </mesh>
        );
      })}
      {/* Flickering Low-Poly Flame Cones */}
      <mesh position={[0, 0.36 * flicker, 0]} scale={[1, flicker, 1]}>
        <coneGeometry args={[0.27, 0.68, 5]} />
        <LocalMatte3D color="#F27A24" emissive="#FF6A00" emissiveIntensity={1.9} />
      </mesh>
      <mesh position={[0, 0.28 * flicker, 0.02]} scale={[0.7, flicker * 0.9, 0.7]}>
        <coneGeometry args={[0.18, 0.46, 5]} />
        <LocalMatte3D color="#FFE184" emissive="#FFD059" emissiveIntensity={2.3} />
      </mesh>
      {/* Warm Ground Light Pool Decal */}
      <mesh position={[0, 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[2.35 * (0.97 + flicker * 0.03), 28]} />
        <meshBasicMaterial color="#FFA94D" transparent opacity={0.28} />
      </mesh>
      <mesh position={[0, 0.024, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[1.15 * (0.97 + flicker * 0.03), 24]} />
        <meshBasicMaterial color="#FFD07A" transparent opacity={0.34} />
      </mesh>
      {/* Real Warm Three.js PointLight */}
      <pointLight
        position={[0, 0.95, 0]}
        color="#FF9436"
        intensity={intensity * flicker}
        distance={13.5}
        decay={1.65}
        castShadow
      />
    </group>
  );
};
