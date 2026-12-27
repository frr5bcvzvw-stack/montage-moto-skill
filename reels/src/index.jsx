import React from 'react';
import {registerRoot, Composition} from 'remotion';
import {DropFx} from './DropFx.jsx';
import {IphonePlayer} from './IphonePlayer.jsx';

// Example values: pass the real song with --props=son.json
const song = {title: 'Titre du son', artist: 'Artiste', cover: 'pochette.png', start: 60, duration: 180, tint: 'rgba(150,60,20,.55)', x: 88, y: 84};
registerRoot(() => <>
  {/* 3 stacked passes of 1440x810: sparks behind the rider, sparks in front, light */}
  <Composition id="DropFx" component={DropFx} width={1440} height={2430} fps={120} durationInFrames={408} />
  {/* 3 stacked passes of 1440x810: interface on black, on white, glass mask */}
  <Composition id="IphonePlayer" component={IphonePlayer} defaultProps={song} width={1440} height={2430} fps={120} durationInFrames={288} />
</>);
