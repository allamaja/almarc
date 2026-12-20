import React from 'react';
import {Composition} from 'remotion';
import {Project, defaultProps} from './Project';
import type {ProjectProps} from './Project';

// Satu komposisi generik. Ukuran, fps, dan durasi datang dari props yang disusun adapter Python.
export const Root: React.FC = () => (
  <Composition
    id="MofProject"
    component={Project as React.FC<any>}
    width={defaultProps.width}
    height={defaultProps.height}
    fps={defaultProps.fps}
    durationInFrames={defaultProps.total}
    defaultProps={defaultProps as any}
    calculateMetadata={({props}) => {
      const p = props as unknown as ProjectProps;
      return {width: p.width, height: p.height, fps: p.fps, durationInFrames: p.total};
    }}
  />
);
