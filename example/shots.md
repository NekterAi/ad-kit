# The example, shot by shot

A made-up little ad, about 14 seconds. It's here so you can see that everything works, and how a plan turns into a film. The person, the 3D clips and the painting company in them are our own or invented.

Build it: `python tools/build_ad.py example/ad.json`, then `python tools/check.py example/ad.json`. Your result lands in `example/out/`. Compare it with `ad.mp4` here.

| Seconds | You hear | You see | Why |
|---|---|---|---|
| 0 to 3 | "Everything you're about to see I built entirely with AI." | The face, the first words big under the chin | A face and a promise in the first second. No logo, no hello |
| 3 to 4.7 | "The 3D, the code" | The room gets built | The word and its proof come together |
| 4.7 to 5.5 | "the websites" | A website falls apart and gets rebuilt | A new picture for each thing he names |
| 5.5 to 7.3 | "the animations, the automations" | The finished website | Stays longer, so the eye can rest |
| 7.3 to 8.3 | "all of it." | Back to the face | The person closes the thought |
| 8.3 to 9.4 | Only the sound of the clip | The numbers change | A breath: the clip speaks for itself |
| 9.4 to 12 | "some of it is just to see if AI could do it or not." | The face, a bit closer | The honest line. That's what makes you like somebody |
| 12 to 14.4 | The sound of the room | The finished room with the last text | The text never lies over a face |

`check.py` will show one LOOK here: one listener hears "could" at 10.7 seconds, the other "can". That's how it should be. A LOOK isn't a mistake, it's a place where a person listens for a second and decides.

What to try: change `"from"` of a clip, take a sentence out, write another `hook`, build again. Under a minute each time with `--quick`.
