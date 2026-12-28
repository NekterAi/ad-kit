---
name: cut-ad
description: Build a finished vertical ad out of talking clips and action clips - tight cuts in the voice, action laid over the right words, sound, color, captions, several openings - from one plan file. Use it whenever somebody says "edit this", "cut the ad", "merge the clips", "put the b-roll in", "make it faster", "make a second version", "shorter version", "square version", "another hook", or gives a paper edit and wants a video.
---

# Cut talking and action into one ad

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

## How it works

The voice is the spine. It never stops and never jumps. Action clips lie on top of it, exactly on the words they belong to, and then the face comes back. All of it stands in one plan, `ads/<name>/ad.json`. You write the plan, the tool builds the ad. [docs/plan.md](../../../docs/plan.md) explains every word you can use in it.

    python tools/build_ad.py ads/dock/ad.json --plan       checks the plan and prints the shot list. Seconds
    python tools/build_ad.py ads/dock/ad.json --quick      small version, to feel the rhythm
    python tools/build_ad.py ads/dock/ad.json              the finished ad

Work in that order. Change the plan, not the video. **Each version is a new folder** (`ads/dock-v2`), never write over an ad somebody has seen.

## Step 1: the voice

Put the sentences of the paper edit into `say`. The words in the plan have to be exactly the ones in lines.md, the tool finds them and cuts there:

- It cuts by the sound, not by the times of the words. Those stretch the ends. It starts about two pictures before the first sound and stops right after the last one.
- In a quiet recording it takes out breaths and clicks and shortens every pause to 0.2 seconds. When the place is loud it can't hear where a pause starts, so it follows the times of the words, and says so. It leaves a little air at the end of a sentence. Two sentences without air melt into one.
- **It can't know which pause is good.** The half second before somebody admits something is the best part of the ad. Give that line `"pause": 0.8` and pauses up to that length stay.
- Normal speed. If it feels slow, cut words, don't speed up a person.
- A line from an echoing hall or with a fan in it gets `"clean": true`. That takes the room and the noise out. It can't save a voice under an engine. Try it alone first: `python tools/voice.py talk/clip.mov`.
- **Two recordings from different places in one ad sound glued together.** Take the lines of one ad from one place, or put a clip with its own sound over the change.

Build it with `--quick` and only the voice. Does it make sense with your eyes closed? Then go on. If not, no clip will save it.

## Step 2: the action

For every sentence ask: **does the face carry it, or does something prove it?**

- The face stays for what's personal, for the turn and for the ask.
- A clip comes when something is named or claimed. It has to **show it, prove it, or say the opposite**. A clip that's only pretty is a break, and people leave in breaks.
- **On the word.** The clip appears on the word it belongs to or a blink before it, never after. That's `cover`.
- **Start late in the clip, but before the moment.** Two or three pictures of approach, then it happens. With `moment` and `land` you say: the splash falls on the word "worst".
- **Cut in the movement, not after it.** Leave while something still moves.
- **Loud and quiet:** a calm sentence over a wild clip is stronger than a wild sentence over a wild clip.
- Clips stay 0.8 to 2.5 seconds, a really good one up to 3.5. Shorter than 0.4 is a flash. A run of three clips getting shorter (1.2, 0.8, 0.5) builds up to a sentence, once in an ad.
- When the face comes back, it stays at least a second. Under half a second the tool says so.
- **Let one clip speak.** Once in the ad stop the voice for a second and leave the engine, the splash or the laugh alone. In `say`: a line without words, with `seconds` and `sound`. It wakes everybody up.
- The same second never twice.
- How much? Look at the shot list. For this kind of ad 40 to 60 percent action is a good start. Under 25 percent it's an interview. Over 75 percent nobody knows who's talking.

**The first two seconds:** start with the strongest sentence, not with a montage. Or start with one clip that raises a question, with its own sound, and the voice within the first second. The logo can wait until the end.

## Step 3: jumps

Same person, a piece taken out in the middle: the head jumps. Put a clip over it. If there's none, the tool moves in a bit closer after the cut, so it looks like a second camera. No soft fades between two shots of a face.

## Step 4: landscape film into an upright ad

- The tool looks for the face in every single shot and crops around it, so one long film with two people or two places is fine. When it finds none, it says at which second. Look at every talking shot anyway: two people in a picture, somebody who walks, a hand that gets cut off. `x` moves the crop, `[0.3, 0.6]` moves it during the shot.
- An action clip in which everything is important, wide: `"fit": "band"`. It stays whole, over a dark blurred copy of itself. Not more than two of those in an ad.
- A picture blown up more than about 1.9 times gets soft. The tool tells you.

## Step 5: words on the screen

- **The first line** (`hook`): the first spoken words, three to six of them, big, one word in color.
- **Captions** are exactly what's said, two or three words at a time, sometimes four when the last word would stand alone. The tool makes them. Words the machine writes wrong go into `spell`.
- **A name tag** (`tags`) when somebody new talks: first name and one fact. It waits for the first line and leaves with the person.
- One text at a time.
- For Instagram and Facebook keep every letter out of the top 14 percent, the bottom 35 percent and 6 percent on each side. The tool keeps to that.
- **The end** (`end`): what to do, in four words, and one line below it. Two and a half seconds of their own, over a clip, after the last word (`hold`).

## Step 6: sound

- Voice clear, everything else far below it. Music 18 to 21 dB under the voice, a little louder where nobody talks. If anybody mentions the music, it's too loud.
- Cutting a fast part to music? `python tools/beats.py music/track.mp3` lists the beats and the big hits. Put a clip change on a beat, and the best moment on a hit. The voice doesn't follow the beat.
- Few effects, quiet and soft. No beeps, no whoosh on every cut. When in doubt, none: the real sound of the clip is better.
- Finished at -14 LUFS, highest peak under -1. The tool does that.
- **Where to get music:** Meta's own [Sound Collection](https://www.facebook.com/sound/collection/) is free for ads on Facebook and Instagram.

## Step 7: color

Phones, drones and action cameras don't match. Per line or clip: `light`, `contrast`, `color`, `warm`. Small steps: 1.05, not 1.5. First make the faces alike, then the skies. Work on the whole picture, so people keep looking like themselves.

**Look at the face at full size before anything else.** The most common fault with phone films: forehead, nose and hands burnt out to white. iPhones film in HDR, that holds far more light than a normal video, and most programs squeeze it down badly. The tool does it for you: it finds the face, sets the light so the skin sits in the middle, and lets the bright spots run out softly. `talk.py` writes the result into lines.md ("Face brightness 57 of 100, good"). Between 45 and 75 is fine. Still too bright or too dark in the picture: `light` 0.9 or 1.1 on that line. What was already white in a normal, non-HDR film can't be brought back by anybody: film it again or use another line.

## Step 8: more than one

- **Three openings of the same ad:** put them under `openings` in the same plan and build each with `--opening b`. It lands in `out-b/`. Same rest, so the numbers tell you something.
- **A preview picture for each:** `python tools/cover.py ads/dock/out/base.mp4` shows 18 sharp ones with their time, `--at 7.40` saves one in full size. For opening b take `out-b/base.mp4`. Open eyes, or the action at its peak. Many people see this picture first.
- **Other sizes:** `"size": "1080x1350"` for the feed, `"1920x1080"` for YouTube. Look at every crop again.
- **A shorter one:** take out whole sentences. Never speed it up.

## Step 9: show it early

Rough, within the hour, on a phone, sound on. Say three things: what's new, what nobody has heard or watched yet, and one question. Collect all points of a round, then make one new version. After two rounds the fault isn't in the edit: go back to the words.

## A feeling for speed

We measured 23 short talking videos of two creators whose editing we like. In 18 of them by the first: a new picture every 1.5 seconds, the face cut every 1.7 seconds, 36 seconds long. In five by the second: about 40 percent split screen, 45 percent full-screen pictures, 15 percent only the face. Those were normal posts, not ads. Use it as a feeling, not as a rule. A quiet one-take ad breaks all of it on purpose.
