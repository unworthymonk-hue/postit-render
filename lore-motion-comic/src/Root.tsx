import React from "react";
import { Composition } from "remotion";
import { AssetPreviewBoard, PREVIEW_CARDS, PREVIEW_FRAMES_PER_CARD } from "./previews/AssetPreviewBoard";
import { Demo10s, DEMO_DURATION_FRAMES } from "./demo/Demo10s";

// MasterVideo is registered only after AssetPreviewBoard approval (Stage 3).
export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="AssetPreviewBoard"
      component={AssetPreviewBoard}
      durationInFrames={PREVIEW_CARDS * PREVIEW_FRAMES_PER_CARD}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Demo10s"
      component={Demo10s}
      durationInFrames={DEMO_DURATION_FRAMES}
      fps={30}
      width={1920}
      height={1080}
    />
  </>
);
