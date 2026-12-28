import {fit, type Box, type Timeline} from './layout';

type Props = {tag: Timeline['tags'][number]; box: Box; age: number; remaining: number};

export function Tag({tag, box, age, remaining}: Props) {
  const {unit, width, height, tagBottom, colors} = box;
  const progress = Math.min(1, age / 8, remaining / 6);
  const inset = unit * 0.034;
  const size = Math.min(unit * 0.042, tagBottom / 3.1);
  const space = width - inset - size * 1.35;

  return (
    <div style={{position: 'absolute', bottom: height - tagBottom,
      left: inset * (1 - (1 - progress) ** 2), opacity: progress,
      background: colors.back, borderRadius: '0.32em', padding: '0.4em 0.6em',
      borderLeft: '0.13em solid ' + colors.accent, fontSize: size}}>
      <div style={{fontSize: fit(tag.text, size, space)}}>{tag.text}</div>
      {tag.small && <div style={{fontWeight: 600, marginTop: '0.16em',
        fontSize: fit(tag.small, size * 0.68, space, 600)}}>{tag.small}</div>}
    </div>
  );
}
