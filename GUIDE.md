# Video ads with real people in them: the whole guide

For Claude Code, Codex or any other AI that can look at pictures and run programs, and for the human beside it. This one file is enough to work with. The kit around it adds the tools and the same nine chapters as skills.

**The order matters more than anything else in here:** look at ads, find the idea, find or write the words, attack the words, film what's missing, sort, cut, check, test. One of our own ads took 21 cuts. Most of those weren't bad editing, they happened because something came too late: the words after the pictures, the look at other ads after two finished cuts.

## How the AI works

- **Look before you talk.** Never judge an ad you only have a link or a description of. Run the tool, open every picture it makes, read the words.
- **Say how you know.** Three kinds: *seen* (in a picture, with its time), *measured* (by a tool; words written down by a machine count here and can be wrong), *my guess*. Never mix them.
- **You can't hear by yourself.** Never write "sounds great" or "the delivery is warm" unless `tools/listen.py` or a person has listened. Write "nobody has listened to this yet".
- **You can't see results from outside.** An ad that has run for a year has run for a year. It isn't proven good.
- **Describe what a person does, not who they are.** "Looks past the lens, leans in at 4 seconds." Never guess a name, age, origin, health or money from a face.
- **Never make up** a number, a customer, a result, a quote or a review. Missing? Leave a gap and ask.
- **One recommendation, then the reason.** Not ten options with no opinion.
- **Taste** (a look, an opening, a color)? Show three real versions next to each other. Don't argue about it in words.
- **Plain words.** Write like you'd talk to a friend.
- **Never change an original file.** New number for every version.
- You publish nothing and spend nothing. The human does.

**The human decides five things:** which idea, every word, which take, if the rough cut works, and if it goes live. Stop at each of these and ask. Everything else you do and show.

## What's inside

1. [Watch an ad, picture by picture](#1-watch-an-ad-picture-by-picture)  (skill: study-ad)
2. [Find an idea nobody else has](#2-find-an-idea-nobody-else-has)  (skill: ad-ideas)
3. [Write it, or find it in what they already said](#3-write-it-or-find-it-in-what-they-already-said)  (skill: ad-script)
4. [Film it so it can be cut](#4-film-it-so-it-can-be-cut)  (skill: film-ad)
5. [Turn hours of film into a list you can search](#5-turn-hours-of-film-into-a-list-you-can-search)  (skill: sort-footage)
6. [Cut talking and action into one ad](#6-cut-talking-and-action-into-one-ad)  (skill: cut-ad)
7. [Titles, captions and motion with HyperFrames or Remotion](#7-titles-captions-and-motion-with-hyperframes-or-remotion)  (skill: ad-graphics)
8. [Check it before it goes live](#8-check-it-before-it-goes-live)  (skill: check-ad)
9. [Run it and learn from it](#9-run-it-and-learn-from-it)  (skill: test-ads)

## 1. Watch an ad, picture by picture

### How an AI watches a video

You can't open a video. You get pictures, words and numbers, and you're only as good as the pictures you ask for. So work in three passes, from far away to very close:

1. **The whole thing.** Two pictures a second on one sheet, with the time over every picture. This shows the order, the places, how often it cuts, what comes back.
2. **The seconds that count.** Ten pictures a second for the first three seconds, and for every cut the last picture before it and the first one after it. This shows how a cut is made: on which word, in the middle of which movement.
3. **Every picture.** Thirty a second for half a second, only where something is odd or has to be exact: a flash, a jump, the frame where the ball leaves the ground.

Why not everything at thirty a second? A 40 second ad has 1,200 pictures. You'd pay for all of them and see less, because one changed picture drowns in hundreds that are the same. Far first, then close, is how an editor looks too.

**What the pictures can't tell you:** how it sounds, how a voice feels, what happens between two pictures you didn't ask for. Say so instead of guessing. `tools/listen.py` can hand the sound to a model that hears.

**Details worth knowing** (Claude, read in December 2026, [vision docs](https://platform.claude.com/docs/en/build-with-claude/vision)): a picture may be 8,000 pixels wide, but everything over 2,576 pixels on the long side is made smaller first (1,568 on older models). It costs one token for each square of 28 by 28 pixels. With more than 20 pictures in one go, each may have at most 3,000 pixels a side. So: small text in a corner of a big sheet gets lost. Cut that part out, make it bigger, look again.

    python tools/watch_ad.py study/01.mp4                    report, sheets, first frame, first three seconds, every cut
    ffmpeg -ss 7.2 -t 0.6 -i study/01.mp4 -vf "scale=360:-2,tile=6x3" -frames:v 1 close.jpg     18 pictures in a row from second 7.2

### Get the ads

The human opens Meta's Ad Library (facebook.com/ads/library), searches a word a customer would type, and records the screen while the ad plays, with sound. TikTok shows top ads in its Creative Center.

**No ads to study yet?** Start with your own: your last ads, or the best clips you ever posted. Then do this part when the human has an hour.

Pick 8 to 12 ads: different companies, half of them old, half new, all with a person talking. For each one the human writes down who runs it, since when, how many versions, and the text around it. Put them into `study/`. When the cards are done, delete the recordings and the folders the tool made. Your cards stay. Never reuse a clip, a sentence or a picture.

### Look at one ad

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

### Look at all of them together

Put the cards into one table: length, words, type of first line, second the topic is clear, the person's role, when the face first leaves, share of action, kind of proof, the ask. Then write `patterns.md` with five short parts:

1. **What nearly all do.** Viewers have seen this a hundred times. Sometimes it's needed (a clear ask), often it's wallpaper.
2. **What only one or two do.** Describe it, don't praise it.
3. **What nobody does or says.** Go back to answers 3, 4 and 7 in the brief. What is true, and missing from all twelve ads?
4. **Three shapes we could use,** each with what it takes to film.
5. **How sure we are.** Strong hint: several companies do the same thing, or one company keeps making new versions of it. Weak hint: it has run for long. No hint: we like it.

An open space isn't proof either. It's a thing to test.

## 2. Find an idea nobody else has

### The brief: ask these, all in one message

1. Who is on camera, and what do they do for people?
2. Who should stop scrolling? One real person, not a target group.
3. What does that person say right before they buy or join? Their words, if you have them.
4. What did they try before, and why didn't it work?
5. What should somebody do after the ad? One thing.
6. What can you prove, and with what? (screenshots, numbers, real customers or members)
7. What do you believe about your field that others in it wouldn't say out loud?
8. What do you already have on film, and what can you film this month? People, places, events, hands at work.
9. Three ads you like, three you hate.
10. Anything you can't say or show?

Write the answers into `brief.md`, word for word where the words are good. Good sentences from customers and members are worth more than anything you'll write.

### Step 1: collect up to twenty true things

Don't start with "write me ten ad ideas". Everybody gets the same ten.

From the brief, calls, comments, reviews, emails, and **from `work/talk/lines.md` if there's footage** (see sort-footage). Not opinions, things: a sentence somebody really said, the embarrassing part, the thing they do at 11 at night, the object on the desk, the mistake everybody makes, the moment it finally worked, what this group does differently from others.

### Step 2: write down the obvious ad, then ban it

The one you'd have made without thinking. For a restaurant that's food in slow motion and "made with love". For a gym it's sweat, loud music and "no excuses". Also ban everything from "what nearly all do".

### Step 3: turn each true thing

Take the best eight and push each through two or three of these:

- Show it, don't say it. What would the picture be with no words at all?
- Start in the middle. What's the most interesting second? Begin there.
- Do it wrong on purpose, then right.
- Give the viewer a test they can do right now, on their couch.
- Say the thing others in your field leave out.
- Say who should not buy this, or not join.
- Let somebody else ask the question.
- Shrink it: one person, one evening, one minute.
- Change the place. The same words in the car, in the garage, in the kitchen, outside the office.
- **Loud and quiet:** the loudest picture you own under the quietest sentence you have.
- **The hour before, the hour after:** the car ride there, the breakfast on day two. Everybody films the event, nobody films that.

### Step 4: give it a shape

| Shape | What it takes | Watch out |
|---|---|---|
| One take, one point, 20 seconds | A person who really means it | No cuts means no hiding. The first line has to carry it |
| One quote, one clip | One strong sentence, one strong action clip | The clip has to answer the sentence, not decorate it |
| Two people, same question | The same question asked to two or three members | Real answers. Leave the disagreement in |
| Answer a real question | A real comment or message, name covered | The answer has to be better than the question |
| Hands or action first, then the face | Something to do or show | The doing has to be the proof |
| Somebody behind the camera asks | A second person | Questions the person didn't prepare |
| Walk into the place where it happens | A place that says something | The walk needs a reason |
| One day in 30 seconds | Clips from one real day, in order, with the clock | One thread, not everything that happened |
| Face below, proof above | Screenshots or clips for every sentence | The proof has to be readable on a phone |
| A customer or member tells it | A real person, real words | Let them say it their way |
| "This isn't for you if..." | An honest limit | It must really cost you some buyers |
| A letter to one person | One true story | Write to one person, not to a crowd |

### Step 5: kill

Write at least fifteen ideas, one line each. Then every idea has to pass four questions:

1. **Swap:** could a competitor say these words and show these pictures? Then it's dead.
2. **Picture:** describe the first frame in one sentence. Would you look up from your phone?
3. **True:** can the person say it to a skeptical friend without adding "well, kind of"?
4. **Have it:** is it on film already, or can it be filmed with what's in answer 8?

**One ad, one thought.** If an idea needs the word "and", it's two ads. That's good news: you have two.

Keep the three that are most **different from each other**: another first picture, another reason to care, another shape. Three versions of one idea teach you nothing. Write down why the others died, some come back later.

**Show the human three cards and one pick:**

```
Name:
The true thing behind it:
First frame:
First line:
Shape and length:
What proves it:
What we have, what's missing on film:
Why it could fail:
```

*An example, made up. Marta teaches piano to adults over video calls. The obvious ad: "It's never too late to learn piano!" Banned. True thing: her students can still play the first eight bars of one song from when they were kids, then their hands stop. Idea: her hands play those eight bars and stop. Silence. "That's where everybody stops. The next bar is four notes. Watch." The first frame is hands on keys, the proof happens in the ad, and no other teacher has that sentence.*

*Another one, made up. A sailing club for people over 50. The obvious ad: sunset, white sails, "live your dream". Banned. True thing, from an interview: "I hadn't been the worst at something in thirty years." Idea: he says it, calm, on the dock. Cut: he's soaked, the boom swings over him, three people laugh, he laughs. "You should try it." Fourteen words, and it says more about the club than any sunset.*

## 3. Write it, or find it in what they already said

### How many words fit

| The ad | Words | What fits in |
|---|---|---|
| 15 seconds | 35 to 45 | One point and the ask |
| 30 seconds | 80 to 95 | One point, proof, one doubt, the ask |
| 40 seconds | 105 to 125 | The same with a small story. Longer needs a reason |

Most people talk at 160 to 190 words a minute on camera. Time the real person once, then use that number. If something gets shown or done in silence, take those seconds off first.

### Way one: the paper edit (you have interviews or an event film)

Real sentences beat written ones. People at an event say things nobody could write.

1. Run `python tools/talk.py talk`, then read **all** of `work/talk/lines.md` before you pick anything.
2. Mark every sentence that is concrete, surprising, funny or honest. Skip the praise: "it was amazing" is worth nothing, "I laughed so hard I had to pull over" is an ad.
3. Take **one** thought. Lay the sentences in this order: the strongest one first, then the one that explains it, then proof, then the ask. The order they were said in doesn't matter. **What they meant does:** never cut a sentence so that it says something else, and don't put an answer behind a question it didn't answer.
4. Copy the sentences word for word, with file and time. Read them after each other out loud. Where it bumps, look for another sentence before you write a new one.
5. Something is missing, mostly the first line or the ask? Then that one line gets filmed, by the same person, in a similar place. One line, not a whole new shoot.
6. Beside every sentence goes the clip that proves it or shows it. No clip for a sentence? Then it's the face, or the sentence goes.

Write the paper edit as a table: `nr | who | file, time | exact words | seconds | face or which clip | why it's here`. The human reads this table before anything gets cut. It takes one minute and saves a day.

### Way two: write it new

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

### Attack it before you film or cut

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

## 4. Film it so it can be cut

Give the person one page they can read on their phone. Not the script with notes, not this chapter.

### Somebody talks

- **Phone upright, lens at eye height, wiped clean.** Window in front of them, not behind. Back camera if they can. Filming for a long landscape film too? Then leave enough room that an upright cut fits: person in the middle third.
- **Leave air:** space above the head, and nothing important in the bottom third. Buttons and captions go there.
- **Watch the light on the face.** If forehead and nose look white on the phone, hold your finger on the face until the light locks, then pull it down a little. HDR on an iPhone can stay on, the kit turns it into normal color without burning the skin.
- **Sound beats picture.** A small clip-on microphone, on the chest, not under a jacket. Engine, fan and TV off. Record ten seconds of the quiet place.
- **Already moving when you press record.** Start with the hands or the thing, not with "okay, so".
- **Points, not lines.** Read a sentence, look up, say it to one person you know. Reading eyes show.
- **Three takes of everything, five of the first line.** After a good one say "that's the one" out loud, so the AI finds it in the words later.
- **Two distances:** one wide, one close. That gives real cuts later.
- **Three different openings.** It's the cheapest test you'll ever get.
- **Hold two seconds** at the start and the end of every take. No talking, no reaching for the phone.

### Ask people at an event

You get ads out of answers, and answers out of questions. "How was it?" gets you "amazing". Ask for one moment instead.

1. What did you tell your wife, or your partner, about where you're going this weekend?
2. What almost kept you from coming?
3. What was the first hour like? Who did you talk to?
4. When were you scared today? What did you do then?
5. What did somebody here say to you that you're still thinking about?
6. What's different from other events you've been to?
7. Who should not come here?
8. What happens on Monday because of this weekend?
9. Finish this sentence: "I thought it would be..., but..."

Rules for whoever asks:
- Ask them to **repeat the question in the answer** ("What almost kept me from coming was..."). The question gets cut out later.
- After the answer wait three seconds and say nothing. The best sentence often comes then.
- One question at a time. No yes or no questions. Never tell them what to say.
- Film them right after something happened, still out of breath, not an hour later in a chair.

### Action clips

A clip is worth something when it has one clear action, a beginning and an end.

- **Press record before it happens and hold until it's over.** Three seconds before, three seconds after. The best second is mostly the one before people stop.
- **Ten seconds of one thing** beat a minute of walking around with the phone.
- **Get each action three ways:** wide (where are we), middle (who does it), close (hands, wheel, face, sand).
- **Film the reaction too.** The person who watches, laughs, shakes their head. That's what people remember.
- **Leave the original sound on.** Engine, splash, laughter, a radio call. A second of real sound under a cut does more than music.
- **Fast things at 60 pictures a second,** or 120 for slow motion. Everything else at 30.
- **Upright** if it's for ads only. If it's landscape, keep the action in the middle.
- **Lock focus and light** by holding the finger on the screen, else the sky makes the picture pump.
- Put the phone on something. If you walk, walk slowly with bent knees.

**What's nearly always missing, so get it on purpose:** arriving, the handshake, hands putting on gloves, the quiet moment before, somebody who fails and laughs, the table at dinner, the drive home. Loud clips you'll have enough of.

### The page for the phone

```
WHERE / LIGHT / MICROPHONE:
SAY (points, not lines):
  1. First line, five times. Three different ones.
  2.
ASK (who, which question):
CLIPS (what, how close, how long):
DON'T FORGET: ten seconds of quiet, a wide shot of the place
```

## 5. Turn hours of film into a list you can search

Two folders, two tools. Never change, move or rename the original files.

    talk/      films and clips in which somebody talks
    action/    clips in which something happens

### Films with talking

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

### Clips with action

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

### What you hand over

Tell the human in five lines: how many minutes of talking and how many clips, the three strongest sentences with their times, the strongest clips, up to five, with their pictures, **what's missing** (no quiet clip, nobody says what it costs, no upright clip).

## 6. Cut talking and action into one ad

### How it works

The voice is the spine. It never stops and never jumps. Action clips lie on top of it, exactly on the words they belong to, and then the face comes back. All of it stands in one plan, `ads/<name>/ad.json`. You write the plan, the tool builds the ad. [docs/plan.md](docs/plan.md) explains every word you can use in it.

    python tools/build_ad.py ads/dock/ad.json --plan       checks the plan and prints the shot list. Seconds
    python tools/build_ad.py ads/dock/ad.json --quick      small version, to feel the rhythm
    python tools/build_ad.py ads/dock/ad.json              the finished ad

Work in that order. Change the plan, not the video. **Each version is a new folder** (`ads/dock-v2`), never write over an ad somebody has seen.

### Step 1: the voice

Put the sentences of the paper edit into `say`. The words in the plan have to be exactly the ones in lines.md, the tool finds them and cuts there:

- It cuts by the sound, not by the times of the words. Those stretch the ends. It starts about two pictures before the first sound and stops right after the last one.
- In a quiet recording it takes out breaths and clicks and shortens every pause to 0.2 seconds. When the place is loud it can't hear where a pause starts, so it follows the times of the words, and says so. It leaves a little air at the end of a sentence. Two sentences without air melt into one.
- **It can't know which pause is good.** The half second before somebody admits something is the best part of the ad. Give that line `"pause": 0.8` and pauses up to that length stay.
- Normal speed. If it feels slow, cut words, don't speed up a person.
- A line from an echoing hall or with a fan in it gets `"clean": true`. That takes the room and the noise out. It can't save a voice under an engine. Try it alone first: `python tools/voice.py talk/clip.mov`.
- **Two recordings from different places in one ad sound glued together.** Take the lines of one ad from one place, or put a clip with its own sound over the change.

Build it with `--quick` and only the voice. Does it make sense with your eyes closed? Then go on. If not, no clip will save it.

### Step 2: the action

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

### Step 3: jumps

Same person, a piece taken out in the middle: the head jumps. Put a clip over it. If there's none, the tool moves in a bit closer after the cut, so it looks like a second camera. No soft fades between two shots of a face.

### Step 4: landscape film into an upright ad

- The tool looks for the face in every single shot and crops around it, so one long film with two people or two places is fine. When it finds none, it says at which second. Look at every talking shot anyway: two people in a picture, somebody who walks, a hand that gets cut off. `x` moves the crop, `[0.3, 0.6]` moves it during the shot.
- An action clip in which everything is important, wide: `"fit": "band"`. It stays whole, over a dark blurred copy of itself. Not more than two of those in an ad.
- A picture blown up more than about 1.9 times gets soft. The tool tells you.

### Step 5: words on the screen

- **The first line** (`hook`): the first spoken words, three to six of them, big, one word in color.
- **Captions** are exactly what's said, two or three words at a time, sometimes four when the last word would stand alone. The tool makes them. Words the machine writes wrong go into `spell`.
- **A name tag** (`tags`) when somebody new talks: first name and one fact. It waits for the first line and leaves with the person.
- One text at a time.
- For Instagram and Facebook keep every letter out of the top 14 percent, the bottom 35 percent and 6 percent on each side. The tool keeps to that.
- **The end** (`end`): what to do, in four words, and one line below it. Two and a half seconds of their own, over a clip, after the last word (`hold`).

### Step 6: sound

- Voice clear, everything else far below it. Music 18 to 21 dB under the voice, a little louder where nobody talks. If anybody mentions the music, it's too loud.
- Cutting a fast part to music? `python tools/beats.py music/track.mp3` lists the beats and the big hits. Put a clip change on a beat, and the best moment on a hit. The voice doesn't follow the beat.
- Few effects, quiet and soft. No beeps, no whoosh on every cut. When in doubt, none: the real sound of the clip is better.
- Finished at -14 LUFS, highest peak under -1. The tool does that.
- **Where to get music:** Meta's own [Sound Collection](https://www.facebook.com/sound/collection/) is free for ads on Facebook and Instagram.

### Step 7: color

Phones, drones and action cameras don't match. Per line or clip: `light`, `contrast`, `color`, `warm`. Small steps: 1.05, not 1.5. First make the faces alike, then the skies. Work on the whole picture, so people keep looking like themselves.

**Look at the face at full size before anything else.** The most common fault with phone films: forehead, nose and hands burnt out to white. iPhones film in HDR, that holds far more light than a normal video, and most programs squeeze it down badly. The tool does it for you: it finds the face, sets the light so the skin sits in the middle, and lets the bright spots run out softly. `talk.py` writes the result into lines.md ("Face brightness 57 of 100, good"). Between 45 and 75 is fine. Still too bright or too dark in the picture: `light` 0.9 or 1.1 on that line. What was already white in a normal, non-HDR film can't be brought back by anybody: film it again or use another line.

### Step 8: more than one

- **Three openings of the same ad:** put them under `openings` in the same plan and build each with `--opening b`. It lands in `out-b/`. Same rest, so the numbers tell you something.
- **A preview picture for each:** `python tools/cover.py ads/dock/out/base.mp4` shows 18 sharp ones with their time, `--at 7.40` saves one in full size. For opening b take `out-b/base.mp4`. Open eyes, or the action at its peak. Many people see this picture first.
- **Other sizes:** `"size": "1080x1350"` for the feed, `"1920x1080"` for YouTube. Look at every crop again.
- **A shorter one:** take out whole sentences. Never speed it up.

### Step 9: show it early

Rough, within the hour, on a phone, sound on. Say three things: what's new, what nobody has heard or watched yet, and one question. Collect all points of a round, then make one new version. After two rounds the fault isn't in the edit: go back to the words.

### A feeling for speed

We measured 23 short talking videos of two creators whose editing we like. In 18 of them by the first: a new picture every 1.5 seconds, the face cut every 1.7 seconds, 36 seconds long. In five by the second: about 40 percent split screen, 45 percent full-screen pictures, 15 percent only the face. Those were normal posts, not ads. Use it as a feeling, not as a rule. A quiet one-take ad breaks all of it on purpose.

## 7. Titles, captions and motion with HyperFrames or Remotion

`tools/build_ad.py` already writes a finished ad with captions, first line, name tag and end. **Take this chapter only when you want a look of your own.** Good graphics don't save a weak first line.

### How it fits together

The ad builder writes two files into `ads/<name>/out/`:

- `base.mp4`: the finished cut with sound, without any graphics
- `timeline.json`: every word, clip and text with its time

Both templates read those two files and draw on top. So cut first, graphics last. When the cut changes, you run the template again and everything lands on the new times. **Never type a time into a graphic by hand.**

### Which one?

| | HyperFrames | Remotion |
|---|---|---|
| What you write | A web page: HTML, CSS and a GSAP timeline | React components |
| Take it when | You or the AI want to see and change it quickly, a page is enough | You know React, or you want the same film with a hundred different names in it |
| Price | Free, open source (Apache 2.0) | Free for one person and companies of up to three, business included. Bigger companies need a [license](https://www.remotion.dev/docs/license/pricing.md) |
| Folder here | `templates/hyperframes` | `templates/remotion` |

Don't know? HyperFrames.

### HyperFrames, step by step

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

### Remotion, step by step

    cd templates/remotion
    npm install                               once
    node copy.mjs ../../ads/dock/out
    npm start                                 opens the studio in the browser
    npm run render                            writes out.mp4

- Everything is counted in frames: `useCurrentFrame()`. Never use CSS animations or timers, they don't exist in the finished film.
- `<Sequence from={...} durationInFrames={...}>` is one element with its time, `interpolate()` and `spring()` are the movement.
- Files lie in `public/`, `staticFile('name')` finds them. The film runs through `<OffthreadVideo>`.
- One component for each thing: Hook, Captions, Tag, EndBlock. Change one without touching the others.

### Teach the AI the tool

Both makers publish instructions for AI tools, for Claude Code and for Codex. Install them inside the template folder and your graphics get much better:

    npx skills add heygen-com/hyperframes      choose "Core Skills"
    npx remotion skills add                    inside templates/remotion, after npm install

### What it should look like

- **Two fonts at most, one color that pops,** the rest white and near black.
- White, heavy letters on a dark edge or box. On a 1080 wide video 60 to 90 pixels for captions, up to 100 for the first line.
- Movement in 6 to 10 frames, then stand still. Text that keeps moving can't be read.
- One thing moves at a time. No bouncing on every word.
- A number that gets counted up needs to be true, and to stand still for a second at the end.
- A map, a clock, a tally: good when the ad talks about a place, a time, an amount. Otherwise it's decoration.
- Everything inside the free area: 14 percent from the top, 35 from the bottom, 6 on each side.

Then `python tools/check.py ads/dock/ad.json --video ads/dock/out/ad-graphics.mp4`.

## 8. Check it before it goes live

### Look, measure, listen

    python tools/check.py ads/dock/ad.json           measures, and writes out/cuts.jpg, out/check-1.jpg, check-2.jpg and so on
    python tools/check.py ads/dock/ad.json --opening b                    the same for another opening, in out-b/
    python tools/watch_ad.py ads/dock/out/ad.mp4 --zone --script scripts/1.txt      compares it with the script, word by word
    python tools/listen.py ads/dock/out/ad.mp4       if you have Codex: a model that can hear plays it

PASS means measured and fine. LOOK means: open the picture or play that second, then decide. Then, with your own eyes:

- [ ] **Every picture on every sheet looked at.** All letters inside the free area
- [ ] **cuts.jpg:** no head that jumps, no flash, no half face, no clip that starts black
- [ ] Every word of the plan is there, nothing twice
- [ ] Every caption matches what is said, names and numbers too
- [ ] Sound off: still clear what it's about
- [ ] First frame: somebody or something is there, eyes open, nothing is black
- [ ] Every action clip fits the sentence it lies on
- [ ] The last picture stays long enough to read the ask twice
- [ ] **A human watched it from start to end, on a phone, with sound.** You can't tick this one

Faults like to sit between the pictures you look at. If something looks odd in one, pull every frame around it.

**Report like this:** what's wrong, with its second, the most important first. What you saw, what you measured, what you guess. What nobody has checked yet. Don't fix anything before the human has read it.

## 9. Run it and learn from it

You publish nothing and spend nothing. The human does.

- **Test big things first:** three different ideas. Then, with the best one, three openings. Small things (a color, a word) come last or never.
- **One change for each version,** or you'll never know what did it.
- **Every version gets its own preview picture** (`tools/cover.py`, see cut-ad). The human writes the headline above it, or picks one of three you wrote: under six words, the same promise as the first line.
- **Before you start, write down** what will be spent on each version and what number decides. Then leave it alone until it's spent.
- **Compare your ads with each other,** not with numbers from the internet.
- **Look past the cheap click.** The number that counts is the last one you can still measure: a call booked, somebody who joined, somebody who stayed.

| What you see | Look at | Try |
|---|---|---|
| Few watch past 3 seconds (3-second plays divided by impressions) | First frame, first line | Another opening, same rest |
| They start, then leave (compare the watch-time curve with the shot list) | The sentence and the clip where it drops | Cut it, or put the proof there |
| They watch and don't click | The ask, the doubt, the reason why now | A clearer ask, answer another doubt |
| They click and don't sign up | The page: does it start where the ad ended? | Fix the page before the ad |
| They sign up and never answer, or aren't a fit | The promise | Say who it isn't for |
| It worked and fades | Same people saw it too often | Same idea, new first frame |

**Few numbers lie.** With ten sign-ups in all, the difference between two ads is mostly luck. Say so, and let it run on, or test something with a bigger difference.

After every round write five lines into `log.md`: what ran, what changed, the numbers, what we think, what's next. The next idea starts there. After a month your own log is worth more than this whole guide.

---

Every word you can use in an ad's plan: [docs/plan.md](docs/plan.md). Every tool, link and license: [LINKS.md](LINKS.md).
