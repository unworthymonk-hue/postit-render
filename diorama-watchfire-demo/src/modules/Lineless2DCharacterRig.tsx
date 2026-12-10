import React, { useMemo, useRef } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";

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
  | "walk_and_eat"
  | "eat"
  | "shiver"
  | "talk_gesturing"
  | "hands_on_hips"
  | "clasped_warm"
  | "climb_back"
  | "wave"
  | "scratch_head";

export interface Lineless2DCharacterProps {
  /** World 3D coordinates where the character's shoes rest cleanly on the 3D ground/ledge */
  position: [number, number, number];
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
  billboardMode?: "soft_clamped" | "full_y" | "fixed_standee";
  maxBillboardYawDeg?: number;
  baseRotationY?: number;
}

const FlatMatte2D: React.FC<{
  color: string;
  opacity?: number;
}> = ({ color, opacity = 1 }) => (
  <meshStandardMaterial
    color={color}
    roughness={0.96}
    metalness={0.0}
    side={THREE.DoubleSide}
    transparent={opacity < 1}
    opacity={opacity}
  />
);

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

function createTrapezoidShape(topW: number, botW: number, h: number): THREE.Shape {
  const s = new THREE.Shape();
  s.moveTo(-botW / 2, 0);
  s.lineTo(botW / 2, 0);
  s.lineTo(topW / 2, h);
  s.lineTo(-topW / 2, h);
  s.closePath();
  return s;
}

/** Curved organic eyebrow arc shape (NEVER a flat stiff rectangle) */
function createCurvedBrowShape(w = 0.21, thickness = 0.042, arch = 0.036): THREE.Shape {
  const hw = w / 2;
  const s = new THREE.Shape();
  s.moveTo(-hw, 0);
  s.quadraticCurveTo(0, arch + thickness, hw, 0);
  s.quadraticCurveTo(hw + 0.01, -thickness * 0.5, hw - 0.01, -thickness * 0.7);
  s.quadraticCurveTo(0, arch - thickness * 0.15, -hw + 0.01, -thickness * 0.7);
  s.quadraticCurveTo(-hw - 0.01, -thickness * 0.5, -hw, 0);
  return s;
}

/** Wrapped lower-jaw beard shape matching the exact curvature of the head capsule */
function createWrappedBeardShape(w = 0.635, h = 0.38): THREE.Shape {
  const hw = w / 2;
  const s = new THREE.Shape();
  s.moveTo(-hw, 0.12);
  s.quadraticCurveTo(-hw * 0.55, 0.01, 0, 0.02);
  s.quadraticCurveTo(hw * 0.55, 0.01, hw, 0.12);
  s.lineTo(hw, -0.02);
  s.quadraticCurveTo(hw, -h, 0, -h);
  s.quadraticCurveTo(-hw, -h, -hw, -0.02);
  s.closePath();
  return s;
}

/** Soft Lineless Hand with Rounded Palm + Thumb + Optional Locked Bread Prop */
const LinelessHand2D: React.FC<{
  skinColor: string;
  side: "left" | "right";
  y?: number;
  holdingBread?: boolean;
  biteTaken?: boolean;
}> = ({ skinColor, side, y = -0.28, holdingBread = false, biteTaken = false }) => {
  const dir = side === "left" ? 1 : -1;
  return (
    <group position={[0, y, 0.004]}>
      {holdingBread && (
        <group position={[0, -0.055, 0.002]} rotation={[0, 0, dir * 0.2]}>
          <mesh castShadow>
            <circleGeometry args={[0.105, 18]} />
            <FlatMatte2D color="#C4823E" />
          </mesh>
          <mesh position={[0, 0.01, 0.002]}>
            <circleGeometry args={[0.078, 16]} />
            <FlatMatte2D color="#E3B375" />
          </mesh>
          {biteTaken && (
            <mesh position={[dir * 0.055, -0.025, 0.004]}>
              <circleGeometry args={[0.044, 12]} />
              <FlatMatte2D color="#F5DFC0" />
            </mesh>
          )}
        </group>
      )}
      <mesh castShadow>
        <circleGeometry args={[0.072, 18]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
      <mesh position={[dir * 0.056, 0.022, 0.001]}>
        <circleGeometry args={[0.036, 14]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
      <mesh position={[-dir * 0.018, -0.04, 0.001]}>
        <circleGeometry args={[0.044, 14]} />
        <FlatMatte2D color={skinColor} />
      </mesh>
    </group>
  );
};

/**
 * Verified Diorama Lineless 2D Character Rig v2 (Mathematically FK-Tested Arm Angles!)
 * - Zero black outlines, fuller closely-spaced legs, curved brows, wrapped lower-jaw beard
 * - All arm rotation signs verified in Three.js (+Z = viewer RIGHT, -Z = viewer LEFT)
 * - Supports walk_and_eat simultaneous locomotion + eating!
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
  beardColor = "#8A8884",
  hasBeard = false,
  hasStubble = false,
  shirtColor = "#DDD2BE",
  vestOrCloakColor = "#8B6A47",
  garmentStyle = "cloak",
  pantsColor = "#5B5046",
  shoeColor = "#3E2F26",
  hasBelt = false,
  blinkOffsetFrames = 0,
  billboardMode = "soft_clamped",
  maxBillboardYawDeg = 24,
  baseRotationY = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { camera } = useThree();
  const rootRef = useRef<THREE.Group>(null);

  const heightScale =
    archetype === "kid" ? 0.74 : archetype === "guard" ? 1.08 : 1.0;

  // 1. DETERMINISTIC 3D X/Z WALK CYCLE
  const wantsWalk =
    action === "walk_in" || action === "walk_across" || action === "walk_and_eat";
  const isWalking =
    (action === "walk_in" || action === "walk_and_eat")
      ? frame < walkStartFrame + walkDurationFrames
      : action === "walk_across";

  const walkT = wantsWalk
    ? interpolate(
        frame,
        [walkStartFrame, walkStartFrame + walkDurationFrames],
        [0, 1],
        { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
      )
    : 1;

  const worldX = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[0], position[0]]) : position[0];
  const worldY = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[1], position[1]]) : position[1];
  const worldZ = walkFrom ? interpolate(walkT, [0, 1], [walkFrom[2], position[2]]) : position[2];

  const stridePhase = isWalking ? (frame - walkStartFrame) * 0.36 : 0;
  const walkBounceY = isWalking ? Math.abs(Math.sin(stridePhase)) * 0.07 : 0;
  const walkBodyTiltZ = isWalking ? Math.sin(stridePhase) * 0.038 : 0;
  const leftLegRot = isWalking ? Math.sin(stridePhase) * 0.38 : 0;
  const rightLegRot = isWalking ? -Math.sin(stridePhase) * 0.38 : 0;

  // 2. SOFT CLAMPED Y-AXIS BILLBOARDING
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

  // 3. BREATHING, SHIVERING, TALKING & 6-BEAT EATING
  const breath = Math.sin((frame + blinkOffsetFrames) / (fps * 0.55));
  const torsoBreathY = breath * 0.018;
  const shiverX = action === "shiver" ? Math.sin(frame * 2.1) * 0.016 : 0;
  const shiverTilt = action === "shiver" ? Math.sin(frame * 1.9) * 0.022 : 0;

  const isEatingMode = action === "eat" || action === "walk_and_eat";
  const eatLocal = isEatingMode ? Math.max(0, (frame - actionStartFrame) % 72) : -1;
  const eatLift = isEatingMode
    ? eatLocal < 22
      ? interpolate(eatLocal, [6, 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
      : eatLocal < 34
      ? 1
      : interpolate(eatLocal, [34, 48], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
    : 0;
  const eatBiteTaken = isEatingMode && eatLocal >= 26;
  const isChewing = isEatingMode && eatLocal >= 30 && eatLocal <= 60;
  const chewScaleX = isChewing ? 1 + Math.sin(eatLocal * 1.05) * 0.036 : 1;
  const chewScaleY = isChewing ? 1 - Math.sin(eatLocal * 1.05) * 0.024 : 1;

  // Natural 3-frame blink + eye-lead pupil glances
  const blinkCycle = (frame + blinkOffsetFrames) % Math.round(fps * 3.1);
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
  if (isEatingMode && eatLocal >= 0 && eatLocal < 14) {
    curLookX = 0.42;
    curLookY = -0.6;
  }

  // Smooth syllable-paced talking mouth (7 frames per syllable -> NO rapid flickering!)
  let activeMouth: MouthMood = mouthMood;
  if (isEatingMode) {
    if (eatLocal >= 17 && eatLocal < 26) activeMouth = "wide_open";
    else if (eatLocal >= 26 && eatLocal <= 60) activeMouth = "chew_closed";
  } else if (isTalking || action === "talk_gesturing") {
    const syllable = Math.floor(frame / 7) % 6;
    const states: MouthMood[] = ["wide_open", "neutral", "round_o", "wide_open", "neutral", "smile"];
    activeMouth = states[syllable];
  }

  // Head nod / climb look / breathing sway
  const climbShift = action === "climb_back" ? Math.sin(frame * 0.16 + blinkOffsetFrames) * 0.045 : 0;
  const headTiltZ =
    Math.sin((frame + blinkOffsetFrames) / (fps * 0.95)) * 0.04 +
    (isTalking || action === "talk_gesturing" ? Math.sin(frame * 0.28) * 0.05 : 0) +
    (isEatingMode && eatLocal >= 24 && eatLocal <= 30 ? -0.06 : 0) +
    shiverTilt +
    climbShift;

  // =========================================================================
  // 4. PYTHON-FK VERIFIED ARM ROTATIONS (ZERO INVERTED ARMS!)
  // Left Arm (x=-0.26):  negative = OUTWARD (-X), positive = INWARD (+X)
  // Right Arm (x=+0.26): positive = OUTWARD (+X), negative = INWARD (-X)
  // =========================================================================
  let leftUpperRot = isWalking ? -Math.sin(stridePhase) * 0.42 : -0.10 - breath * 0.03;
  let rightUpperRot = isWalking ? Math.sin(stridePhase) * 0.42 : +0.10 + breath * 0.03;
  let leftForeRot = +0.06;
  let rightForeRot = -0.06;

  if (action === "shiver") {
    // Crossed arms snugly hugging torso at chest height (y=0.44)
    const trem = Math.sin(frame * 1.9) * 0.05;
    leftUpperRot = +0.14 + trem;
    leftForeRot = +1.52;
    rightUpperRot = -0.14 - trem;
    rightForeRot = -1.52;
  } else if (action === "clasped_warm") {
    // Both hands meet cleanly at upper chest below beard (y=0.56) rubbing warmly
    const rub = Math.sin(frame * 0.42) * 0.11;
    leftUpperRot = -0.12;
    leftForeRot = +2.22 + rub;
    rightUpperRot = +0.12;
    rightForeRot = -2.22 - rub;
  } else if (action === "hands_on_hips") {
    // Elbows jut cleanly outward (+-0.44), fists rest directly on belt (+-0.25, y=0.26)
    const breatheFlare = breath * 0.04;
    leftUpperRot = -0.68 - breatheFlare;
    leftForeRot = +1.42 + breatheFlare;
    rightUpperRot = +0.68 + breatheFlare;
    rightForeRot = -1.42 - breatheFlare;
  } else if (action === "climb_back") {
    // Both arms raised up beside head gripping stepped 3D ledge with alternating climb reach
    const reachL = Math.sin(frame * 0.16 + blinkOffsetFrames) * 0.18;
    const reachR = -reachL;
    leftUpperRot = -1.85 + reachL;
    leftForeRot = -0.55;
    rightUpperRot = +1.85 + reachR;
    rightForeRot = +0.55;
  } else if (action === "wave") {
    rightUpperRot = +2.15;
    rightForeRot = +0.45 + Math.sin(frame * 0.45) * 0.35;
  } else if (action === "scratch_head") {
    rightUpperRot = +2.15;
    rightForeRot = +1.55 + Math.sin(frame * 0.5) * 0.12;
  } else if (action === "talk_gesturing") {
    // Natural outward conversational gesture (never crossed over belly!)
    const g = Math.sin(frame * 0.28) * 0.2;
    leftUpperRot = -0.22 - g * 0.35;
    leftForeRot = +0.92;
    rightUpperRot = +0.68 + g;
    rightForeRot = +1.28 + g * 0.5;
  }

  if (isEatingMode) {
    // Right arm smoothly lifts bread straight to mouth (y=0.80 + bread offset = 0.86)
    rightUpperRot = interpolate(eatLift, [0, 1], [-0.15, -0.95]);
    rightForeRot = interpolate(eatLift, [0, 1], [-0.75, -1.95]);
  }

  // Memoized 2D geometries
  const geos = useMemo(() => {
    const headGeo = new THREE.ShapeGeometry(createCapsuleShape(0.62, 0.72, 0.29), 24);
    const torsoGeo = new THREE.ShapeGeometry(
      createTrapezoidShape(
        garmentStyle === "cloak" ? 0.58 : 0.50,
        garmentStyle === "cloak" ? 0.88 : garmentStyle === "tabard" ? 0.64 : 0.56,
        0.78
      )
    );
    // Fuller legs (0.165 width — eliminates chopstick legs!)
    const legGeo = new THREE.ShapeGeometry(createCapsuleShape(0.165, 0.56, 0.055), 14);
    const armGeo = new THREE.ShapeGeometry(createCapsuleShape(0.14, 0.31, 0.06), 12);
    const browGeo = new THREE.ShapeGeometry(createCurvedBrowShape(0.21, 0.044, 0.038), 14);
    const beardGeo = new THREE.ShapeGeometry(createWrappedBeardShape(0.635, 0.38), 24);
    return { headGeo, torsoGeo, legGeo, armGeo, browGeo, beardGeo };
  }, [garmentStyle]);

  const sleeveColor = garmentStyle === "vest" ? shirtColor : vestOrCloakColor;
  const eyeCenterY = 0.03;
  const eyeSpacing = 0.135;

  const renderFaceFront = () => (
    <group position={[0, 0, 0.008]}>
      {/* Oversized Touching White Oval Eyes */}
      {[-eyeSpacing, eyeSpacing].map((ex, idx) => (
        <group key={idx} position={[ex, eyeCenterY, 0]}>
          {isBlinking ? (
            <mesh position={[0, -0.01, 0.006]}>
              <planeGeometry args={[0.24, 0.026]} />
              <FlatMatte2D color="#3B2B22" />
            </mesh>
          ) : (
            <>
              <mesh scale={[1, 1.12, 1]}>
                <circleGeometry args={[0.14, 24]} />
                <FlatMatte2D color="#FFFFFF" />
              </mesh>
              <group position={[curLookX * 0.048, curLookY * 0.042, 0.003]}>
                <mesh>
                  <circleGeometry args={[0.048, 18]} />
                  <FlatMatte2D color="#5A3E2D" />
                </mesh>
                <mesh position={[0, 0, 0.001]}>
                  <circleGeometry args={[0.026, 14]} />
                  <FlatMatte2D color="#151313" />
                </mesh>
                <mesh position={[-0.016, 0.016, 0.002]}>
                  <circleGeometry args={[0.011, 10]} />
                  <FlatMatte2D color="#FFFFFF" />
                </mesh>
              </group>

              {/* Flat Skin-Toned Expressive Eyelid Masks */}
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
                <mesh position={[0, 0.102, 0.006]} rotation={[0, 0, idx === 0 ? -0.34 : 0.34]}>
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

          {/* Curved Organic Arc Eyebrows hugging upper eye */}
          <mesh
            geometry={geos.browGeo}
            position={[
              0,
              eyelidMood === "wide_fear"
                ? 0.19
                : eyelidMood === "angry_v"
                ? 0.15
                : 0.168,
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
                ? 0.06
                : -0.06,
            ]}
          >
            <FlatMatte2D color={hairColor} />
          </mesh>
        </group>
      ))}

      {/* Wrapped Curved Lower-Jaw Beard or Subtle Stubble */}
      {hasBeard && (
        <mesh geometry={geos.beardGeo} position={[0, -0.03, 0.004]} castShadow>
          <FlatMatte2D color={beardColor} />
        </mesh>
      )}
      {hasStubble && !hasBeard && (
        <mesh geometry={geos.beardGeo} position={[0, -0.04, 0.003]} scale={[0.98, 0.92, 1]}>
          <FlatMatte2D color="#8A6952" opacity={0.26} />
        </mesh>
      )}

      {/* Expressive Mouth Swaps */}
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
          <mesh>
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
            <mesh scale={[1.22, 0.85, 1]}>
              <circleGeometry args={[0.074, 18]} />
              <FlatMatte2D color="#4B2220" />
            </mesh>
            <mesh position={[0, 0.032, 0.001]}>
              <planeGeometry args={[0.105, 0.024]} />
              <FlatMatte2D color="#F5F2EB" />
            </mesh>
          </group>
        )}
        {activeMouth === "round_o" && (
          <mesh>
            <circleGeometry args={[0.052, 16]} />
            <FlatMatte2D color="#4B2220" />
          </mesh>
        )}
        {activeMouth === "chew_closed" && (
          <mesh position={[0, 0.008, 0]}>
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
      {/* FULLER CLOSELY-SPACED LEGS & FLAT-BOTTOMED DOME SHOES */}
      <group position={[-0.115, 0.56, -0.004]} rotation={[0, 0, leftLegRot]}>
        <mesh geometry={geos.legGeo} position={[0, -0.26, 0]} castShadow>
          <FlatMatte2D color={pantsColor} />
        </mesh>
        <mesh position={[-0.02, -0.54, 0.002]} scale={[1.45, 0.65, 1]} castShadow>
          <circleGeometry args={[0.11, 16, 0, Math.PI]} />
          <FlatMatte2D color={shoeColor} />
        </mesh>
      </group>

      <group position={[0.115, 0.56, -0.002]} rotation={[0, 0, rightLegRot]}>
        <mesh geometry={geos.legGeo} position={[0, -0.26, 0]} castShadow>
          <FlatMatte2D color={pantsColor} />
        </mesh>
        <mesh position={[0.02, -0.54, 0.002]} scale={[1.45, 0.65, 1]} castShadow>
          <circleGeometry args={[0.11, 16, 0, Math.PI]} />
          <FlatMatte2D color={shoeColor} />
        </mesh>
      </group>

      {/* TORSO + GARMENT + ARTICULATED ARMS */}
      <group position={[0, 0.52 + torsoBreathY, 0]}>
        <mesh geometry={geos.torsoGeo} castShadow>
          <FlatMatte2D color={garmentStyle === "vest" ? shirtColor : vestOrCloakColor} />
        </mesh>

        {garmentStyle === "vest" && view !== "back" && (
          <group position={[0, 0, 0.003]}>
            <mesh position={[-0.14, 0.38, 0]}>
              <planeGeometry args={[0.21, 0.72]} />
              <FlatMatte2D color={vestOrCloakColor} />
            </mesh>
            <mesh position={[0.14, 0.38, 0]}>
              <planeGeometry args={[0.21, 0.72]} />
              <FlatMatte2D color={vestOrCloakColor} />
            </mesh>
          </group>
        )}

        {garmentStyle === "tabard" && view !== "back" && (
          <mesh position={[0, 0.44, 0.004]} rotation={[0, 0, Math.PI / 4]}>
            <planeGeometry args={[0.15, 0.15]} />
            <FlatMatte2D color="#E0BA4E" />
          </mesh>
        )}

        {hasBelt && (
          <group position={[0, 0.22, 0.005]}>
            <mesh>
              <planeGeometry args={[0.6, 0.09]} />
              <FlatMatte2D color="#3A281C" />
            </mesh>
            {view !== "back" && (
              <mesh position={[0, 0, 0.002]}>
                <planeGeometry args={[0.125, 0.105]} />
                <FlatMatte2D color="#E0BA4E" />
              </mesh>
            )}
          </group>
        )}

        {garmentStyle === "cloak" && (
          <mesh position={[0, 0.39, 0.003]}>
            <planeGeometry args={[0.022, 0.74]} />
            <FlatMatte2D color="#6A4F33" opacity={0.55} />
          </mesh>
        )}

        {/* LEFT ARTICULATED ARM */}
        <group position={[-0.26, 0.68, 0.007]} rotation={[0, 0, leftUpperRot]}>
          <mesh geometry={geos.armGeo} position={[0, -0.135, 0]} castShadow>
            <FlatMatte2D color={sleeveColor} />
          </mesh>
          <group position={[0, -0.27, 0.002]} rotation={[0, 0, leftForeRot]}>
            <mesh geometry={geos.armGeo} position={[0, -0.135, 0]} castShadow>
              <FlatMatte2D color={sleeveColor} />
            </mesh>
            <LinelessHand2D skinColor={skinColor} side="left" />
          </group>
        </group>

        {/* RIGHT ARTICULATED ARM (Holds Bread Prop during eating) */}
        <group position={[0.26, 0.68, 0.009]} rotation={[0, 0, rightUpperRot]}>
          <mesh geometry={geos.armGeo} position={[0, -0.135, 0]} castShadow>
            <FlatMatte2D color={sleeveColor} />
          </mesh>
          <group position={[0, -0.27, 0.002]} rotation={[0, 0, rightForeRot]}>
            <mesh geometry={geos.armGeo} position={[0, -0.135, 0]} castShadow>
              <FlatMatte2D color={sleeveColor} />
            </mesh>
            <LinelessHand2D
              skinColor={skinColor}
              side="right"
              holdingBread={isEatingMode}
              biteTaken={eatBiteTaken}
            />
          </group>
        </group>

        {/* HEAD GROUP */}
        <group
          position={[0, 1.08, 0.014]}
          rotation={[0, 0, headTiltZ]}
          scale={[chewScaleX, chewScaleY, 1]}
        >
          <mesh geometry={geos.headGeo} castShadow>
            <FlatMatte2D color={skinColor} />
          </mesh>

          {view !== "back" && (
            <mesh position={[0, -0.28, 0.002]} scale={[1.2, 0.55, 1]}>
              <circleGeometry args={[0.22, 18]} />
              <FlatMatte2D color="#DCAA82" opacity={0.2} />
            </mesh>
          )}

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
              <mesh position={[0, 0.27, 0]}>
                <coneGeometry args={[0.045, 0.1, 4]} />
                <FlatMatte2D color="#9FA7B0" />
              </mesh>
            </group>
          )}

          {view !== "back" && renderFaceFront()}
        </group>
      </group>
    </group>
  );
};
