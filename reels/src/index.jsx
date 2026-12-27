import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {DropFx} from './DropFx.jsx';
// 3 stacked passes of 1440x810: sparks behind the rider, sparks in front, light
registerRoot(() => <Composition id="DropFx" component={DropFx} width={1440} height={2430} fps={120} durationInFrames={408} />);
