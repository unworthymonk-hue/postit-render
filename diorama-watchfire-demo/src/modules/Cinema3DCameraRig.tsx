import React from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export type CameraPresetType =
  | "establishing_pan"
  | "tracking_lead"
  | "crane_reveal"
  | "dialogue_orbit"
  | "tension_push";

export interface Cinema3DCameraProps {
  durationInFrames: number;
  preset?: CameraPresetType;
  fromPos: [number, number, number];
  toPos: [number, number, number];
  fromLookAt: [number, number, number];
  toLookAt: [number, number, number];
  /** Gentle cinema orbit arc in degrees (keep <= 14 deg for dialogue!) */
  orbitArcDeg?: number;
  /** Subtle breathing handheld micro-drift (0.015 to 0.035; never shaky cam!) */
  handheldStrength?: number;
  impactFrames?: number[];
  shakeIntensity?: number;
  fov?: number;
  /** Optional smooth FOV zoom (e.g., 42 -> 36 for emotional compression) */
  toFov?: number;
}

/**
 * Professional Scene-Motivated 3D Cinema Camera Rig
 * - Uses smooth filmic Bezier S-curves matched to shot preset
 * - Guarantees continuous living lens motion (no awkward dead stops mid-shot)
 * - 100% deterministic from useCurrentFrame() for parallel local rendering
 */
export const Cinema3DCameraRig: React.FC<Cinema3DCameraProps> = ({
  durationInFrames,
  preset = "dialogue_orbit",
  fromPos,
  toPos,
  fromLookAt,
  toLookAt,
  orbitArcDeg = 0,
  handheldStrength = 0.022,
  impactFrames = [],
  shakeIntensity = 0.12,
  fov = 38,
  toFov,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { camera } = useThree();

  // Choose professional easing curve matched to shot intent
  const easingFn =
    preset === "tracking_lead"
      ? Easing.bezier(0.18, 0.05, 0.82, 0.95)
      : preset === "crane_reveal"
      ? Easing.bezier(0.32, 0.0, 0.22, 1.0)
      : preset === "tension_push"
      ? Easing.bezier(0.15, 0.0, 0.35, 1.0)
      : Easing.bezier(0.25, 0.1, 0.25, 1.0);

  const t = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: easingFn,
  });

  const lx = interpolate(t, [0, 1], [fromLookAt[0], toLookAt[0]]);
  const ly = interpolate(t, [0, 1], [fromLookAt[1], toLookAt[1]]);
  const lz = interpolate(t, [0, 1], [fromLookAt[2], toLookAt[2]]);

  let cx = interpolate(t, [0, 1], [fromPos[0], toPos[0]]);
  let cy = interpolate(t, [0, 1], [fromPos[1], toPos[1]]);
  let cz = interpolate(t, [0, 1], [fromPos[2], toPos[2]]);

  if (orbitArcDeg !== 0) {
    const arcRad = ((orbitArcDeg * (t - 0.5)) * Math.PI) / 180;
    const relX = cx - lx;
    const relZ = cz - lz;
    cx = lx + relX * Math.cos(arcRad) - relZ * Math.sin(arcRad);
    cz = lz + relX * Math.sin(arcRad) + relZ * Math.cos(arcRad);
  }

  // Subtle organic breathing drift (slow cinema rhythm, never jittery)
  const driftX = Math.sin(frame / (fps * 1.15)) * handheldStrength;
  const driftY = Math.cos(frame / (fps * 1.45)) * (handheldStrength * 0.7);

  // Damped 3D XY impact shake
  let shakeX = 0;
  let shakeY = 0;
  for (const imp of impactFrames) {
    const dt = frame - imp;
    if (dt >= 0 && dt <= 10) {
      const decay = Math.exp(-dt * 0.4);
      shakeX += decay * Math.sin(dt * 3.1) * shakeIntensity;
      shakeY += decay * Math.cos(dt * 3.9) * shakeIntensity;
    }
  }

  const activeFov = toFov !== undefined ? interpolate(t, [0, 1], [fov, toFov]) : fov;
  if (camera instanceof THREE.PerspectiveCamera) {
    camera.fov = activeFov;
    camera.updateProjectionMatrix();
  }
  camera.position.set(cx + driftX + shakeX, cy + driftY + shakeY, cz);
  camera.lookAt(lx, ly, lz);

  return null;
};

/**
 * Fast 8-Frame 3D Foreground Occluder Wipe (ZERO 1-second stalled black pillars!)
 * Sweeps cleanly across the near-camera plane in 8 frames (0.26s at 30fps).
 */
export const FastForegroundWipe3D: React.FC<{
  startFrame: number;
  durationFrames?: number;
  color?: string;
  direction?: "right_to_left" | "left_to_right";
}> = ({
  startFrame,
  durationFrames = 8,
  color = "#1A2230",
  direction = "right_to_left",
}) => {
  const frame = useCurrentFrame();
  const { camera } = useThree();

  if (frame < startFrame || frame > startFrame + durationFrames) return null;

  const p = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.45, 0, 0.55, 1),
  });

  const xOffset =
    direction === "right_to_left"
      ? interpolate(p, [0, 1], [2.4, -2.4])
      : interpolate(p, [0, 1], [-2.4, 2.4]);

  // Place closely in front of camera along its local forward axis
  const forward = new THREE.Vector3(0, 0, -1.6).applyQuaternion(camera.quaternion);
  const right = new THREE.Vector3(xOffset, 0, 0).applyQuaternion(camera.quaternion);
  const pos = camera.position.clone().add(forward).add(right);

  return (
    <mesh position={[pos.x, pos.y, pos.z]} quaternion={camera.quaternion}>
      <planeGeometry args={[1.35, 3.6]} />
      <meshBasicMaterial color={color} />
    </mesh>
  );
};
