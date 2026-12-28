import {Composition, staticFile, type CalculateMetadataFunction} from 'remotion';
import {Ad} from './Ad';
import type {Timeline} from './layout';

const calculateMetadata: CalculateMetadataFunction<{timeline: Timeline | null}> =
  async ({abortSignal}) => {
    const response = await fetch(staticFile('timeline.json'), {signal: abortSignal});
    if (!response.ok) throw new Error('Cannot read public/timeline.json');
    const timeline: Timeline = await response.json();
    const [width, height] = timeline.size;
    return {width, height, fps: timeline.fps, durationInFrames: timeline.frames,
      props: {timeline}};
  };

export const Root = () => (
  <Composition id="Ad" component={Ad} defaultProps={{timeline: null}}
    calculateMetadata={calculateMetadata} />
);
