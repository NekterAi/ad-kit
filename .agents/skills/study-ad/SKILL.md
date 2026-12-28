---
name: study-ad
description: Watch a video ad picture by picture and take it apart - first frame, first three seconds, every cut, every word, sound, proof, the ask - then compare many ads and find what nobody does. Use it whenever somebody puts a video in the folder and says "look at this ad", "why does this work", "break this down", "study these ads", "what are others doing", or before any new ad idea. Also for your own ad before and after an edit.
---

# Watch an ad, picture by picture

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

## How an AI watches a video

You can't open a video. You get pictures, words and numbers, and you're only as good as the pictures you ask for. So work in three passes, from far away to very close:

1. **The whole thing.** Two pictures a second on one sheet, with the time over every picture. This shows the order, the places, how often it cuts, what comes back.
2. **The seconds that count.** Ten pictures a second for the first three seconds, and for every cut the last picture before it and the first one after it. This shows how a cut is made: on which word, in the middle of which movement.
3. **Every picture.** Thirty a second for half a second, only where something is odd or has to be exact: a flash, a jump, the frame where the ball leaves the ground.

Why not everything at thirty a second? A 40 second ad has 1,200 pictures. You'd pay for all of them and see less, because one changed picture drowns in hundreds that are the same. Far first, then close, is how an editor looks too.

**What the pictures can't tell you:** how it sounds, how a voice feels, what happens between two pictures you didn't ask for. Say so instead of guessing. `tools/listen.py` can hand the sound to a model that hears.

**Details worth knowing** (Claude, read in December 2026, [vision docs](https://platform.claude.com/docs/en/build-with-claude/vision)): a picture may be 8,000 pixels wide, but everything over 2,576 pixels on the long side is made smaller first (1,568 on older models). It costs one token for each square of 28 by 28 pixels. With more than 20 pictures in one go, each may have at most 3,000 pixels a side. So: small text in a corner of a big sheet gets lost. Cut that part out, make it bigger, look again.

    python tools/watch_ad.py study/01.mp4                    report, sheets, first frame, first three seconds, every cut
    ffmpeg -ss 7.2 -t 0.6 -i study/01.mp4 -vf "scale=360:-2,tile=6x3" -frames:v 1 close.jpg     18 pictures in a row from second 7.2

## Get the ads

The human opens Meta's Ad Library (facebook.com/ads/library), searches a word a customer would type, and records the screen while the ad plays, with sound. TikTok shows top ads in its Creative Center.

**No ads to study yet?** Start with your own: your last ads, or the best clips you ever posted. Then do this part when the human has an hour.

Pick 8 to 12 ads: different companies, half of them old, half new, all with a person talking. For each one the human writes down who runs it, since when, how many versions, and the text around it. Put them into `study/`. When the cards are done, delete the recordings and the folders the tool made. Your cards stay. Never reuse a clip, a sentence or a picture.

## Look at one ad

Run the tool. Then look in this order, and don't open report.md before step 4. Write down each step before the next one.

1. **first.jpg, the first frame only.** What would a thumb see in half a second? Who or what is it, what's already moving, which words are there?
2. **opening.jpg, the first three seconds.** What changes, and when? When do you know what this is about?
3. **All sheets, without the words.** Can you follow it with the sound off? Write one sentence: what is this ad about?
4. **The words in report.md, without the pictures.** Read them out loud in your head. Where would you leave?
5. **cuts-1.jpg, the picture before and after each cut.** What does it cut away from, and to what?
6. **Together, sentence by sentence.** What does each sentence do, and what is on the screen at that moment?

**When a person is in the shot:**

| Look at | Ask |
|---|---|
| Eyes | Into the lens, just beside it (an interview, or reading?), or at something they're doing? |
| Distance | How much of the picture is the face? Does that change, and on which word? |
| Second one | Is the person already in the middle of something, or getting ready to talk? |
| Hands | Holding, pointing, working, or parked? |
| Place | What does the room tell you before they say a word? Would another room say more? |
| Who they are to the viewer | Founder, expert, member, customer, friend? How do you know, and by which second? |
| Text | Only the spoken words, or something else? How many texts at once? |
| The ask | Which second, how many words, one thing or three? |

**When action clips are cut into the talking:**

| Look at | Ask |
|---|---|
| The way out | On which word does the face leave? The start of a sentence, or the exact thing that's named? |
| The start of the clip | Does it begin before the action, in it, or after it? How many pictures until something happens? |
| Its job | Does it prove the sentence, show what words can't, or only fill a hole? |
| The length | How long does each clip stay? Do they get faster anywhere? |
| The way back | Is the face back for a feeling, an opinion, the ask? Or just because the clips ran out? |
| Its sound | Do you hear the engine, the splash, the laugh? For how long, and does the voice stop for it? |
| Repeats | Is the same clip there twice? |

**One card for each ad,** into `study/cards/01.md`:

```
Ad:            who runs it, running since, length, words, words a minute
First frame:   (seen)
First line:    (exact words)
It's clear what this is about at: __ s
Person:        role, eyes, distance, place
Sentence map:  time | what they say, in short | its job | what's on screen
Jobs to pick from: stop, name the problem, prove, explain, answer a doubt, ask
Action clips:  how many, seconds each, share of the ad, the best cut and why
Proof:         what is shown, what is only claimed
I'd leave at:  __ s, because
Worth taking:  the shape, in one sentence, without their words
Not worth taking:
Seen / measured / guess: mark every line
```

## Look at all of them together

Put the cards into one table: length, words, type of first line, second the topic is clear, the person's role, when the face first leaves, share of action, kind of proof, the ask. Then write `patterns.md` with five short parts:

1. **What nearly all do.** Viewers have seen this a hundred times. Sometimes it's needed (a clear ask), often it's wallpaper.
2. **What only one or two do.** Describe it, don't praise it.
3. **What nobody does or says.** Go back to answers 3, 4 and 7 in the brief. What is true, and missing from all twelve ads?
4. **Three shapes we could use,** each with what it takes to film.
5. **How sure we are.** Strong hint: several companies do the same thing, or one company keeps making new versions of it. Weak hint: it has run for long. No hint: we like it.

An open space isn't proof either. It's a thing to test.
