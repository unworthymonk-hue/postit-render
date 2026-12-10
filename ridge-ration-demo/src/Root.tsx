import { Composition, useCurrentFrame } from 'remotion';
import { Frame } from './Frame';

const MasterVideo = () => <Frame frame={useCurrentFrame()} />;

export const Root = () => (
  <Composition id="MasterVideo" component={MasterVideo} durationInFrames={300} fps={30} width={1920} height={1080} />
);
