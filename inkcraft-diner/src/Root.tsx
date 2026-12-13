import React from 'react';
import { Composition } from 'remotion';
import { MidnightDinerDemo } from './scenes/MidnightDinerDemo';
import { AssetPreviewBoard } from './scenes/AssetPreviewBoard';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Mode A Default: 9:16 Vertical Shorts (1080x1920, 30fps, 10s / 300 frames) */}
      <Composition
        id="Demo10s"
        component={MidnightDinerDemo}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
      />

      {/* Optional 16:9 Widescreen Preview (1920x1080, 30fps, 10s / 300 frames) */}
      <Composition
        id="Demo10sWidescreen"
        component={MidnightDinerDemo}
        durationInFrames={300}
        fps={30}
        width={1920}
        height={1080}
      />

      {/* Pre-Animation Preview & Tweak Gate Board (1920x1080, 180 frames) */}
      <Composition
        id="AssetPreviewBoard"
        component={AssetPreviewBoard}
        durationInFrames={180}
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};
