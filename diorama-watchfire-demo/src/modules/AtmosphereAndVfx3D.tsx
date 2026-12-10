import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export function seededRandom(seed: number): number {
  const x = Math.sin(seed * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
}

export type AtmosphereBiome =
  | "twilight_camp"
  | "midnight_snow"
  | "golden_sunset"
  | "stormy_overcast"
  | "cozy_interior";

export const BIOME_ATMOSPHERE: Record<
  AtmosphereBiome,
  { sky: string; fog: string; fogNear: number; fogFar: number }
> = {
  twilight_camp: { sky: "#182133", fog: "#1B263B", fogNear: 12, fogFar: 38 },
  midnight_snow: { sky: "#151D2E", fog: "#1E2940", fogNear: 11, fogFar: 42 },
  golden_sunset: { sky: "#3A2738", fog: "#593842", fogNear: 13, fogFar: 44 },
  stormy_overcast: { sky: "#232F3B", fog: "#2C3A48", fogNear: 10, fogFar: 36 },
  cozy_interior: { sky: "#1A1310", fog: "#221814", fogNear: 9, fogFar: 26 },
};

/** Applies matched sky background + Three.js atmospheric depth fog */
export const SceneAtmosphere3D: React.FC<{ biome: AtmosphereBiome }> = ({ biome }) => {
  const cfg = BIOME_ATMOSPHERE[biome];
  return (
    <>
      <color attach="background" args={[cfg.sky]} />
      <fog attach="fog" args={[cfg.fog, cfg.fogNear, cfg.fogFar]} />
    </>
  );
};

/** Stylized Concentric-Ring Moon */
export const ConcentricMoon3D: React.FC<{
  position: [number, number, number];
  scale?: number;
}> = ({ position, scale = 1 }) => (
  <group position={position} scale={scale}>
    <mesh position={[0, 0, -0.06]}>
      <circleGeometry args={[3.5, 36]} />
      <meshBasicMaterial color="#587098" transparent opacity={0.16} />
    </mesh>
    <mesh position={[0, 0, -0.03]}>
      <circleGeometry args={[2.3, 36]} />
      <meshBasicMaterial color="#7C96BF" transparent opacity={0.26} />
    </mesh>
    <mesh>
      <circleGeometry args={[1.25, 32]} />
      <meshBasicMaterial color="#F4F7FC" />
    </mesh>
  </group>
);

/**
 * Near-Lens-Culled Deterministic 3D Weather Particles
 * - Fine, cinematic scale (0.022 to 0.044)
 * - Automatically keeps particles >= 2.6 units away from camera so giant snowballs NEVER cover hands!
 */
export const AtmosphereParticles3D: React.FC<{
  mode: "snow" | "rain" | "embers" | "dust";
  count?: number;
  bounds?: [number, number, number];
  zRange?: [number, number];
}> = ({ mode, count = 120, bounds = [24, 13, 18], zRange = [-14, 3.2] }) => {
  const frame = useCurrentFrame();
  const { camera } = useThree();
  const [bx, by] = bounds;
  const [zMin, zMax] = zRange;

  const items = useMemo(
    () =>
      Array.from({ length: count }).map((_, i) => ({
        x0: (seededRandom(i * 11 + 1) - 0.5) * bx,
        y0: seededRandom(i * 17 + 2) * by,
        z0: zMin + seededRandom(i * 23 + 3) * (zMax - zMin),
        speed: 0.032 + seededRandom(i * 29 + 4) * 0.048,
        size: 0.022 + seededRandom(i * 37 + 5) * 0.024,
        phase: seededRandom(i * 41 + 6) * Math.PI * 2,
      })),
    [count, bx, by, zMin, zMax]
  );

  return (
    <group>
      {items.map((p, idx) => {
        // Near-lens culling prevents giant out-of-scale flakes near camera
        if (Math.abs(camera.position.z - p.z0) < 2.6) return null;

        let y = p.y0;
        let x = p.x0;
        if (mode === "snow") {
          y = ((p.y0 - frame * p.speed + by * 10) % by) - 0.3;
          x = p.x0 + Math.sin(frame * 0.045 + p.phase) * 0.4;
        } else if (mode === "rain") {
          y = ((p.y0 - frame * p.speed * 7 + by * 20) % by) - 0.3;
          x = p.x0 - (by - y) * 0.14;
        } else if (mode === "embers") {
          y = (p.y0 + frame * p.speed * 1.45) % (by * 0.65);
          x = p.x0 * 0.35 + Math.sin(frame * 0.09 + p.phase) * 0.45;
        } else {
          x = p.x0 + Math.sin(frame * 0.02 + p.phase) * 0.3;
          y = p.y0 + Math.cos(frame * 0.025 + p.phase) * 0.2;
        }

        return mode === "rain" ? (
          <mesh key={idx} position={[x, y, p.z0]} rotation={[0, 0, -0.14]}>
            <planeGeometry args={[0.015, 0.38]} />
            <meshBasicMaterial color="#B8CBE0" transparent opacity={0.38} side={THREE.DoubleSide} />
          </mesh>
        ) : (
          <mesh key={idx} position={[x, y, p.z0]}>
            <circleGeometry args={[p.size, 8]} />
            <meshBasicMaterial
              color={mode === "embers" ? (idx % 2 === 0 ? "#FF9234" : "#FFD166") : "#EEF4FC"}
              transparent
              opacity={mode === "dust" ? 0.25 : 0.82}
              side={THREE.DoubleSide}
            />
          </mesh>
        );
      })}
    </group>
  );
};

/** Subtle Cinematic Edge Vignette Overlay (NO grey subtitle boxes!) */
export const CinematicVignetteOverlay: React.FC<{ strength?: number }> = ({
  strength = 0.52,
}) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      background: `radial-gradient(circle at 50% 50%, rgba(0,0,0,0) 56%, rgba(7,9,14,${strength}) 100%)`,
    }}
  />
);

/** Luxury 100% Opaque Gold-Accented Chapter Title Card (Zero 3D Bleed-Through) */
export const OpaqueLuxuryChapterCard: React.FC<{
  chapterLabel: string;
  title: string;
}> = ({ chapterLabel, title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const textIn = spring({ frame, fps, config: { damping: 20, stiffness: 125 } });
  const ruleW = interpolate(frame, [5, 22], [0, 280], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#0B0B0D",
        backgroundImage: "radial-gradient(circle at 50% 50%, #191D28 0%, #0B0B0D 74%)",
        justifyContent: "center",
        alignItems: "center",
        zIndex: 999,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          opacity: textIn,
          transform: `translateY(${interpolate(textIn, [0, 1], [14, 0])}px)`,
        }}
      >
        <div
          style={{
            width: 12,
            height: 12,
            backgroundColor: "#D4A843",
            transform: "rotate(45deg)",
            marginBottom: 22,
          }}
        />
        <div
          style={{
            color: "#D4A843",
            fontFamily: "Inter, Montserrat, system-ui, sans-serif",
            fontSize: 22,
            fontWeight: 600,
            letterSpacing: "0.34em",
            textTransform: "uppercase",
            marginBottom: 16,
          }}
        >
          {chapterLabel}
        </div>
        <div
          style={{
            color: "#F3EFE6",
            fontFamily: "Georgia, Cinzel, serif",
            fontSize: 82,
            fontWeight: 700,
            letterSpacing: "0.06em",
            textTransform: "uppercase",
            marginBottom: 26,
          }}
        >
          {title}
        </div>
        <div style={{ width: ruleW, height: 2.5, backgroundColor: "#D4A843", opacity: 0.88 }} />
      </div>
    </AbsoluteFill>
  );
};
