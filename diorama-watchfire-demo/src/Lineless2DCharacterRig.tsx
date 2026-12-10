import React, { useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type CharacterView = "front" | "three_quarter" | "back";

export type EyelidMood =
  | "neutral"
  | "skeptical"
  | "angry_v"
  | "wide_fear"
  | "tired"
  | "happy_squint";

export type MouthMood =
  | "neutral"
  | "smile"
  | "frown"
  | "clenched_teeth"
  | "wide_open"
  | "round_o"
  | "chew_closed";

export type CharacterActionMode =
  | "idle_alive"
  | "walk_in"
  | "walk_across"
  | "eat"
  | "shiver"
  | "talk_gesturing"
  | "hands_on_hips"
  | "clasped_warm"
  | "climb_back"
  | "wave"
  | "scratch_head";

export interface Lineless2DCharacterProps {
  /** World 3D coordinates where the character's shoes touch the 3D ground/ledge */
  position: [number, number, number];
  /** Optional start position for walk_in / walk_across along X and Z in 3D space */
  walkFrom?: [number, number, number];
  walkStartFrame?: number;
  walkDurationFrames?: number;
  scale?: number;
  archetype?: "kid" | "adult" | "elder" | "guard";
  view?: CharacterView;
  action?: CharacterActionMode;
  actionStartFrame?: number;
  eyelidMood?: EyelidMood;
  mouthMood?: MouthMood;
  /** Eye pupil glance target (-1..+1) */
  lookX?: number;
  lookY?: number;
  lookShift?: { frame: number; toX: number; toY?: number };
  isTalking?: boolean;
  skinColor?: string;
  hairColor?: string;
  hairStyle?: "messy_kid" | "bald_fringe" | "bun" | "helmet" | "short";
  beardColor?: string;
  hasBeard?: boolean;
  hasStubble?: boolean;
  shirtColor?: string;
  vestOrCloakColor?: string;
  garmentStyle?: "vest" | "cloak" | "tunic" | "tabard" | "apron";
  pantsColor?: string;
  shoeColor?: string;
  hasBelt?: boolean;
  blinkOffsetFrames?: number;
  /** Soft clamped Y-axis billboarding so 2D rigs never turn paper-thin on dynamic 3D arcs */
  billboardMode?: "soft_clamped" | "full_y" | "fixed_standee";
  maxBillboardYawDeg?: number;
  baseRotationY?: number;
}

/**
 * Pure 2D Lineless Flat Cutout Layer Material Helper
 * - ZERO black outlines
 * - Matte storybook diffuse shading that responds naturally to 3D torches, moonlight, and fog
 * - Casts real directional 3D shadows onto the 3D terrain mesh
 */
const FlatMatte2D: React.FC<{
  color: string;
  emissive?: string;
  emissiveIntensity?: number;
  opacity?: number;
}> = ({ color, emissive = "#000000", emissiveIntensity = 0, opacity = 1 }) => (
  <meshStandardMaterial
    color={color}
    emissive={emissive}
    emissiveIntensity={emissiveIntensity}
    roughness={0.96}
    metalness={0.0}
    side={THREE.DoubleSide}
    transparent={opacity < 1}
    opacity={opacity}
  />
);

/**
 * Rounded 2D Capsule / Pill ShapeGeometry (pure 2D flat shape, zero thickness, zero outline)
 */
function createCapsuleShape(w: number, h: number, r: number): THREE.Shape {
  const hw = w / 2;
  const hh = h / 2;
  const cr = Math.min(r, hw, hh);
  const s = new THREE.Shape();
  s.moveTo(-hw + cr, -hh);
  s.lineTo(hw - cr, -hh);
  s.quadraticCurveTo(hw, -hh, hw, -hh + cr);
  s.lineTo(hw, hh - cr);
  s.quadraticCurveTo(hw, hh, hw - cr, hh);
  s.lineTo(-hw + cr, hh);
  s.quadraticCurveTo(-hw, hh, -hw, hh - cr);
  s.lineTo(-hw, -hh + cr);
  s.quadraticCurveTo(-hw, -hh, -hw + cr, -hh);
  return s;
}

/**
 * Tapered A-Line Garment ShapeGeometry (cloaks, tunics, vests, tabards, aprons)
 */
function createTrapezoidShape(topW: number, botW: number, h: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-botW / 2, 0);
  s.lineTo(botW / 2, 0);
  s.lineTo(topW / 2, h);
  s.lineTo(-topW / 2, h);
  s.closePath();
  return s;
}

/**
 * Soft Lineless Hand with Rounded Palm + Thumb (ZERO black wire rake fingers!)
 */
const LinelessHand2D: React.FC<{
  skinColor: string;
  side: "left" | "right";
  x?: number;
  y?: number;
  z?: number;
  holdingBread?: boolean;
  biteTaken?: boolean;
}> = ({
  skinColor,
  side,
  x = 0,
  y = 0,
  z = 0.004,
  holdingBread = false,
  biteTaken = false,
}) => {
  const dir = side === "left" ? 1 : -1;
  return (
    <group position={[x, y, z]}>
      {/* Held Bread / Ration Prop locked inside the hand socket */}
      {holdingBread && (
        <group position={[dir * 0.05, 0.05, -0.002]} rotation={[0, 0, dir * 0.25]}>
          <mesh castShadow>
            <circleGeometry args={[0.095, 18]} />
            <FlatMatte2D color="#C98A4B" />
          </mesh>
          <mesh position={[0, 0.015, 0.002]}>
            <circleGeometry args={[0.072, 16]} />
            <FlatMatte2D color="#DFAA6E" />
          </mesh>
          {/* Bite notch once bite frame is reached */}
          {biteTaken && (
            <mesh position={[-dir * 0.055, 0.035, 0.004]}>
              <circleGeometry args={[0.042, 12]} />
              <FlatMatte2D color="#F0D8B4" />
            </mesh>
          )}
        </group>
      )}
      {/* Rounded Lineless Palm */}
      <mesh castShadow>
        <circleGeometry args={[0.072, 18]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
      {/* Soft Thumb */}
      <mesh position={[dir * 0.058, 0.025, 0.001]} rotation={[0, 0, -dir * 0.5]}>
        <circleGeometry args={[0.036, 14]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
      {/* Soft Rounded Fingers Cluster */}
      <mesh position={[-dir * 0.02, -0.042, 0.001]}>
        <circleGeometry args={[0.044, 14]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
    </group>
  );
};

/**
 * Diorama 100% Lineless Pure-2D Character Rig Mounted in True 3D Space
 * - Micro-Z layered flat 2D planes (0.004 spacing -> zero z-fighting)
 * - Oversized touching white oval eyes + flat skin-toned expressive eyelids
 * - Clenched-teeth, frown, smile, and 5-state talking lip-sync mouths
 * - Full 4-phase 3D X/Z walk, 6-beat eating, shivering, climbing Back View, hands-on-hips, warm hand-rub
 * - Real 3D castShadow on 3D ground + soft clamped Y-axis billboarding
 */
export const Lineless2DCharacterRig: React.FC<Lineless2DCharacterProps> = ({
  position,
  walkFrom,
  walkStartFrame = 0,
  walkDurationFrames = 60,
  scale = 1,
  archetype = "adult",
  view = "front",
  action = "idle_alive",
  actionStartFrame = 0,
  eyelidMood = "neutral",
  mouthMood = "neutral",
  lookX = 0,
  lookY = 0,
  lookShift,
  isTalking = false,
  skinColor = "#F0C39B",
  hairColor = "#3B281E",
  hairStyle = "short",
  beardColor = "#8E8B86",
  hasBeard = false,
  hasStubble = false,
  shirtColor = "#DDD2BE",
  vestOrCloakColor = "#8B6A47",
  garmentStyle = "cloak",
  pantsColor = "#5B5046",
  shoeColor = "#42332A",
  hasBelt = false,
  blinkOffsetFrames = 0,
  billboardMode = "soft_clamped",
  maxBillboardYawDeg = 26,
  baseRotationY = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { camera } = useThree();
  const rootRef = useRef<THREE.Group>(null);

  const heightScale =
    archetype === "kid" ? 0.72 : archetype === "guard" ? 1.08 : 1.0;

  // 1. DETERMINISTIC 3D X/Z WALK CYCLE
  const isWalking =
    (action === "walk_in" && frame < walkStartFrame + walkDurationFrames) ||
    action === "walk_across";

  const walkT =
    action === "walk_in"
      ? interpolate(
          frame,
          [walkStartFrame, walkStartFrame + walkDurationFrames],
          [0, 1],
          { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
        )
      : action === "walk_across"
      ? (frame - walkStartFrame) / Math.max(1, walkDurationFrames)
      : 1;

  const worldX = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[0], position[0]]) : position[0];
  const worldY = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[1], position[1]]) : position[1];
  const worldZ = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[2], position[2]]) : position[2];

  const stridePhase = isWalking ? (frame - walkStartFrame) * 0.38 : 0;
  const walkBounceY = isWalking ? Math.abs(Math.sin(stridePhase)) * 0.075 : 0;
  const walkBodyTiltZ = isWalking ? Math.sin(stridePhase) * 0.045 : 0;
  const leftLegRot = isWalking ? Math.sin(stridePhase) * 0.42 : 0;
  const rightLegRot = isWalking ? -Math.sin(stridePhase) * 0.42 : 0;

  // 2. SOFT CLAMPED Y-AXIS BILLBOARDING (Purely derived from camera position)
  let finalRotY = baseRotationY;
  if (billboardMode !== "fixed_standee") {
    const dx = camera.position.x - worldX;
    const dz = camera.position.z - worldZ;
    const angleToCam = Math.atan2(dx, dz);
    if (billboardMode === "full_y") {
      finalRotY = angleToCam;
    } else {
      const maxRad = (maxBillboardYawDeg * Math.PI) / 180;
      const diff = Math.max(-maxRad, Math.min(maxRad, angleToCam - baseRotationY));
      finalRotY = baseRotationY + diff;
    }
  }

  // 3. BREATHING, SHIVERING, TALKING & 6-BEAT EATING LOOP
  const breath = Math.sin((frame + blinkOffsetFrames) / (fps * 0.55));
  const torsoBreathY = breath * 0.016;
  const shiverX = action === "shiver" ? Math.sin(frame * 2.1) * 0.018 : 0;
  const shiverTilt = action === "shiver" ? Math.sin(frame * 1.9) * 0.025 : 0;

  // 6-Beat Eating Loop (70 frames cycle)
  const eatLocal = action === "eat" ? Math.max(0, (frame - actionStartFrame) % 72) : -1;
  const eatLift =
    action === "eat"
      ? eatLocal < 22
        ? interpolate(eatLocal, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
        : eatLocal < 34
        ? 1
        : interpolate(eatLocal, [34, 48], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : 0;
  const eatBiteTaken = action === "eat" && eatLocal >= 26;
  const isChewing = action === "eat" && eatLocal >= 30 && eatLocal <= 60;
  const chewScaleX = isChewing ? 1 + Math.sin(eatLocal * 1.05) * 0.035 : 1;
  const chewScaleY = isChewing ? 1 - Math.sin(eatLocal * 1.05) * 0.025 : 1;

  // Natural 3-frame blink + pupil saccades
  const blinkCycle = (frame + blinkOffsetFrames) % Math.round(fps * 3.2);
  const isBlinking = blinkCycle >= 0 && blinkCycle <= 3;

  let curLookX = lookX;
  let curLookY = lookY;
  if (lookShift) {
    const lp = interpolate(frame, [lookShift.frame, lookShift.frame + 6], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    });
    curLookX = interpolate(lp, [0, 1], [lookX, lookShift.toX]);
    curLookY = interpolate(lp, [0, 1], [lookY, lookShift.toY ?? lookY]);
  }
  if (action === "eat" && eatLocal >= 0 && eatLocal < 14) {
    curLookX = 0.45;
    curLookY = -0.65;
  }

  // Active mouth state (talking lip-sync or eating overrides base mouth)
  let activeMouth: MouthMood = mouthMood;
  if (action === "eat") {
    if (eatLocal >= 17 && eatLocal < 26) activeMouth = "wide_open";
    else if (eatLocal >= 26 && eatLocal <= 60) activeMouth = "chew_closed";
  } else if (isTalking || action === "talk_gesturing") {
    const talkCycle = Math.floor(frame / 4) % 5;
    const states: MouthMood[] = ["wide_open", "neutral", "round_o", "wide_open", "smile"];
    activeMouth = states[talkCycle];
  }

  // Head tilt & nod
  const headTiltZ =
    Math.sin((frame + blinkOffsetFrames) / (fps * 1.1)) * 0.035 +
    (isTalking ? Math.sin(frame * 0.36) * 0.045 : 0) +
    (action === "eat" && eatLocal >= 24 && eatLocal <= 30 ? -0.06 : 0) +
    shiverTilt;

  // Arm pose rotations
  let leftUpperRot = isWalking ? -Math.sin(stridePhase) * 0.45 : 0.14 + breath * 0.03;
  let rightUpperRot = isWalking ? Math.sin(stridePhase) * 0.45 : -0.14 - breath * 0.03;
  let leftForeRot = 0.08;
  let rightForeRot = -0.08;

  if (action === "shiver") {
    leftUpperRot = -0.62;
    leftForeRot = -1.25;
    rightUpperRot = 0.62;
    rightForeRot = 1.25;
  } else if (action === "clasped_warm") {
    const rub = Math.sin(frame * 0.48) * 0.09;
    leftUpperRot = -0.45;
    leftForeRot = -1.1 + rub;
    rightUpperRot = 0.45;
    rightForeRot = 1.1 - rub;
  } else if (action === "hands_on_hips") {
    leftUpperRot = 0.72;
    leftForeRot = -1.35;
    rightUpperRot = -0.72;
    rightForeRot = 1.35;
  } else if (action === "climb_back") {
    const reach = Math.sin(frame * 0.14 + blinkOffsetFrames) * 0.14;
    leftUpperRot = 2.25 + reach;
    leftForeRot = -0.25;
    rightUpperRot = -2.25 - reach;
    rightForeRot = 0.25;
  } else if (action === "wave") {
    rightUpperRot = -2.1;
    rightForeRot = -0.35 + Math.sin(frame * 0.45) * 0.45;
  } else if (action === "scratch_head") {
    rightUpperRot = -2.35;
    rightForeRot = 1.05 + Math.sin(frame * 0.5) * 0.14;
  } else if (action === "talk_gesturing") {
    const g = Math.sin(frame * 0.34) * 0.22;
    rightUpperRot = -0.75 + g;
    rightForeRot = -0.65 - g * 0.7;
    leftUpperRot = 0.32 - g * 0.4;
    leftForeRot = 0.35;
  } else if (action === "eat") {
    rightUpperRot = interpolate(eatLift, [0, 1], [-0.25, -1.05]);
    rightForeRot = interpolate(eatLift, [0, 1], [0.15, 1.42]);
  }

  // Memoized 2D geometries
  const geos = useMemo(() => {
    const headGeo = new THREE.ShapeGeometry(createCapsuleShape(0.62, 0.72, 0.29), 24);
    const torsoGeo = new THREE.ShapeGeometry(
      createTrapezoidShape(
        garmentStyle === "cloak" ? 0.58 : 0.48,
        garmentStyle === "cloak" ? 0.86 : garmentStyle === "tabard" ? 0.62 : 0.54,
        0.78
      )
    );
    const legGeo = new THREE.ShapeGeometry(createCapsuleShape(0.145, 0.56, 0.05), 12);
    const armGeo = new THREE.ShapeGeometry(createCapsuleShape(0.135, 0.32, 0.06), 12);
    const beardGeo = new THREE.ShapeGeometry(createCapsuleShape(0.63, 0.34, 0.16), 20);
    return { headGeo, torsoGeo, legGeo, armGeo, beardGeo };
  }, [garmentStyle]);

  const sleeveColor = garmentStyle === "vest" ? shirtColor : vestOrCloakColor;
  const eyeCenterY = 0.02;
  const eyeSpacing = 0.135;

  const renderFaceFront = () => (
    <group position={[0, 0, 0.008]}>
      {/* Oversized Touching White Oval Eyes (~65% of head width) */}
      {[-eyeSpacing, eyeSpacing].map((ex, idx) => (
        <group key={idx} position={[ex, eyeCenterY, 0]}>
          {isBlinking ? (
            <mesh position={[0, -0.01, 0.006]}>
              <planeGeometry args={[0.24, 0.024]} />
              <FlatMatte2D color="#3B2B22" />
            </mesh>
          ) : (
            <>
              {/* Large White Sclera */}
              <mesh scale={[1, 1.12, 1]}>
                <circleGeometry args={[0.138, 24]} />
                <FlatMatte2D color="#FFFFFF" />
              </mesh>
              {/* Colored Iris + Dark Pupil + Catchlight */}
              <group position={[curLookX * 0.048, curLookY * 0.042, 0.003]}>
                <mesh>
                  <circleGeometry args={[0.048, 18]} />
                  <FlatMatte2D color="#5C4030" />
                </mesh>
                <mesh position={[0, 0, 0.001]}>
                  <circleGeometry args={[0.026, 14]} />
                  <FlatMatte2D color="#161414" />
                </mesh>
                <mesh position={[-0.016, 0.016, 0.002]}>
                  <circleGeometry args={[0.011, 10]} />
                  <FlatMatte2D color="#FFFFFF" />
                </mesh>
              </group>

              {/* Flat Skin-Toned Expressive Upper Eyelid Mask */}
              {eyelidMood === "skeptical" && (
                <mesh position={[0, 0.095, 0.006]}>
                  <planeGeometry args={[0.31, 0.13]} />
                  <FlatMatte2D color={skinColor} />
                </mesh>
              )}
              {eyelidMood === "tired" && (
                <mesh position={[0, 0.08, 0.006]} rotation={[0, 0, idx === 0 ? 0.12 : -0.12]}>
                  <planeGeometry args={[0.31, 0.14]} />
                  <FlatMatte2D color={skinColor} />
                </mesh>
              )}
              {eyelidMood === "angry_v" && (
                <mesh position={[0, 0.105, 0.006]} rotation={[0, 0, idx === 0 ? -0.34 : 0.34]}>
                  <planeGeometry args={[0.33, 0.15]} />
                  <FlatMatte2D color={skinColor} />
                </mesh>
              )}
              {eyelidMood === "happy_squint" && (
                <mesh position={[0, -0.105, 0.006]}>
                  <planeGeometry args={[0.3, 0.11]} />
                  <FlatMatte2D color={skinColor} />
                </mesh>
              )}
            </>
          )}

          {/* Thick Floating Curved Eyebrows (Lineless) */}
          <mesh
            position={[
              0,
              eyelidMood === "wide_fear"
                ? 0.215
                : eyelidMood === "angry_v"
                ? 0.165
                : 0.185,
              0.009,
            ]}
            rotation={[
              0,
              0,
              eyelidMood === "angry_v"
                ? idx === 0
                  ? -0.32
                  : 0.32
                : eyelidMood === "wide_fear"
                ? idx === 0
                  ? 0.18
                  : -0.18
                : idx === 0
                ? 0.08
                : -0.08,
            ]}
          >
            <planeGeometry args={[0.21, 0.044]} />
            <FlatMatte2D color={hairColor} />
          </mesh>
        </group>
      ))}

      {/* Optional Beard or Stubble (Layered smoothly under mouth) */}
      {hasBeard && (
        <mesh geometry={geos.beardGeo} position={[0, -0.21, 0.004]} castShadow>
          <FlatMatte2D color={beardColor} />
        </mesh>
      )}
      {hasStubble && !hasBeard && (
        <mesh geometry={geos.beardGeo} position={[0, -0.215, 0.003]} scale={[0.98, 0.85, 1]}>
          <FlatMatte2D color="#8E6E58" opacity={0.28} />
        </mesh>
      )}

      {/* Expressive Mouth Swaps (Including Clenched White Teeth & 5-State Lip-Sync) */}
      <group position={[0, -0.185, 0.01]}>
        {activeMouth === "clenched_teeth" && (
          <group>
            <mesh>
              <planeGeometry args={[0.24, 0.082]} />
              <FlatMatte2D color="#2A201E" />
            </mesh>
            <mesh position={[0, 0, 0.001]}>
              <planeGeometry args={[0.215, 0.056]} />
              <FlatMatte2D color="#F9F9F7" />
            </mesh>
            {/* Horizontal + vertical teeth dividers */}
            <mesh position={[0, 0, 0.002]}>
              <planeGeometry args={[0.215, 0.009]} />
              <FlatMatte2D color="#382E2C" />
            </mesh>
            {[-0.06, 0, 0.06].map((tx) => (
              <mesh key={tx} position={[tx, 0, 0.002]}>
                <planeGeometry args={[0.009, 0.056]} />
                <FlatMatte2D color="#382E2C" />
              </mesh>
            ))}
          </group>
        )}
        {activeMouth === "frown" && (
          <mesh rotation={[0, 0, 0]}>
            <ringGeometry args={[0.08, 0.105, 18, 1, 0.35, Math.PI - 0.7]} />
            <FlatMatte2D color="#2E2320" />
          </mesh>
        )}
        {activeMouth === "smile" && (
          <mesh position={[0, 0.07, 0]}>
            <ringGeometry args={[0.08, 0.105, 18, 1, Math.PI + 0.35, Math.PI - 0.7]} />
            <FlatMatte2D color="#2E2320" />
          </mesh>
        )}
        {activeMouth === "neutral" && (
          <mesh>
            <planeGeometry args={[0.16, 0.024]} />
            <FlatMatte2D color="#2E2320" />
          </mesh>
        )}
        {activeMouth === "wide_open" && (
          <group>
            <mesh scale={[1.25, 0.9, 1]}>
              <circleGeometry args={[0.078, 18]} />
              <FlatMatte2D color="#4B2220" />
            </mesh>
            <mesh position={[0, 0.036, 0.001]}>
              <planeGeometry args={[0.11, 0.026]} />
              <FlatMatte2D color="#F5F2EB" />
            </mesh>
          </group>
        )}
        {activeMouth === "round_o" && (
          <mesh>
            <circleGeometry args={[0.056, 16]} />
            <FlatMatte2D color="#4B2220" />
          </mesh>
        )}
        {activeMouth === "chew_closed" && (
          <mesh position={[0, 0.01, 0]} scale={[1.15, 0.85, 1]}>
            <planeGeometry args={[0.15, 0.028]} />
            <FlatMatte2D color="#2E2320" />
          </mesh>
        )}
      </group>
    </group>
  );

  return (
    <group
      ref={rootRef}
      position={[worldX + shiverX, worldY + walkBounceY, worldZ]}
      rotation={[0, finalRotY, walkBodyTiltZ]}
      scale={[scale * heightScale, scale * heightScale, 1]}
    >
      {/* LEGS & FLAT-BOTTOMED DOME SHOES (Grounded at local y = 0) */}
      <group position={[-0.14, 0.56, -0.004]} rotation={[0, 0, leftLegRot]}>
        <mesh geometry={geos.legGeo} position={[0, -0.26, 0]} castShadow>
          <FlatMatte2D color={pantsColor} />
        </mesh>
        {/* Flat-bottomed rounded shoe */}
        <mesh position={[-0.02, -0.54, 0.002]} scale={[1.45, 0.65, 1]} castShadow>
          <circleGeometry args={[0.105, 16, 0, Math.PI]} />
          <FlatMatte2D color={shoeColor} />
        </mesh>
      </group>

      <group position={[0.14, 0.56, -0.002]} rotation={[0, 0, rightLegRot]}>
        <mesh geometry={geos.legGeo} position={[0, -0.26, 0]} castShadow>
          <FlatMatte2D color={pantsColor} />
        </mesh>
        <mesh position={[0.02, -0.54, 0.002]} scale={[1.45, 0.65, 1]} castShadow>
          <circleGeometry args={[0.105, 16, 0, Math.PI]} />
          <FlatMatte2D color={shoeColor} />
        </mesh>
      </group>

      {/* TORSO + GARMENT + BELT + ARTICULATED ARMS */}
      <group position={[0, 0.52 + torsoBreathY, 0]}>
        {/* Main A-line garment */}
        <mesh geometry={geos.torsoGeo} castShadow>
          <FlatMatte2D color={garmentStyle === "vest" ? shirtColor : vestOrCloakColor} />
        </mesh>

        {/* Vest front panels if garmentStyle === "vest" */}
        {garmentStyle === "vest" && view !== "back" && (
          <group position={[0, 0, 0.003]}>
            <mesh position={[-0.14, 0.38, 0]}>
              <planeGeometry args={[0.2, 0.72]} />
              <FlatMatte2D color={vestOrCloakColor} />
            </mesh>
            <mesh position={[0.14, 0.38, 0]}>
              <planeGeometry args={[0.2, 0.72]} />
              <FlatMatte2D color={vestOrCloakColor} />
            </mesh>
          </group>
        )}

        {/* Guard Tabard Emblem */}
        {garmentStyle === "tabard" && view !== "back" && (
          <mesh position={[0, 0.44, 0.004]} rotation={[0, 0, Math.PI / 4]}>
            <planeGeometry args={[0.14, 0.14]} />
            <FlatMatte2D color="#D9B44A" />
          </mesh>
        )}

        {/* Bold Belt + Gold Buckle */}
        {hasBelt && (
          <group position={[0, 0.22, 0.005]}>
            <mesh>
              <planeGeometry args={[0.58, 0.09]} />
              <FlatMatte2D color="#3C2A1E" />
            </mesh>
            {view !== "back" && (
              <mesh position={[0, 0, 0.002]}>
                <planeGeometry args={[0.12, 0.1]} />
                <FlatMatte2D color="#E0BA4E" />
              </mesh>
            )}
          </group>
        )}

        {/* Cloak center seam */}
        {garmentStyle === "cloak" && (
          <mesh position={[0, 0.39, 0.003]}>
            <planeGeometry args={[0.02, 0.74]} />
            <FlatMatte2D color="#6A4F33" opacity={0.55} />
          </mesh>
        )}

        {/* LEFT ARTICULATED ARM (Shoulder -> Upper Arm -> Elbow -> Forearm -> Lineless Hand) */}
        <group position={[-0.27, 0.68, 0.007]} rotation={[0, 0, leftUpperRot]}>
          <mesh geometry={geos.armGeo} position={[0, -0.14, 0]} castShadow>
            <FlatMatte2D color={sleeveColor} />
          </mesh>
          <group position={[0, -0.27, 0.002]} rotation={[0, 0, leftForeRot]}>
            <mesh geometry={geos.armGeo} position={[0, -0.13, 0]} castShadow>
              <FlatMatte2D color={sleeveColor} />
            </mesh>
            <LinelessHand2D skinColor={skinColor} side="left" y={-0.29} />
          </group>
        </group>

        {/* RIGHT ARTICULATED ARM (Holds food prop during eating cycle) */}
        <group position={[0.27, 0.68, 0.009]} rotation={[0, 0, rightUpperRot]}>
          <mesh geometry={geos.armGeo} position={[0, -0.14, 0]} castShadow>
            <FlatMatte2D color={sleeveColor} />
          </mesh>
          <group position={[0, -0.27, 0.002]} rotation={[0, 0, rightForeRot]}>
            <mesh geometry={geos.armGeo} position={[0, -0.13, 0]} castShadow>
              <FlatMatte2D color={sleeveColor} />
            </mesh>
            <LinelessHand2D
              skinColor={skinColor}
              side="right"
              y={-0.29}
              holdingBread={action === "eat"}
              biteTaken={eatBiteTaken}
            />
          </group>
        </group>

        {/* HEAD GROUP (Rounded Capsule, Hair/Helmet, Front Face or Clean Back View) */}
        <group
          position={[0, 1.08, 0.014]}
          rotation={[0, 0, headTiltZ]}
          scale={[chewScaleX, chewScaleY, 1]}
        >
          {/* Base Head Capsule */}
          <mesh geometry={geos.headGeo} castShadow>
            <FlatMatte2D color={skinColor} />
          </mesh>

          {/* Subtle warm cheek shading band at lower jaw */}
          {view !== "back" && (
            <mesh position={[0, -0.28, 0.002]} scale={[1.2, 0.55, 1]}>
              <circleGeometry args={[0.22, 18]} />
              <FlatMatte2D color="#DCAA82" opacity={0.22} />
            </mesh>
          )}

          {/* Hair / Helmet Styles */}
          {hairStyle === "messy_kid" && (
            <group position={[0, view === "back" ? 0.04 : 0.25, 0.005]}>
              <mesh scale={view === "back" ? [1.05, 1.05, 1] : [1.05, 0.62, 1]} castShadow>
                <circleGeometry args={[0.33, 20]} />
                <FlatMatte2D color={hairColor} />
              </mesh>
              {[-0.22, -0.08, 0.08, 0.22].map((tx, i) => (
                <mesh
                  key={i}
                  position={[tx, view === "back" ? 0.28 : 0.17, 0.001]}
                  rotation={[0, 0, (i - 1.5) * 0.24]}
                >
                  <coneGeometry args={[0.08, 0.16, 3]} />
                  <FlatMatte2D color={hairColor} />
                </mesh>
              ))}
            </group>
          )}

          {hairStyle === "bald_fringe" && (
            <group position={[0, view === "back" ? -0.05 : 0.04, 0.005]}>
              {view === "back" ? (
                <mesh position={[0, -0.08, 0]} scale={[1.02, 0.72, 1]}>
                  <circleGeometry args={[0.31, 20, Math.PI, Math.PI]} />
                  <FlatMatte2D color={beardColor} />
                </mesh>
              ) : (
                <>
                  <mesh position={[-0.3, 0.02, 0]}>
                    <circleGeometry args={[0.075, 12]} />
                    <FlatMatte2D color={beardColor} />
                  </mesh>
                  <mesh position={[0.3, 0.02, 0]}>
                    <circleGeometry args={[0.075, 12]} />
                    <FlatMatte2D color={beardColor} />
                  </mesh>
                </>
              )}
            </group>
          )}

          {hairStyle === "short" && (
            <mesh position={[0, view === "back" ? 0.02 : 0.24, 0.005]} scale={[1.04, view === "back" ? 1.02 : 0.56, 1]}>
              <circleGeometry args={[0.32, 20]} />
              <FlatMatte2D color={hairColor} />
            </mesh>
          )}

          {hairStyle === "helmet" && (
            <group position={[0, 0.18, 0.012]}>
              <mesh scale={[1.15, 0.75, 1]} castShadow>
                <circleGeometry args={[0.33, 22, 0, Math.PI]} />
                <FlatMatte2D color="#8E96A0" />
              </mesh>
              {/* Helmet brim & cheek guards */}
              <mesh position={[0, 0.01, 0.002]}>
                <planeGeometry args={[0.78, 0.06]} />
                <FlatMatte2D color="#727A84" />
              </mesh>
              <mesh position={[-0.31, -0.14, 0.001]}>
                <planeGeometry args={[0.11, 0.28]} />
                <FlatMatte2D color="#7D8690" />
              </mesh>
              <mesh position={[0.31, -0.14, 0.001]}>
                <planeGeometry args={[0.11, 0.28]} />
                <FlatMatte2D color="#7D8690" />
              </mesh>
              {/* Top spike */}
              <mesh position={[0, 0.27, 0]}>
                <coneGeometry args={[0.045, 0.1, 4]} />
                <FlatMatte2D color="#9FA7B0" />
              </mesh>
            </group>
          )}

          {/* Render Front Face ONLY when view !== "back" */}
          {view !== "back" && renderFaceFront()}
        </group>
      </group>
    </group>
  );
};
