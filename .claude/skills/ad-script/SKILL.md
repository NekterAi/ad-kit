---
name: ad-script
description: Turn an idea into the exact words of an ad - a new script, or a "paper edit" made of real sentences from interviews - then attack it with a fresh reader before anybody films or cuts. Use it whenever somebody says "write the script", "write the ad", "hooks", "first lines", "make this shorter", "does this sound like a person", "cut this interview into an ad", or wants a script checked.
---

# Write it, or find it in what they already said

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

## How many words fit

| The ad | Words | What fits in |
|---|---|---|
| 15 seconds | 35 to 45 | One point and the ask |
| 30 seconds | 80 to 95 | One point, proof, one doubt, the ask |
| 40 seconds | 105 to 125 | The same with a small story. Longer needs a reason |

Most people talk at 160 to 190 words a minute on camera. Time the real person once, then use that number. If something gets shown or done in silence, take those seconds off first.

## Way one: the paper edit (you have interviews or an event film)

Real sentences beat written ones. People at an event say things nobody could write.

1. Run `python tools/talk.py talk`, then read **all** of `work/talk/lines.md` before you pick anything.
2. Mark every sentence that is concrete, surprising, funny or honest. Skip the praise: "it was amazing" is worth nothing, "I laughed so hard I had to pull over" is an ad.
3. Take **one** thought. Lay the sentences in this order: the strongest one first, then the one that explains it, then proof, then the ask. The order they were said in doesn't matter. **What they meant does:** never cut a sentence so that it says something else, and don't put an answer behind a question it didn't answer.
4. Copy the sentences word for word, with file and time. Read them after each other out loud. Where it bumps, look for another sentence before you write a new one.
5. Something is missing, mostly the first line or the ask? Then that one line gets filmed, by the same person, in a similar place. One line, not a whole new shoot.
6. Beside every sentence goes the clip that proves it or shows it. No clip for a sentence? Then it's the face, or the sentence goes.

Write the paper edit as a table: `nr | who | file, time | exact words | seconds | face or which clip | why it's here`. The human reads this table before anything gets cut. It takes one minute and saves a day.

## Way two: write it new

Write three first lines and one script that starts with your pick:

1. **First line (the first 4 seconds).** One whole thought. It names the thing, or shows it.
2. **Bridge (1 or 2 seconds).** Answers the "so?" in their head.
3. **Proof.** As early as you can. Something happens or something is shown.
4. **How it works.** Three steps at most, in one sentence.
5. **The doubt.** Say it the way they'd say it, then answer it.
6. **The ask.** What to tap and what happens after. One thing.

**Ways to open** (made up, a piano teacher and a sailing club):

| Type | Line |
|---|---|
| In the middle of it | (plays eight bars, stops) That's where everybody stops. |
| A confession | I hadn't been the worst at something in thirty years. |
| A test for right now | Put your right hand flat on the table. Lift only your ring finger. |
| The thing they do | You sit down, play the same song from fourth grade, and close the lid. |
| Against the usual advice | I don't let new students practice scales. |
| Honest limit | If you want to play Chopin by summer, I'm the wrong teacher. |
| What it isn't | Nobody here is going to sell you anything on Saturday. |
| A straight question | When did you last play something new? |

**Rules that came out of real rewrites:**

- Don't read the picture out loud. The picture shows it, the voice reacts to it.
- It's a story told to a friend, not a list of steps.
- Join short sentences. Five full stops in a row sound like a robot, or a commercial.
- Start at the worry, not at the feature.
- Aim the first line at them. "I" works there when it's a confession, an opinion or a limit that costs you something.
- The first words on the screen are the first words spoken.
- Every sentence needs a picture. No picture? Then the sentence goes.
- A fact that needs "about" or "up to" isn't ready for an ad yet.
- Nothing that goes stale: no month, no "only three spots", unless it's true and somebody will take it down in time.
- Leave a few human words in: honestly, look, so. Not in front of every sentence.
- Out: game changer, unlock, transform, journey, next level, "in this video", "stop scrolling", long dashes.

**The human reads it out loud, once, standing up.** Wherever they trip, the line is wrong, not the person. If they say it differently, their version wins, word for word. Then write the rule behind it into this list.

**Under every script goes a short list:** each strong sentence, and the clip, person or number that backs it up. Save the spoken words alone as `scripts/1.txt`.

## Attack it before you film or cut

This costs ten minutes and can save a shooting day. Do it in a **fresh session or a subagent that gets only the words and the first frame**, not your reasons. Whoever wrote it can't see the holes. Tell it: "Find the weakest line. Don't be nice. Don't rewrite."

| Attack | The question | It fails when |
|---|---|---|
| The thumb | Only the first frame and the first line. Would you stay? | You need the second line to understand the first |
| The stranger | Somebody who has never heard of this person or field | One word needs an explanation |
| Sound off | Only pictures and captions | You can't say what it's about |
| The skeptic | "Says who?" after every sentence | Two in a row have no answer |
| The nasty comment | Write the three worst comments this will get | One of them is right |
| The swap | Put a competitor's name in | It still works |
| The friend | Would they say this sentence at a dinner table? | You'd laugh at them |
| The person quoted | Would they agree with how their sentence is used? | They'd say "that's not what I meant" |
| The scissors | Take out each sentence, one at a time | Nobody misses it. Then it goes |
| The shoot | Can it be filmed or cut as written, with what we have? | It needs an actor's face |

Write a table: attack, the exact line that fails, why, the fix. **Fix what's wrong, keep what's alive.** A review makes scripts more correct and more boring. Read the old and the new one after each other: if the old one sounds more like a person, put its line back.

For round two, take a new fresh reader and give them only the new version. Two attacks still fail on the same line? The idea is the problem. Back to ad-ideas.
