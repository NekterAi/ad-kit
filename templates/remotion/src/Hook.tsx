import {fit, type Box, type Timeline} from './layout';

type Props = {hook: NonNullable<Timeline['hook']>; box: Box; age: number};

export function Hook({hook, box, age}: Props) {
  const {colors, width, height, unit} = box;
  const max = Math.min(unit * 0.088, height / (1.7 * hook.text.length + 0.3));
  const size = Math.min(...hook.text.map(line => fit(line, max, width - max * 0.68)));
  const shift = size * 0.3 * Math.max(0, 1 - age / 8) ** 2;
  const clean = (word: string) => word.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
  const keys = hook.key.map(clean);

  return (
    <div style={{display: 'grid', justifyItems: 'center', gap: '0.09em',
      fontSize: size, transform: 'translateY(' + shift + 'px)'}}>
      {hook.text.map((line, i) => (
        <div key={i} style={{background: colors.back, borderRadius: '0.2em', padding: '0.15em 0.34em'}}>
          {line.split(/(\s+)/).map((word, j) => {
            const key = keys.includes(clean(word));
            return <span key={j} style={{color: key ? colors.accent : colors.text}}>{word}</span>;
          })}
        </div>
      ))}
    </div>
  );
}
