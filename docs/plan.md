# The plan of an ad: every word you can use in ad.json

One ad is one folder, `ads/<name>/`, with one plan in it, `ad.json`. The names of files start in the main folder of the kit (`talk/anna.mov`). Times are seconds. Where something sits in the picture goes from 0 to 1: `x` 0 is the left edge, 1 the right, `y` 0 the top.

A small complete plan:

```json
{
  "size": "1080x1920",
  "say": [
    {"clip": "talk/dock.mov", "text": "I hadn't been the worst at something in thirty years."},
    {"clip": "talk/dock.mov", "text": "And then twelve strangers ... laughing with me.", "clean": true},
    {"clip": "action/boom.mp4", "moment": 4.32, "seconds": 1.2, "sound": -6},
    {"clip": "talk/anna.mov", "text": "Come out with us one Saturday."}
  ],
  "show": [
    {"cover": "the worst at something", "clip": "action/soaked.mp4", "moment": 7.9, "land": "worst"},
    {"cover": "twelve strangers", "clip": "action/crew-wide.mp4", "from": 2.0, "fit": "band"}
  ],
  "hook": {"text": ["The worst", "in thirty years"], "key": ["worst"], "until": "thirty years"},
  "tags": [{"on": "Come out with us", "text": "Anna", "small": "sails since 2009"}],
  "key": ["worst", "laughing", "Saturday"],
  "end": {"text": "Come sail with us", "small": "Pick a Saturday", "hold": 2.5, "clip": "action/harbor.mp4", "from": 3.0}
}
```

## say: what you hear, in order

Each line is one sentence, or a few in a row, out of one clip.

| Word | What it does |
|---|---|
| `clip` | The film in which it's said |
| `text` | The exact words from `work/talk/lines.md`. For a long part the first words, three dots, the last words: `"And then ... with me."` |
| `after` | The words are said more than once? This takes the first time after that second |
| `pause` | Pauses in this line stay up to this length. Normal is 0.2. For a line that needs its silence 0.6 to 1 |
| `air` | Quiet after the last word. Normal is 0.09 |
| `zoom` | 1.0 is the whole height, 1.2 closer. Two numbers, `[1.0, 1.1]`, move during the line |
| `x`, `y` | Where the middle of the crop is. Normally the tool finds the face by itself |
| `light`, `contrast`, `color` | 1 is unchanged. Small steps, 0.95 or 1.1 |
| `warm` | 0 is unchanged, 0.1 a bit warmer, -0.1 cooler |
| `clean` | `true` takes the room and the noise out of the voice, `0.5` does it lightly |
| `db` | This line louder (`2`) or quieter (`-2`) |

**A clip that speaks for itself** between two sentences has no `text`:

| Word | What it does |
|---|---|
| `clip`, `seconds` | Which one, how long |
| `from` or `moment` | Where it starts, or which second has to be seen. `moment` lands a bit before the middle of the shot |
| `sound` | How loud its own sound is, next to a voice at 0. Normal is -8 |
| `speed` | 0.5 is half as fast. Needs a clip with 60 or more pictures a second |

## show: what you see over the voice

| Word | What it does |
|---|---|
| `cover` | The words during which this clip is on screen, copied from the ad. `"twelve ... with me"` covers a longer part |
| `at` | Instead of `cover`: `[3.2, 5.0]`, seconds in the finished ad. Only for parts without words |
| `clip` | A video or a photo |
| `from` | The second in the clip where it starts |
| `moment` + `land` | Better: the second of the best picture, and the word it has to fall on |
| `speed`, `x`, `y`, `zoom`, `light`, `contrast`, `color`, `warm` | As above. A photo moves in slowly by itself |
| `fit` | `"band"` keeps a wide clip whole, over a dark blurred copy |
| `sound` | Its own sound under the voice, for example -16. Left out: silent |
| `lead`, `tail` | Starts that much earlier (`-0.2`) or later, stays that much longer |
| `after` | The covered words come more than once in the ad? Take the first time after this second |

Two clips overlap: the later one wins. A hole of less than 0.3 seconds between two clips gets closed, so no face flashes up.

## What's written on it

| Word | What it does |
|---|---|
| `hook` | The first line. `text`: a list, one entry for each row. `key`: words in color. `until`: a second, or the last words during which it stays. `y`: another height, 0 is the top edge and 1 the bottom. Without it the line stands at the top, or under the chin if the face is there. `captions_too: true`: captions run under it from the start |
| `captions` | `false` turns them off |
| `key` | Words that get the color in the captions. Few |
| `spell` | `{"cursor": "Codex"}` writes a word differently than the machine heard it. Only for spelling, never to change what somebody said |
| `tags` | Name tags. `on`: the words with which it appears. `text`, `small`, `seconds` (2.5). It waits until the first line is gone, and leaves when the next person talks |
| `end` | `text` (`\n` makes a new row), `small`. **With `hold`, `clip` and `from`** the ad gets longer by that many seconds after the last word, and this clip runs under the text. That's the good way: nobody's words and nobody's face lie under it. With `seconds` instead of `hold` it lies over the last seconds of the ad, and captions stop there |
| `colors` | `{"accent": "#F5A524", "back": "#101010"}` |
| `caption_px`, `caption_y` | Size of the captions on a 1080 wide video, and their height from 0 to 1 |
| `zone` | The part that has to stay free of letters: `{"top": 0.14, "bottom": 0.35, "side": 0.06}` |

## Sound

| Word | What it does |
|---|---|
| `music` | `file`, `from` (where in the song), `db` (under the voice, normal -20), `duck` (how much louder it gets when nobody talks, 6), `out` (fades out at the end, 0.8) |
| `effects` | A list: `file`, `on` (words) or `at` (second), `shift`, `db` (-10) |

## For the whole ad

Every entry may have a `note`, for you: `"note": "Anna said yes on Saturday"`. The tool doesn't read it. Any other word it doesn't know stops the build, so a typing mistake can't hide.

| Word | What it does |
|---|---|
| `size` | `"1080x1920"` reels and stories, `"1080x1350"` feed, `"1920x1080"` landscape |
| `pause`, `air` | As above, for all lines |
| `band_y` | Height of the wide clips with `"fit": "band"`, 0.4 |
| `openings` | Other beginnings of the same ad |

```json
"openings": {
  "b": {
    "say": [{"clip": "talk/anna.mov", "text": "Nobody here will sell you anything."}],
    "hook": {"text": ["Nobody here", "will sell you anything"], "until": "anything"}
  }
}
```

`--opening b` puts these lines in front of `say`, and its `show` and `tags` in front of yours. Clips, tags and effects of the first ad still lie on their own words, even if the new opening says the same words. Everything else in it, like `hook`, replaces the one in the plan. The result lands in `out-b/`, the first ad stays as it is. To swap the first line instead of adding one, leave it out of `say` and make an opening for each: `a`, `b`, `c`.

## When the tool stops

It says what's wrong and where. The usual ones: the words aren't exactly those in lines.md; a clip is too short for the words it covers; `land` names a word that isn't said during that clip; a comma too many in the file. A name of a file that doesn't exist: it says which one you probably meant. Lines that start with **LOOK** aren't mistakes, they're places where you should open the picture or play the second.
