import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {Main} from './Main.jsx';

const defaults = {
  width: 1080, height: 1920, fps: 30, frames: 90, scene: 'kitchen', theme: {}, names: [], cast: {},
  chunks: [], levels: [], fx: [], emotes: [], sfx: [],
};

registerRoot(() => (
  <Composition
    id="Main"
    component={Main}
    durationInFrames={defaults.frames}
    fps={defaults.fps}
    width={defaults.width}
    height={defaults.height}
    defaultProps={defaults}
    calculateMetadata={({props}) => ({
      durationInFrames: props.frames, fps: props.fps, width: props.width, height: props.height,
    })}
  />
));
