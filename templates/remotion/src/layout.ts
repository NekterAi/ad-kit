type Timed = {s: number; e: number};
type Label = Timed & {text: string; small: string};
type Word = Timed & {w: string; key?: boolean};

export type Timeline = {
  size: [number, number];
  fps: number;
  frames: number;
  base: string;
  colors: {accent: string; text: string; back: string};
  zone: {top: number; bottom: number; side: number};
  caption_y: number;
  hook?: Timed & {text: string[]; key: string[]; y?: number};
  captions: (Timed & {words: Word[]})[];
  tags: Label[];
  end?: Label;
};

export function layout({size: [w, h], zone, caption_y, colors}: Timeline) {
  const unit = Math.min(w, h);
  const left = w * zone.side;
  const top = h * zone.top;
  const width = w - 2 * left;
  const height = h * (1 - zone.bottom) - top;
  const y = h * caption_y - top;
  // Leave room above both caption lines for the tag.
  const captionSize = Math.min(unit * 0.078, (height - y) / 1.3, y / 2);
  const tagBottom = y - 1.25 * captionSize - Math.min(unit * 0.04, y * 0.1);
  return {left, top, width, height, unit, colors, y, captionSize, tagBottom};
}

export type Box = ReturnType<typeof layout>;

// Measure in the loaded font. Leave a little room for rounding.
let pen: CanvasRenderingContext2D;
export function fit(text: string, size: number, width: number, weight = 800) {
  pen ??= document.createElement('canvas').getContext('2d')!;
  pen.font = weight + ' 100px Poppins';
  return Math.min(size, (98 * width) / pen.measureText(text).width);
}
