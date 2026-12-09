import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { computeShake } from "../../utils/deterministic";

export interface CameraRigProps {
  children: React.ReactNode;
  durationInFrames: number;
  scaleFrom?: number;      // Ken Burns start
  scaleTo?: number;        // Ken Burns end
  panX?: number;           // total horizontal drift in px across the shot
  panY?: number;
  impactFrames?: number[]; // local frames where a damped shake fires
  shakeIntensity?: number;
  snapZoomAt?: number;     // local frame to start a 10f bezier snap zoom
  snapZoomTo?: number;
}

// Always-on living camera: Ken Burns + pan + damped impact shake + snap zoom.
export const CameraRig: React.FC<CameraRigProps> = ({
  children,
  durationInFrames,
  scaleFrom = 1.0,
  scaleTo = 1.06,
  panX = 0,
  panY = 0,
  impactFrames = [],
  shakeIntensity = 9,
  snapZoomAt,
  snapZoomTo = 1.35,
}) => {
  const frame = useCurrentFrame();

  let scale = interpolate(frame, [0, durationInFrames], [scaleFrom, scaleTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  if (snapZoomAt !== undefined) {
    const z = interpolate(frame, [snapZoomAt, snapZoomAt + 10], [1, snapZoomTo], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.bezier(0.22, 1, 0.36, 1),
    });
    scale *= z;
  }

  const px = interpolate(frame, [0, durationInFrames], [-panX / 2, panX / 2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const py = interpolate(frame, [0, durationInFrames], [-panY / 2, panY / 2], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const shake = impactFrames.reduce(
    (acc, f) => {
      const s = computeShake(frame, f, shakeIntensity);
      return { x: acc.x + s.x, y: acc.y + s.y };
    },
    { x: 0, y: 0 }
  );

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill
        style={{
          transform: `translate(${px + shake.x}px, ${py + shake.y}px) scale(${scale})`,
          transformOrigin: "50% 50%",
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
