import {AbsoluteFill} from 'remotion';
import {fit, type Box, type Timeline} from './layout';

type Props = {end: NonNullable<Timeline['end']>; box: Box; age: number};

// Sits low in the safe area, so a face behind it stays free.
export function EndBlock({end, box, age}: Props) {
  const {top, height, width, unit, colors} = box;
  const lines = end.text.split('\n');
  const size = Math.min(...lines.map(line => fit(line, Math.min(unit * 0.096, height / 4), width)));
  const small = Math.min(unit * 0.046, height / 9);

  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: 'black', opacity: 0.45 * Math.min(1, age / 10)}} />
      <div style={{position: 'absolute', top, height: height - unit * 0.025, width: '100%', display: 'flex',
        flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', gap: small * 0.5}}>
        <div style={{fontSize: size, textAlign: 'center', textShadow: '0 0.04em 0.12em #0009'}}>
          {lines.map((line, i) => <div key={i}>{line}</div>)}
        </div>
        {end.small && <div style={{background: colors.accent, color: colors.back, borderRadius: '2em',
          padding: '0.32em 0.85em', fontSize: fit(end.small, small, width - small * 1.7)}}>{end.small}</div>}
      </div>
    </AbsoluteFill>
  );
}
