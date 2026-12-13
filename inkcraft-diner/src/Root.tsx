import React from 'react';
import { Composition } from 'remotion';
import { Demo10s } from './compositions/Demo10s';
import { AssetPreviewBoard } from './compositions/AssetPreviewBoard';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="Demo10s"
        component={Demo10s}
        durationInFrames={300}
        fps={30}
        width={1080}
        height={1920}
      />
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
