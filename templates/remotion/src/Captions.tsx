import {fit, type Box, type Timeline} from './layout';

type Group = Timeline['captions'][number];
type Props = {group: Group; box: Box; time: number};

export function Captions({group: {words}, box, time}: Props) {
  const {captionSize, y, colors, width} = box;
  const sizeFor = (line: Group['words']) =>
    fit(line.map(word => word.w).join(' '), Infinity, width);

  // Try each space as a break. Keep the largest readable size.
  let rows = [words];
  const oneLine = sizeFor(words);
  let size = oneLine;
  for (let i = 1; i < words.length && oneLine < captionSize; i++) {
    const pair = [words.slice(0, i), words.slice(i)];
    const next = Math.min(...pair.map(sizeFor));
    if (next > size) {
      size = next;
      rows = pair;
    }
  }

  return (
    <div style={{position: 'absolute', top: y, width, transform: 'translateY(-50%)',
      textAlign: 'center', fontSize: Math.min(size, captionSize),
      textShadow: '0 0.035em 0.08em #000c, 0 0.06em 0.2em #0009'}}>
      {rows.map((line, i) => (
        <div key={i}>
          {line.map(({w, s, key}, j) => (
            <span key={j} style={{opacity: time < s ? 0.55 : 1,
              color: key && time >= s ? colors.accent : colors.text}}>
              {j > 0 ? ' ' : ''}{w}
            </span>
          ))}
        </div>
      ))}
    </div>
  );
}
