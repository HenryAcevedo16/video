import React from 'react';
import {AbsoluteFill, Composition, interpolate, registerRoot, useCurrentFrame} from 'remotion';

function Phase0({transparent = false}: {transparent?: boolean}) {
  const frame = useCurrentFrame();
  const offset = interpolate(frame, [0, 24], [120, 0], {extrapolateRight: 'clamp'});
  const progress = interpolate(frame, [0, 89], [0, 1]);

  return (
    <AbsoluteFill style={{backgroundColor: transparent ? 'transparent' : '#0f172a', color: '#f8fafc', fontFamily: 'Arial, sans-serif'}}>
      <div style={{position: 'absolute', left: 90, top: 760, width: 900, height: 400,
        display: 'grid', placeItems: 'center', backgroundColor: transparent ? 'rgba(30, 64, 175, 0.5)' : '#1e40af', borderRadius: 32,
        transform: `translateY(${offset}px)`, fontSize: 72}}>
        Remotion · Fase 0
      </div>
      <div style={{position: 'absolute', left: 90, bottom: 320, height: 24, width: 900 * progress,
        backgroundColor: '#38bdf8', borderRadius: 12}} />
    </AbsoluteFill>
  );
}

function Root() {
  return (
    <>
      <Composition id="Phase0" component={Phase0} width={1080} height={1920} fps={30} durationInFrames={90} />
      <Composition id="Phase0Alpha" component={Phase0} defaultProps={{transparent: true}}
        width={1080} height={1920} fps={30} durationInFrames={90} />
    </>
  );
}

registerRoot(Root);
