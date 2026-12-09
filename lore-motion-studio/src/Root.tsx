import React from "react";
import { Composition } from "remotion";
import { Demo10s } from "./demo/Demo10s";
import { AssetPreviewBoard } from "./previews/AssetPreviewBoard";

// MasterVideo is intentionally NOT registered until the preview board is approved.
export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="AssetPreviewBoard" component={AssetPreviewBoard} durationInFrames={300} fps={30} width={1920} height={1080} />
    <Composition id="Demo10s" component={Demo10s} durationInFrames={300} fps={30} width={1920} height={1080} />
  </>
);
