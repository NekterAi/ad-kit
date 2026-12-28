---
name: sort-footage
description: Go through raw footage - long interviews, event films, dozens of action clips - and turn it into a list of sentences with times and a list of clips with their best second. Use it whenever somebody drops clips into the folder, says "here's our footage", "find the good parts", "what do we have", "go through this film", "find where he says ...", or before any paper edit or cut. Also joins the sound of a separate microphone to the picture.
---

# Turn hours of film into a list you can search

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

Two folders, two tools. Never change, move or rename the original files.

    talk/      films and clips in which somebody talks
    action/    clips in which something happens

## Films with talking

    python tools/talk.py talk

It writes every sentence with its file and time into `work/talk/lines.md`, and a strip of pictures for each clip. One minute of work for about five minutes of talking. Then:

1. Look at the picture strips: who talks from when to when, where, how close. When a film has several people or places in it, every line carries a number, `[p1]`, `[p2]`, and `<film>-who.jpg` shows one picture for each. The numbers compare places, not faces: two people sitting in the same spot can get the same one. Write it into `work/talk/people.md` as "p2: man in gray cap, on the truck". **Never guess who somebody is from their face.** The human adds names.
2. Read **all** of lines.md. Mark sentences with these letters: **H** could open an ad, **P** proves something, **D** answers a doubt, **F** is funny or honest, **A** is an ask. No letter for praise and filler.
3. Write the best ones, up to twenty, into `work/talk/best.md`: exact words, file, time, letter, one short reason.
4. The words were written down by a machine, and "not sure" marks the ones it guessed. You can't listen. **So before a line goes into an ad, the human plays it once.** Give them the list with file and time. Names, numbers and slang are where it gets things wrong. `python tools/talk.py talk --model medium.en` hears better and takes three times as long.
5. Read the line under each film: "Face brightness 57 of 100, good" is fine. Too dark, too bright or a voice that's hardly louder than the noise is said there too, with what to write into the plan.

**A finished film with music and captions in it?** You can find the good sentences in it, but don't cut the ad out of it: the music jumps at every cut and the old captions stay in the picture. Take the time from there and get the same second from the raw film.

**A very long film?** Take out the part you need without losing quality, then work with that:

    ffmpeg -ss 1:02:10 -to 1:06:40 -i talk/long.mp4 -c copy talk/long-part1.mp4

**A separate microphone or recorder?** Clap once at the start of the recording, or just let both run. This finds the place where both fit and writes a new film with the good sound:

    python tools/sync.py talk/interview.mov sound/mic1.wav

## Clips with action

    python tools/clips.py action

It measures every clip and photo and makes two kinds of pictures: `sheet-1.jpg` (then `sheet-2.jpg` and so on) with every clip on it, and `moments/<folder-clip>.jpg`, picture by picture around the seconds where something seems to happen. **The tool guesses, you look.** For every clip, open both and write into `work/clips/clips.json`:

| Field | What goes in |
|---|---|
| `shows` | What you see, plainly: "two buggies over the dune, sand flies, no faces". Search words the next person would use |
| `moment` | The exact time of the best picture, read off the picture-by-picture strip: the wheel leaves the ground, the ball hits, the face breaks into a laugh |
| `ok` | "yes", or why not: "out of focus", "shaky", "too dark" |
| `use_from`, `use_to` | Only if a part of it is good: the seconds you may use. The ad builder warns when a shot goes past them |

These notes are for you and the next session. In the plan of an ad you write the `moment` again, next to the clip.

A sudden sound is a good hint and a bad clock: filmed from 30 meters away it arrives about three pictures late. The moment comes from the picture.

**How to choose between two clips of the same thing:** the one in which something changes. Then the one with a face in it. Then the sharper one. The prettiest wide shot loses against a shaky clip of somebody falling into the water and laughing.

## What you hand over

Tell the human in five lines: how many minutes of talking and how many clips, the three strongest sentences with their times, the strongest clips, up to five, with their pictures, **what's missing** (no quiet clip, nobody says what it costs, no upright clip).
