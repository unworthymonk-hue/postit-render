import React from "react";
import { Composition } from "remotion";
import { Demo10s } from "./Demo10s";
import { AssetPreviewBoard } from "./AssetPreviewBoard";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="AssetPreviewBoard"
      component={AssetPreviewBoard}
      durationInFrames={1}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Demo10s"
      component={Demo10s}
      durationInFrames={300}
      fps={30}
      width={1920}
      height={1080}
    />
  </>
);
