import React from 'react';
import {AbsoluteFill, Sequence} from 'remotion';
import {Captions, Shot1, Shot2, Shot3, StoneWipe} from './Shots';

export const SHOT_FRAMES = {s1: 102, s2: 96, s3: 102} as const; // 3.4s / 3.2s / 3.4s @30fps

export const MasterVideo: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <Sequence from={0} durationInFrames={SHOT_FRAMES.s1}>
      <Shot1 />
    </Sequence>
    <Sequence from={102} durationInFrames={SHOT_FRAMES.s2}>
      <Shot2 />
    </Sequence>
    <Sequence from={198} durationInFrames={SHOT_FRAMES.s3}>
      <Shot3 />
    </Sequence>
    <Sequence from={188} durationInFrames={20}>
      <StoneWipe />
    </Sequence>
    <Sequence from={0} durationInFrames={300}>
      <Captions />
    </Sequence>
  </AbsoluteFill>
);
