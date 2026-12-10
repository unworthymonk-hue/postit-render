import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

/**
 * Pure deterministic PRNG (NEVER use Math.random() in Remotion + Three.js!)
 */
export function seededRandom(seed: number): number {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
}

/**
 * Matte Storybook 3D Material Preset (Zero Plastic CGI Shine)
 */
export const Matte3DMaterial: React.FC<{
  color: string;
  emissive?: string;
  emissiveIntensity?: number;
  transparent?: boolean;
  opacity?: number;
}> = ({
  color,
  emissive = "#000000",
  emissiveIntensity = 0,
  transparent = false,
  opacity = 1,
}) => (
  <meshStandardMaterial
    color={color}
    emissive={emissive}
    emissiveIntensity={emissiveIntensity}
    roughness={0.93}
    metalness={0.0}
    flatShading
    transparent={transparent}
    opacity={opacity}
  />
);

export interface Dynamic3DCameraProps {
  durationInFrames: number;
  fromPos: [number, number, number];
  toPos: [number, number, number];
  fromLookAt: [number, number, number];
  toLookAt: [number, number, number];
  /** Gentle camera orbit angle arc (degrees) around the lookAt point */
  orbitArcDeg?: number;
  /** Subtle organic handheld micro-drift so the lens always breathes */
  handheldStrength?: number;
  /** Frame numbers where damped 3D impact shakes fire (staff slam, thunder, step) */
  impactFrames?: number[];
  shakeIntensity?: number;
  fov?: number;
}

/**
 * Deterministic Dynamic 3D Cinema Camera Rig
 * - Supports 3D Dolly, Truck Tracking, Crane Tilt-Up, Clamped Orbit Arcs, Handheld Drift, and Impact Shake
 * - Computed 100% deterministically from useCurrentFrame() (zero useFrame drift during local parallel render)
 */
export const Dynamic3DCameraRig: React.FC<Dynamic3DCameraProps> = ({
  durationInFrames,
  fromPos,
  toPos,
  fromLookAt,
  toLookAt,
  orbitArcDeg = 0,
  handheldStrength = 0.035,
  impactFrames = [],
  shakeIntensity = 0.14,
  fov = 40,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { camera } = useThree();

  const t = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.25, 0.1, 0.25, 1),
  });

  const lx = interpolate(t, [0, 1], [fromLookAt[0], toLookAt[0]]);
  const ly = interpolate(t, [0, 1], [fromLookAt[1], toLookAt[1]]);
  const lz = interpolate(t, [0, 1], [fromLookAt[2], toLookAt[2]]);

  let cx = interpolate(t, [0, 1], [fromPos[0], toPos[0]]);
  let cy = interpolate(t, [0, 1], [fromPos[1], toPos[1]]);
  let cz = interpolate(t, [0, 1], [fromPos[2], toPos[2]]);

  // Apply gentle orbital arc around the lookAt target
  if (orbitArcDeg !== 0) {
    const arcRad = ((orbitArcDeg * (t - 0.5)) * Math.PI) / 180;
    const relX = cx - lx;
    const relZ = cz - lz;
    cx = lx + relX * Math.cos(arcRad) - relZ * Math.sin(arcRad);
    cz = lz + relX * Math.sin(arcRad) + relZ * Math.cos(arcRad);
  }

  // Organic handheld micro-drift
  const driftX = Math.sin(frame / (fps * 0.85)) * handheldStrength;
  const driftY = Math.cos(frame / (fps * 1.15)) * (handheldStrength * 0.75);

  // Damped 3D XY impact shake
  let shakeX = 0;
  let shakeY = 0;
  for (const imp of impactFrames) {
    const dt = frame - imp;
    if (dt >= 0 && dt <= 12) {
      const decay = Math.exp(-dt * 0.36);
      shakeX += decay * Math.sin(dt * 2.9) * shakeIntensity;
      shakeY += decay * Math.cos(dt * 3.7) * shakeIntensity;
    }
  }

  if (camera instanceof THREE.PerspectiveCamera) {
    camera.fov = fov;
    camera.updateProjectionMatrix();
  }
  camera.position.set(cx + driftX + shakeX, cy + driftY + shakeY, cz);
  camera.lookAt(lx, ly, lz);

  return null;
};

/**
 * 3D Matte Layered Pine Tree (Optional snow caps matching reference style)
 */
export const LayeredPineTree3D: React.FC<{
  position: [number, number, number];
  scale?: number;
  snowy?: boolean;
  foliageColor?: string;
}> = ({ position, scale = 1, snowy = true, foliageColor = "#1F3038" }) => (
  <group position={position} scale={scale}>
    {/* Trunk */}
    <mesh position={[0, 0.55, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.14, 0.2, 1.1, 6]} />
      <Matte3DMaterial color="#3B2B22" />
    </mesh>
    {/* 3 Stacked Faceted Cone Tiers */}
    {[
      { y: 1.55, r: 1.15, h: 1.55 },
      { y: 2.5, r: 0.9, h: 1.4 },
      { y: 3.35, r: 0.62, h: 1.25 },
    ].map((tier, idx) => (
      <group key={idx} position={[0, tier.y, 0]}>
        <mesh castShadow receiveShadow>
          <coneGeometry args={[tier.r, tier.h, 6]} />
          <Matte3DMaterial color={foliageColor} />
        </mesh>
        {snowy && (
          <mesh position={[0, tier.h * 0.14, 0]} castShadow>
            <coneGeometry args={[tier.r * 0.84, tier.h * 0.72, 6]} />
            <Matte3DMaterial color="#B7C4D6" />
          </mesh>
        )}
      </group>
    ))}
  </group>
);

/**
 * 3D Stepped Cliff Block with Overhanging Snow/Moss Cap & Hanging Icicles
 */
export const SteppedCliffBlock3D: React.FC<{
  position: [number, number, number];
  size: [number, number, number];
  rockColor?: string;
  capColor?: string;
  hasIcicles?: boolean;
}> = ({
  position,
  size,
  rockColor = "#2A3244",
  capColor = "#B6C2D4",
  hasIcicles = true,
}) => {
  const [w, h, d] = size;
  return (
    <group position={position}>
      {/* Main Matte Rock Block */}
      <mesh position={[0, h / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[w, h, d]} />
        <Matte3DMaterial color={rockColor} />
      </mesh>
      {/* Top Snow/Moss Cap */}
      <mesh position={[0, h + 0.08, 0]} castShadow receiveShadow>
        <boxGeometry args={[w + 0.12, 0.18, d + 0.12]} />
        <Matte3DMaterial color={capColor} />
      </mesh>
      {/* Hanging Low-Poly Icicles along front lip */}
      {hasIcicles &&
        [-0.35, -0.05, 0.28].map((frac, idx) => (
          <mesh
            key={idx}
            position={[w * frac, h - 0.12, d / 2 + 0.05]}
            rotation={[Math.PI, 0, 0]}
          >
            <coneGeometry args={[0.055, 0.28 + (idx % 2) * 0.12, 4]} />
            <Matte3DMaterial color="#CBD7E8" />
          </mesh>
        ))}
    </group>
  );
};

/**
 * 3D Non-Living Camp Props: A-Frame Tent, Banded Barrel, Slatted Wooden Crate
 */
export const CampTent3D: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  color?: string;
}> = ({ position, rotationY = 0, color = "#B99A73" }) => (
  <group position={position} rotation={[0, rotationY, 0]}>
    <mesh position={[0, 1.1, 0]} rotation={[0, Math.PI / 4, 0]} castShadow receiveShadow>
      <coneGeometry args={[1.65, 2.2, 4]} />
      <Matte3DMaterial color={color} />
    </mesh>
    {/* Dark doorway flap */}
    <mesh position={[0, 0.65, 0.92]} rotation={[-0.45, 0, 0]}>
      <coneGeometry args={[0.45, 1.25, 3]} />
      <Matte3DMaterial color="#2C241E" />
    </mesh>
  </group>
);

export const BandedBarrel3D: React.FC<{ position: [number, number, number] }> = ({
  position,
}) => (
  <group position={position}>
    <mesh position={[0, 0.48, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.36, 0.34, 0.96, 10]} />
      <Matte3DMaterial color="#6D4B32" />
    </mesh>
    {[0.24, 0.72].map((by, i) => (
      <mesh key={i} position={[0, by, 0]}>
        <cylinderGeometry args={[0.375, 0.375, 0.08, 10]} />
        <Matte3DMaterial color="#343A42" />
      </mesh>
    ))}
  </group>
);

export const SlattedCrate3D: React.FC<{
  position: [number, number, number];
  size?: number;
}> = ({ position, size = 0.85 }) => (
  <group position={position}>
    <mesh position={[0, size / 2, 0]} castShadow receiveShadow>
      <boxGeometry args={[size, size, size]} />
      <Matte3DMaterial color="#8E6743" />
    </mesh>
    <mesh position={[0, size / 2, 0]}>
      <boxGeometry args={[size * 0.86, size * 0.86, size + 0.03]} />
      <Matte3DMaterial color="#795536" />
    </mesh>
  </group>
);

/**
 * 3D Practical Campfire with Flickering Warm Point Light + Circular Ground Light Pool
 */
export const CampfireWithLightPool3D: React.FC<{
  position: [number, number, number];
}> = ({ position }) => {
  const frame = useCurrentFrame();
  const flicker = 1 + Math.sin(frame * 0.65) * 0.14 + Math.cos(frame * 1.1) * 0.08;

  return (
    <group position={position}>
      {/* Crossed Logs */}
      <mesh position={[0, 0.1, 0]} rotation={[0, 0.5, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.08, 0.09, 0.85, 6]} />
        <Matte3DMaterial color="#4A3222" />
      </mesh>
      <mesh position={[0, 0.1, 0]} rotation={[0, -0.7, Math.PI / 2]} castShadow>
        <cylinderGeometry args={[0.08, 0.09, 0.85, 6]} />
        <Matte3DMaterial color="#4A3222" />
      </mesh>
      {/* Low-Poly Emissive Flame Cones */}
      <mesh position={[0, 0.35 * flicker, 0]} scale={[1, flicker, 1]}>
        <coneGeometry args={[0.26, 0.65, 5]} />
        <Matte3DMaterial color="#F27A24" emissive="#FF6A00" emissiveIntensity={1.6} />
      </mesh>
      <mesh position={[0, 0.28 * flicker, 0.02]} scale={[0.7, flicker * 0.9, 0.7]}>
        <coneGeometry args={[0.18, 0.45, 5]} />
        <Matte3DMaterial color="#FFE184" emissive="#FFD059" emissiveIntensity={2.0} />
      </mesh>
      {/* Warm Circular Ground Light Pool Decal */}
      <mesh position={[0, 0.015, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[1.65 * (0.96 + flicker * 0.04), 24]} />
        <meshBasicMaterial color="#FFB86C" transparent opacity={0.22} />
      </mesh>
      {/* Real Three.js PointLight illuminating 3D props and 2D characters */}
      <pointLight
        position={[0, 0.9, 0]}
        color="#FF9E4A"
        intensity={4.2 * flicker}
        distance={11}
        decay={1.8}
        castShadow
      />
    </group>
  );
};

/**
 * Stylized Moon with Concentric Halo Rings (Directly matching Night Cliff Reference)
 */
export const ConcentricMoon3D: React.FC<{
  position: [number, number, number];
  scale?: number;
}> = ({ position, scale = 1 }) => (
  <group position={position} scale={scale}>
    <mesh position={[0, 0, -0.06]}>
      <circleGeometry args={[3.4, 36]} />
      <meshBasicMaterial color="#5E7394" transparent opacity={0.18} />
    </mesh>
    <mesh position={[0, 0, -0.03]}>
      <circleGeometry args={[2.25, 36]} />
      <meshBasicMaterial color="#7C94B8" transparent opacity={0.28} />
    </mesh>
    <mesh>
      <circleGeometry args={[1.25, 32]} />
      <meshBasicMaterial color="#F4F6FA" />
    </mesh>
  </group>
);

/**
 * Deterministic 3D Atmospheric Particles (Snow, Rain, Embers, Dust)
 * Strictly driven by frame + seededRandom (ZERO Math.random!)
 */
export const AtmosphereParticles3D: React.FC<{
  mode: "snow" | "rain" | "embers" | "dust";
  count?: number;
  bounds?: [number, number, number];
}> = ({ mode, count = 110, bounds = [22, 12, 16] }) => {
  const frame = useCurrentFrame();
  const [bx, by, bz] = bounds;

  const items = useMemo(
    () =>
      Array.from({ length: count }).map((_, i) => ({
        x0: (seededRandom(i * 11 + 1) - 0.5) * bx,
        y0: seededRandom(i * 17 + 2) * by,
        z0: (seededRandom(i * 23 + 3) - 0.5) * bz,
        speed: 0.035 + seededRandom(i * 29 + 4) * 0.055,
        size: 0.035 + seededRandom(i * 37 + 5) * 0.045,
        phase: seededRandom(i * 41 + 6) * Math.PI * 2,
      })),
    [count, bx, by, bz]
  );

  return (
    <group>
      {items.map((p, idx) => {
        let y = p.y0;
        let x = p.x0;
        if (mode === "snow") {
          y = ((p.y0 - frame * p.speed + by * 10) % by) - 0.5;
          x = p.x0 + Math.sin(frame * 0.04 + p.phase) * 0.45;
        } else if (mode === "rain") {
          y = ((p.y0 - frame * p.speed * 7 + by * 20) % by) - 0.5;
          x = p.x0 - (by - y) * 0.14;
        } else if (mode === "embers") {
          y = (p.y0 + frame * p.speed * 1.4) % by;
          x = p.x0 + Math.sin(frame * 0.08 + p.phase) * 0.55;
        } else {
          x = p.x0 + Math.sin(frame * 0.02 + p.phase) * 0.35;
          y = p.y0 + Math.cos(frame * 0.025 + p.phase) * 0.25;
        }

        return mode === "rain" ? (
          <mesh key={idx} position={[x, y, p.z0]} rotation={[0, 0, -0.14]}>
            <planeGeometry args={[0.018, 0.42]} />
            <meshBasicMaterial color="#B8CBE0" transparent opacity={0.42} side={THREE.DoubleSide} />
          </mesh>
        ) : (
          <mesh key={idx} position={[x, y, p.z0]}>
            <circleGeometry args={[p.size, 8]} />
            <meshBasicMaterial
              color={mode === "embers" ? (idx % 2 === 0 ? "#FF9234" : "#FFD166") : "#F2F6FC"}
              transparent
              opacity={mode === "dust" ? 0.3 : 0.85}
              side={THREE.DoubleSide}
            />
          </mesh>
        );
      })}
    </group>
  );
};
