# Graphics with Remotion

The same as the HyperFrames folder, but written in React. Each part is its own file in `src/`: Hook, Captions, Tag, EndBlock.

Needs a current Node.js and ffmpeg.

    npm install                                        once, downloads Remotion
    node copy.mjs ../../ads/my-ad/out                  takes base.mp4, timeline.json and the fonts into public/
    npm start                                          opens the studio in the browser
    npm run render                                     writes out.mp4

- Sizes and distances stand in `src/layout.ts`, the look in the four parts.
- Another ad: run `copy.mjs` again with its folder. Length and size come from its timeline.
- Teach your AI the tool: `npx remotion skills add`.
- **License:** Remotion is free for one person and for companies of up to three people, also for business. Bigger companies need a paid one: https://www.remotion.dev/docs/license/pricing.md
