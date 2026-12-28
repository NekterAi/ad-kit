# Graphics with HyperFrames

Turns a cut ad into a web page with captions, first line, name tag and end, and films that page. You can change every bit of it.

Needs Node.js 22.19 or newer and ffmpeg.

    node make.mjs ../../ads/my-ad/out                  writes index.html and assets/ (base.mp4 and timeline.json have to be in that folder)
    npx hyperframes check                              looks for mistakes
    npx hyperframes snapshot --at 0.5,6,20             pictures of these seconds, open them
    npx hyperframes preview                            watch and change it in the browser
    npx hyperframes render -o ../../ads/my-ad/out/ad-graphics.mp4

- The look (fonts, sizes, colors, how things move) stands in `make.mjs`, inside the page it writes. Change it there, not in `index.html`: that gets written again each time.
- The colors come from `colors` in the ad's plan.
- `npx` downloads HyperFrames the first time. It's open source, Apache 2.0: https://github.com/heygen-com/hyperframes
- HyperFrames animates with GSAP, which is free for ads and websites under its own license: https://gsap.com/community/standard-license/
- Teach your AI the tool: `npx skills add heygen-com/hyperframes`, choose "Core Skills".
- When an AI runs `check` or `snapshot`, HyperFrames leaves a small browser open to be faster next time. `HYPERFRAMES_NO_WARM_CHECK=1` in front of the command stops that (PowerShell: `$env:HYPERFRAMES_NO_WARM_CHECK=1` once before it).
