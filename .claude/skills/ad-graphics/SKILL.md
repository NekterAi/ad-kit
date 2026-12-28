---
name: ad-graphics
description: Put designed captions, titles, name tags, end cards, maps, numbers or any motion graphics on a cut ad with HyperFrames (web page to video) or Remotion (React to video), both ready as templates here. Use it whenever somebody asks for "nicer captions", "animate this", "motion graphics", "a title", "a counter", "HyperFrames", "Remotion", "our own style on top", or when the plain captions of the ad builder aren't enough.
---

# Titles, captions and motion with HyperFrames or Remotion

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

`tools/build_ad.py` already writes a finished ad with captions, first line, name tag and end. **Take this chapter only when you want a look of your own.** Good graphics don't save a weak first line.

## How it fits together

The ad builder writes two files into `ads/<name>/out/`:

- `base.mp4`: the finished cut with sound, without any graphics
- `timeline.json`: every word, clip and text with its time

Both templates read those two files and draw on top. So cut first, graphics last. When the cut changes, you run the template again and everything lands on the new times. **Never type a time into a graphic by hand.**

## Which one?

| | HyperFrames | Remotion |
|---|---|---|
| What you write | A web page: HTML, CSS and a GSAP timeline | React components |
| Take it when | You or the AI want to see and change it quickly, a page is enough | You know React, or you want the same film with a hundred different names in it |
| Price | Free, open source (Apache 2.0) | Free for one person and companies of up to three, business included. Bigger companies need a [license](https://www.remotion.dev/docs/license/pricing.md) |
| Folder here | `templates/hyperframes` | `templates/remotion` |

Don't know? HyperFrames.

## HyperFrames, step by step

    cd templates/hyperframes
    node make.mjs ../../ads/dock/out          writes index.html and assets/ from that ad
    npx hyperframes check                     finds text outside the picture, missing files, wrong times
    npx hyperframes snapshot --at 0.5,6,20    pictures of these seconds. Open them
    npx hyperframes preview                   watch it in the browser, change it
    npx hyperframes render -o ../../ads/dock/out/ad-graphics.mp4

**What makes it work,** because every frame is drawn on its own, by jumping to a time:

- Everything with a time has `class="clip"`, `data-start` and `data-duration`, in seconds.
- One GSAP timeline, paused, registered as `window.__timelines["<id>"]`. Nothing may depend on the clock or on chance, and nothing may be loaded while it plays: no `Date.now()`, no `Math.random()`, no endless loops, no fetch. (The page gets GSAP itself from the internet once, at the start. No internet? Save that file into `assets/` and change the line.)
- The `<video>` is `muted`, its sound is an `<audio id="...">` beside it.
- Fonts and pictures lie in `assets/` and are named without a slash in front.
- Animate `transform` and `opacity` on something **inside** the clip, never the clip's own visibility.
- Look at pictures from the **middle** of every scene before you render, not only at the start.

## Remotion, step by step

    cd templates/remotion
    npm install                               once
    node copy.mjs ../../ads/dock/out
    npm start                                 opens the studio in the browser
    npm run render                            writes out.mp4

- Everything is counted in frames: `useCurrentFrame()`. Never use CSS animations or timers, they don't exist in the finished film.
- `<Sequence from={...} durationInFrames={...}>` is one element with its time, `interpolate()` and `spring()` are the movement.
- Files lie in `public/`, `staticFile('name')` finds them. The film runs through `<OffthreadVideo>`.
- One component for each thing: Hook, Captions, Tag, EndBlock. Change one without touching the others.

## Teach the AI the tool

Both makers publish instructions for AI tools, for Claude Code and for Codex. Install them inside the template folder and your graphics get much better:

    npx skills add heygen-com/hyperframes      choose "Core Skills"
    npx remotion skills add                    inside templates/remotion, after npm install

## What it should look like

- **Two fonts at most, one color that pops,** the rest white and near black.
- White, heavy letters on a dark edge or box. On a 1080 wide video 60 to 90 pixels for captions, up to 100 for the first line.
- Movement in 6 to 10 frames, then stand still. Text that keeps moving can't be read.
- One thing moves at a time. No bouncing on every word.
- A number that gets counted up needs to be true, and to stand still for a second at the end.
- A map, a clock, a tally: good when the ad talks about a place, a time, an amount. Otherwise it's decoration.
- Everything inside the free area: 14 percent from the top, 35 from the bottom, 6 on each side.

Then `python tools/check.py ads/dock/ad.json --video ads/dock/out/ad-graphics.mp4`.
