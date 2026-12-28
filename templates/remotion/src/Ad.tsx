import {useEffect, useState} from 'react';
import {AbsoluteFill, OffthreadVideo, staticFile, useCurrentFrame, useDelayRender} from 'remotion';
import {Hook} from './Hook';
import {Captions} from './Captions';
import {Tag} from './Tag';
import {EndBlock} from './EndBlock';
import {layout, type Timeline} from './layout';

const fonts = `
  @font-face { font-family: Poppins; font-weight: 600;
    src: url("${staticFile('Poppins-SemiBold.ttf')}") format("truetype"); }
  @font-face { font-family: Poppins; font-weight: 800;
    src: url("${staticFile('Poppins-ExtraBold.ttf')}") format("truetype"); }
`;

export function Ad({timeline}: {timeline: Timeline | null}) {
  const frame = useCurrentFrame();
  const {delayRender, continueRender, cancelRender} = useDelayRender();
  const [handle] = useState(() => delayRender('Loading Poppins'));
  const [ready, setReady] = useState(false);

  useEffect(() => {
    Promise.all([600, 800].map(weight => document.fonts.load(weight + ' 100px Poppins')))
      .then(() => setReady(true)).catch(cancelRender);
  }, [cancelRender]);
  useEffect(() => {
    if (ready) continueRender(handle);
  }, [ready, handle, continueRender]);

  if (!timeline) return null;
  const {base, fps, hook, captions, tags, end} = timeline;
  const box = layout(timeline);
  const {top, left, width, height, colors} = box;
  const time = frame / fps;
  const active = (part?: {s: number; e: number}) => !!part && time >= part.s && time < part.e;
  const group = captions.find(active);
  const tag = tags.find(active);

  return (
    <AbsoluteFill style={{fontFamily: 'Poppins', fontWeight: 800, color: colors.text,
      whiteSpace: 'nowrap', lineHeight: 1.2}}>
      <style>{fonts}</style>
      <OffthreadVideo src={staticFile(base)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      {ready && end && active(end) && <EndBlock end={end} box={box} age={frame - end.s * fps} />}
      {ready && !active(end) && (
        <div style={{position: 'absolute', top, left, width, height}}>
          {hook && active(hook) && <div style={{position: 'absolute', width: '100%', top: hook.y ? hook.y * timeline.size[1] - top : 0}}>
            <Hook hook={hook} box={box} age={frame - hook.s * fps} />
          </div>}
          {group && <Captions group={group} box={box} time={time} />}
          {tag && <Tag tag={tag} box={box} age={frame - tag.s * fps} remaining={tag.e * fps - frame} />}
        </div>
      )}
    </AbsoluteFill>
  );
}
