import React from 'react';
import {Composition} from 'remotion';
import {MasterVideo, SHOT_FRAMES} from './MasterVideo';
import {Shot1, Shot2, Shot3} from './Shots';

const common = {fps: 30, width: 1920, height: 1080} as const;

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="MasterVideo" component={MasterVideo} durationInFrames={300} {...common} />
    <Composition id="Shot1" component={Shot1} durationInFrames={SHOT_FRAMES.s1} {...common} />
    <Composition id="Shot2" component={Shot2} durationInFrames={SHOT_FRAMES.s2} {...common} />
    <Composition id="Shot3" component={Shot3} durationInFrames={SHOT_FRAMES.s3} {...common} />
  </>
);
