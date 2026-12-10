import React from "react";
import * as THREE from "three";
import { useCurrentFrame } from "remotion";

/** Matte Storybook 3D Material (Zero Glossy Plastic CGI Shine) */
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

/** Layered Faceted Pine Tree (Snowy or Forest Green) */
export const LayeredPineTree3D: React.FC<{
  position: [number, number, number];
  scale?: number;
  snowy?: boolean;
  foliageColor?: string;
}> = ({ position, scale = 1, snowy = true, foliageColor = "#1C2E36" }) => (
  <group position={position} scale={scale}>
    <mesh position={[0, 0.55, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.14, 0.2, 1.1, 6]} />
      <Matte3DMaterial color="#3B2B22" />
    </mesh>
    {[
      { y: 1.55, r: 1.12, h: 1.52 },
      { y: 2.48, r: 0.88, h: 1.38 },
      { y: 3.32, r: 0.6, h: 1.22 },
    ].map((tier, idx) => (
      <group key={idx} position={[0, tier.y, 0]}>
        <mesh castShadow receiveShadow>
          <coneGeometry args={[tier.r, tier.h, 6]} />
          <Matte3DMaterial color={foliageColor} />
        </mesh>
        {snowy && (
          <mesh position={[0, tier.h * 0.14, 0]} castShadow>
            <coneGeometry args={[tier.r * 0.84, tier.h * 0.72, 6]} />
            <Matte3DMaterial color="#BAC7DA" />
          </mesh>
        )}
      </group>
    ))}
  </group>
);

/** Faceted Slate-Blue Stepped Cliff Block with Dark Rock Cracks, Snow/Moss Cap & Icicles */
export const SteppedCliffBlock3D: React.FC<{
  position: [number, number, number];
  size: [number, number, number];
  rockColor?: string;
  capColor?: string;
  hasIcicles?: boolean;
}> = ({
  position,
  size,
  rockColor = "#2E3950",
  capColor = "#BDC9DC",
  hasIcicles = true,
}) => {
  const [w, h, d] = size;
  return (
    <group position={position}>
      {/* Main Slate-Blue Faceted Rock Block (NEVER pure black!) */}
      <mesh position={[0, h / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[w, h, d]} />
        <Matte3DMaterial color={rockColor} />
      </mesh>
      {/* Subtle Side Facet Shade for Architectural Definition */}
      <mesh position={[-w / 2 - 0.01, h / 2, 0]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[d, h]} />
        <Matte3DMaterial color="#232B3E" />
      </mesh>
      {/* Dark Rock Fissure Crack Lines on Front Face */}
      <mesh position={[-w * 0.18, h * 0.52, d / 2 + 0.015]} rotation={[0, 0, 0.18]}>
        <planeGeometry args={[0.045, h * 0.62]} />
        <Matte3DMaterial color="#181F2E" />
      </mesh>
      <mesh position={[w * 0.22, h * 0.38, d / 2 + 0.015]} rotation={[0, 0, -0.25]}>
        <planeGeometry args={[0.04, h * 0.48]} />
        <Matte3DMaterial color="#181F2E" />
      </mesh>
      {/* Overhanging Snow/Moss Cap */}
      <mesh position={[0, h + 0.09, 0]} castShadow receiveShadow>
        <boxGeometry args={[w + 0.14, 0.2, d + 0.14]} />
        <Matte3DMaterial color={capColor} />
      </mesh>
      {/* Hanging Low-Poly Icicles */}
      {hasIcicles &&
        [-0.36, -0.08, 0.24, 0.4].map((frac, idx) => (
          <mesh
            key={idx}
            position={[w * frac, h - 0.12, d / 2 + 0.06]}
            rotation={[Math.PI, 0, 0]}
          >
            <coneGeometry args={[0.05, 0.26 + (idx % 2) * 0.14, 4]} />
            <Matte3DMaterial color="#D4E0F0" />
          </mesh>
        ))}
    </group>
  );
};

/** Multi-Towered Storybook 3D Castle (Battlements, Spires, Arched Glowing Windows, Portcullis) */
export const StorybookCastle3D: React.FC<{
  position: [number, number, number];
  scale?: number;
}> = ({ position, scale = 1 }) => {
  const glowWindow = (wx: number, wy: number, wz: number, key: string) => (
    <group key={key} position={[wx, wy, wz]}>
      <mesh>
        <planeGeometry args={[0.26, 0.42]} />
        <Matte3DMaterial color="#FFE082" emissive="#FFB74D" emissiveIntensity={1.8} />
      </mesh>
      <mesh position={[0, 0.21, 0]}>
        <circleGeometry args={[0.13, 12, 0, Math.PI]} />
        <Matte3DMaterial color="#FFE082" emissive="#FFB74D" emissiveIntensity={1.8} />
      </mesh>
    </group>
  );

  return (
    <group position={position} scale={scale}>
      {/* Main Curtain Wall & Keep */}
      <mesh position={[0, 2.2, 0]} castShadow receiveShadow>
        <boxGeometry args={[6.4, 4.4, 2.8]} />
        <Matte3DMaterial color="#343D54" />
      </mesh>
      {/* Central Tall Keep */}
      <mesh position={[0, 4.5, -0.2]} castShadow>
        <boxGeometry args={[2.6, 3.2, 2.4]} />
        <Matte3DMaterial color="#3D4862" />
      </mesh>
      <mesh position={[0, 7.1, -0.2]} rotation={[0, Math.PI / 4, 0]}>
        <coneGeometry args={[1.95, 2.2, 4]} />
        <Matte3DMaterial color="#252C3E" />
      </mesh>

      {/* Left & Right Flanking Towers + Pointed Spires */}
      {[-3.4, 3.4].map((tx, idx) => (
        <group key={idx} position={[tx, 0, 0.2]}>
          <mesh position={[0, 3.2, 0]} castShadow>
            <boxGeometry args={[1.65, 6.4, 1.85]} />
            <Matte3DMaterial color="#3E4963" />
          </mesh>
          <mesh position={[0, 7.35, 0]} rotation={[0, Math.PI / 4, 0]}>
            <coneGeometry args={[1.35, 2.1, 4]} />
            <Matte3DMaterial color="#252C3E" />
          </mesh>
          {glowWindow(0, 4.8, 0.94, `tw_hi_${idx}`)}
          {glowWindow(0, 2.5, 0.94, `tw_lo_${idx}`)}
        </group>
      ))}

      {/* Battlement Merlons across Curtain Wall */}
      {[-2.2, -1.3, -0.4, 0.4, 1.3, 2.2].map((mx, i) => (
        <mesh key={i} position={[mx, 4.6, 1.25]}>
          <boxGeometry args={[0.5, 0.45, 0.35]} />
          <Matte3DMaterial color="#46526E" />
        </mesh>
      ))}

      {/* Glowing Arched Windows on Main Keep & Wall */}
      {glowWindow(-1.4, 3.1, 1.42, "w1")}
      {glowWindow(1.4, 3.1, 1.42, "w2")}
      {glowWindow(-0.6, 5.2, 1.02, "w3")}
      {glowWindow(0.6, 5.2, 1.02, "w4")}

      {/* Arched Portcullis Gate */}
      <mesh position={[0, 1.05, 1.43]}>
        <planeGeometry args={[1.25, 2.1]} />
        <Matte3DMaterial color="#181D29" />
      </mesh>
      {/* Gatehouse Lantern Dots */}
      {[-0.82, 0.82].map((lx, i) => (
        <mesh key={i} position={[lx, 1.5, 1.46]}>
          <sphereGeometry args={[0.11, 8, 8]} />
          <Matte3DMaterial color="#FFD166" emissive="#FF9F1C" emissiveIntensity={2.2} />
        </mesh>
      ))}
    </group>
  );
};

/** Distant Valley Marching Torch Patrol (Warm Circular Ground Pools + Moving Torches!) */
export const MarchingTorchPatrol3D: React.FC<{
  startPos: [number, number, number];
  endPos: [number, number, number];
  count?: number;
}> = ({ startPos, endPos, count = 6 }) => {
  const frame = useCurrentFrame();
  const marchOffset = (frame * 0.0045) % 0.18;

  return (
    <group>
      {Array.from({ length: count }).map((_, i) => {
        const frac = (i / count + marchOffset) % 1;
        const x = startPos[0] + (endPos[0] - startPos[0]) * frac;
        const y = startPos[1] + (endPos[1] - startPos[1]) * frac;
        const z = startPos[2] + (endPos[2] - startPos[2]) * frac;
        const stepBob = Math.abs(Math.sin(frame * 0.35 + i * 1.3)) * 0.06;
        const flicker = 0.92 + Math.sin(frame * 0.7 + i * 2) * 0.1;

        return (
          <group key={i} position={[x, y, z]}>
            {/* Warm Circular Torchlight Ground Pool */}
            <mesh position={[0, 0.03, 0]} rotation={[-Math.PI / 2, 0, 0]}>
              <circleGeometry args={[0.72 * flicker, 18]} />
              <meshBasicMaterial color="#FFB86C" transparent opacity={0.34} />
            </mesh>
            {/* Tiny 2D Guard Silhouette Marching */}
            <group position={[0, stepBob, 0]}>
              <mesh position={[0, 0.32, 0]}>
                <planeGeometry args={[0.24, 0.44]} />
                <Matte3DMaterial color="#6A2424" />
              </mesh>
              <mesh position={[0, 0.64, 0]}>
                <circleGeometry args={[0.14, 12]} />
                <Matte3DMaterial color="#D8B08C" />
              </mesh>
              {/* Raised Glowing Torch */}
              <mesh position={[0.18, 0.56, 0.02]}>
                <planeGeometry args={[0.04, 0.42]} />
                <Matte3DMaterial color="#4A3222" />
              </mesh>
              <mesh position={[0.18, 0.84, 0.03]} scale={[flicker, flicker, 1]}>
                <coneGeometry args={[0.1, 0.24, 5]} />
                <Matte3DMaterial color="#FF9E3D" emissive="#FF7B00" emissiveIntensity={2.4} />
              </mesh>
            </group>
          </group>
        );
      })}
    </group>
  );
};

/** 3D Camp Props: A-Frame Tent, Banded Barrel, Slatted Crate, Fence, Boulder */
export const CampTent3D: React.FC<{
  position: [number, number, number];
  rotationY?: number;
  color?: string;
}> = ({ position, rotationY = 0, color = "#B99A73" }) => (
  <group position={position} rotation={[0, rotationY, 0]}>
    <mesh position={[0, 1.15, 0]} rotation={[0, Math.PI / 4, 0]} castShadow receiveShadow>
      <coneGeometry args={[1.65, 2.3, 4]} />
      <Matte3DMaterial color={color} />
    </mesh>
    <mesh position={[0, 0.65, 0.94]} rotation={[-0.45, 0, 0]}>
      <coneGeometry args={[0.45, 1.25, 3]} />
      <Matte3DMaterial color="#251E18" />
    </mesh>
  </group>
);

export const BandedBarrel3D: React.FC<{ position: [number, number, number] }> = ({ position }) => (
  <group position={position}>
    <mesh position={[0, 0.48, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.36, 0.34, 0.96, 10]} />
      <Matte3DMaterial color="#6D4B32" />
    </mesh>
    {[0.24, 0.72].map((by, i) => (
      <mesh key={i} position={[0, by, 0]}>
        <cylinderGeometry args={[0.378, 0.378, 0.08, 10]} />
        <Matte3DMaterial color="#30363E" />
      </mesh>
    ))}
  </group>
);

export const SlattedCrate3D: React.FC<{ position: [number, number, number]; size?: number }> = ({
  position,
  size = 0.85,
}) => (
  <group position={position}>
    <mesh position={[0, size / 2, 0]} castShadow receiveShadow>
      <boxGeometry args={[size, size, size]} />
      <Matte3DMaterial color="#8E6743" />
    </mesh>
    <mesh position={[0, size / 2, 0]}>
      <boxGeometry args={[size * 0.85, size * 0.85, size + 0.03]} />
      <Matte3DMaterial color="#765234" />
    </mesh>
  </group>
);

export const SnowBoulder3D: React.FC<{
  position: [number, number, number];
  scale?: number;
  snowy?: boolean;
}> = ({ position, scale = 1, snowy = true }) => (
  <group position={position} scale={scale}>
    <mesh position={[0, 0.35, 0]} castShadow receiveShadow>
      <dodecahedronGeometry args={[0.55, 0]} />
      <Matte3DMaterial color="#2C3546" />
    </mesh>
    {snowy && (
      <mesh position={[0, 0.65, 0]} scale={[0.85, 0.42, 0.85]}>
        <dodecahedronGeometry args={[0.5, 0]} />
        <Matte3DMaterial color="#BFCBE0" />
      </mesh>
    )}
  </group>
);

export const MountainRange3D: React.FC<{
  z?: number;
  baseColor?: string;
  ridgeColor?: string;
}> = ({ z = -26, baseColor = "#2E3952", ridgeColor = "#8C9CB8" }) => (
  <group position={[0, 0, z]}>
    {[
      { x: -18, h: 14, r: 10 },
      { x: -6, h: 18, r: 12 },
      { x: 7, h: 15, r: 11 },
      { x: 19, h: 17, r: 12 },
    ].map((m, idx) => (
      <group key={idx} position={[m.x, m.h / 2 - 1, (idx % 2) * -3]}>
        <mesh>
          <coneGeometry args={[m.r, m.h, 4]} />
          <Matte3DMaterial color={baseColor} />
        </mesh>
        <mesh position={[0, m.h * 0.28, 0]}>
          <coneGeometry args={[m.r * 0.44, m.h * 0.44, 4]} />
          <Matte3DMaterial color={ridgeColor} />
        </mesh>
      </group>
    ))}
  </group>
);
