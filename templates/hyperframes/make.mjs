// node make.mjs ../../ads/my-ad/out     writes index.html and assets/ here, from that ad's timeline.json and base.mp4
import { copyFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'

const folder = process.argv[2]
if (!folder || !existsSync(join(folder, 'timeline.json'))) {
  console.error('Usage: node make.mjs ../../ads/my-ad/out   (the folder with timeline.json and base.mp4)')
  process.exit(1)
}
const t = JSON.parse(readFileSync(join(folder, 'timeline.json'), 'utf8'))
const { size: [w, h], zone, colors, hook, end, fps } = t
const unit = Math.min(w, h)
const top = zone.top * h
const bottom = (1 - zone.bottom) * h
const center = t.caption_y * h
const half = Math.min(unit * .108, bottom - center, (center - top) / 3)
const side = w * zone.side
const slide = Math.round(unit * .045)
const px = n => n.toFixed(2) + 'px'

mkdirSync('assets/fonts', { recursive: true })
copyFileSync(join(folder, t.base), 'assets/base.mp4')
for (const weight of ['SemiBold', 'ExtraBold']) {
  const file = 'Poppins-' + weight + '.ttf'
  copyFileSync(join('..', '..', 'fonts', file), 'assets/fonts/' + file)
}

// Write the clips now so the editor can see them.
const escape = s => s.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;')
function timing({ s, e }, track) {
  return `data-start="${s}" data-duration="${+(e - s).toFixed(6)}" data-track-index="${track}"`
}
const cut = { s: 0, e: t.seconds }
const keys = (hook?.key ?? []).map(k => k.toLowerCase())
function highlight(line) {
  return line.split(/(\s+)/).map(word => {
    const key = word.toLowerCase().replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, '')
    return keys.includes(key) ? `<span class="accent">${escape(word)}</span>` : escape(word)
  }).join('')
}

const clips = []
if (hook) {
  const lines = hook.text.map(line => `<span class="box">${highlight(line)}</span>`)
  clips.push(`<div id="hook" class="clip" ${timing(hook, 2)} data-track-kind="graphics" data-layout-allow-safe-zone>
    <span class="stack">${lines.join('\n    ')}</span>
  </div>`)
}
const stop = end?.s ?? t.seconds
t.captions.forEach(({ s, e, words }, i) => {
  e = Math.min(e, stop, t.captions[i + 1]?.s ?? stop)
  if (s >= e) return
  const line = words.map(({ w, s, key }) =>
    `<span data-at="${s}"${key ? ' class="accent"' : ''}>${escape(w)}</span>`).join(' ')
  clips.push(`<div id="caption-${i}" class="clip caption" ${timing({ s, e }, 3)} data-track-kind="captions" data-layout-allow-safe-zone>
    <span class="words">${line}</span>
  </div>`)
})
t.tags.forEach((tag, i) => {
  clips.push(`<div id="tag-${i}" class="clip tag" ${timing(tag, 4)} data-track-kind="graphics">
    <span class="plate">${escape(tag.text)}${tag.small ? `<small>${escape(tag.small)}</small>` : ''}</span>
  </div>`)
})
if (end) {
  clips.push(`<div id="end" class="clip" ${timing(end, 5)} data-track-kind="graphics">
    <span class="shade"></span>
    <span class="safe"><span class="stack">${escape(end.text).replaceAll('\n', '<br>')}${end.small ? `<small>${escape(end.small)}</small>` : ''}</span></span>
  </div>`)
}

writeFileSync('index.html', `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=${w}, height=${h}">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face { font-family: Cut; font-weight: 600; src: url('assets/fonts/Poppins-SemiBold.ttf') }
@font-face { font-family: Cut; font-weight: 800; src: url('assets/fonts/Poppins-ExtraBold.ttf') }
* { box-sizing: border-box }
body { margin: 0; width: ${w}px; height: ${h}px }
#root {
  --accent: ${colors.accent}; --back: ${colors.back};
  position: relative; width: 100%; height: 100%;
  font: 800 ${px(unit)}/1.16 Cut, sans-serif; color: ${colors.text};
  text-align: center;
}
video, #end, .shade { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover }
#hook, .caption, .tag, .safe {
  position: absolute; inset-inline: ${px(side)}; display: flex;
  align-items: center; justify-content: center; white-space: nowrap;
}
.stack { display: flex; flex-direction: column; align-items: center; gap: .12em }
.accent { color: var(--accent) }
#hook { top: ${px(hook?.y ? hook.y * h : top)}; height: ${px((center - half - top) * .92)}; align-items: flex-start; z-index: 2 }
#hook .stack { font-size: .084em; letter-spacing: -.035em }
.box { background: var(--back); border-radius: .2em; padding: .14em .32em .17em }
.caption { top: ${px(center - half)}; height: ${px(2 * half)}; z-index: 3 }
.words, .safe .stack { text-shadow: 0 .045em .12em #000c, 0 .015em .045em #000a }
.words { width: 100%; font-size: .083em; letter-spacing: -.025em; white-space: normal; text-wrap: balance }
.words span { white-space: nowrap; opacity: .55; color: inherit }
.tag {
  left: ${px(side + slide)};
  bottom: ${px(h - center + half + .036 * unit)}; height: ${px((center - half - top) * .35)};
  justify-content: flex-start; align-items: flex-end; text-align: left; z-index: 4;
}
.plate {
  font-size: .041em; letter-spacing: -.015em; padding: .35em .58em .39em;
  background: var(--back); border-left: .14em solid var(--accent); border-radius: .15em;
}
small { display: block; font-size: .68em; font-weight: 600; letter-spacing: 0; margin-top: .16em }
#end { z-index: 5 }
.shade { background: black }
.safe { top: ${px(top)}; bottom: ${px(h - bottom + unit * .025)}; align-items: flex-end }
.safe .stack { font-size: .098em; letter-spacing: -.035em; gap: .28em }
.safe small {
  background: var(--accent); color: var(--back); text-shadow: none;
  font-size: .49em; font-weight: 800; padding: .32em .85em; border-radius: 2em; margin: 0;
}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-width="${w}" data-height="${h}" data-fps="${fps}" data-start="0" data-duration="${t.seconds}">
  <video id="picture" class="clip" ${timing(cut, 0)} src="assets/base.mp4" muted playsinline></video>
  <audio id="sound" class="clip" ${timing(cut, 1)} src="assets/base.mp4" data-volume="1"></audio>
  ${clips.join('\n  ')}
</div>
<script>
// Measure the actual type, including padding and spaces.
document.fonts.ready.then(() => {
  for (const text of document.querySelectorAll('.stack, .plate, .words')) {
    const area = text.parentElement
    const style = getComputedStyle(text)
    let size = parseFloat(style.fontSize)
    const caption = text.matches('.words')
    while (Math.max(text.offsetWidth, text.scrollWidth) > area.clientWidth ||
           text.offsetHeight > area.clientHeight ||
           (caption && text.offsetHeight > Math.ceil(2 * parseFloat(style.lineHeight)))) {
      size *= .97
      text.style.fontSize = size + 'px'
      if (size < 1) break
    }
  }

  const tl = gsap.timeline({ paused: true })
  const frame = 1 / ${fps}
  const hook = document.querySelector('#hook')
  if (hook) tl.fromTo('#hook .stack', { y: ${Math.round(unit * .022)} },
    { y: 0, duration: 8 * frame, ease: 'power2.out' }, +hook.dataset.start)

  for (const word of document.querySelectorAll('.words span')) {
    tl.set(word, { opacity: 1, color: word.matches('.accent') ? '${colors.accent}' : '${colors.text}' }, +word.dataset.at)
  }
  for (const tag of document.querySelectorAll('.tag')) {
    const start = +tag.dataset.start
    const duration = +tag.dataset.duration
    const step = Math.min(frame, duration / 14)
    const plate = tag.firstElementChild
    const left = { x: ${-slide}, opacity: 0 }
    tl.fromTo(plate, left, { x: 0, opacity: 1, duration: 8 * step, ease: 'power2.out' }, start)
    tl.to(plate, { ...left, duration: 6 * step, ease: 'power1.inOut' }, start + duration - 6 * step)
  }
  const end = document.querySelector('#end')
  if (end) tl.fromTo('.shade', { opacity: 0 }, { opacity: .45, duration: 10 * frame }, +end.dataset.start)
  tl.set({}, {}, ${t.seconds})
  window.__timelines = window.__timelines || {}
  window.__timelines.main = tl
})
</script>
</body>
</html>
`)
