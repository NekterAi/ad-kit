# Start here

This folder turns Claude Code or Codex into an editor and a creative partner for video ads with real people in them: somebody talks, action clips prove it, the ad comes back to the face. It holds the whole way we make ads, the tools, and the skills that teach your AI both.

You need no editing program. You put your films in, talk to the AI, and it cuts the ad.

## Set it up once (about 20 minutes, mostly waiting)

1. **Put this folder** somewhere you'll find it, for example into Documents. Not into a folder that syncs to a cloud, films are big. If you're reading this inside Claude Code or Codex, that's already done.
2. **Install Claude Code or Codex**, whichever you pay for already. [Claude Code](https://code.claude.com/docs/en/overview), [Codex](https://github.com/openai/codex).
3. **Open it in this folder** and paste this:

> Read START-HERE.md and set this kit up on my computer. Check what's already there, tell me what you want to install and why, wait for my yes, then install it. Then run the example to see if everything works.

The example by hand, if you want to see it yourself: `python tools/build_ad.py example/ad.json`, then open `example/out/ad.mp4`. [example/shots.md](example/shots.md) says why it's cut like that.

It needs three things: **Python** (python.org), **ffmpeg** (Windows: `winget install Gyan.FFmpeg`, Mac: `brew install ffmpeg`) and the five Python packages in requirements.txt (`pip install -r requirements.txt`). On a Mac the commands are often called `python3` and `pip3`. Only for your own designed graphics it also needs **Node.js** (nodejs.org).

## Your first ad

1. Put films in which somebody talks into `talk/`. Interviews, a founder in the car, answers at an event. Long is fine.
2. Put action clips into `action/`. One clip for each thing that happens, raw, with their original sound.
3. Paste this:

> Go through everything in talk and action with the sort-footage skill. Then tell me what we have, the best sentences and the best clips, and what's missing.

4. Then:

> Now ad-ideas. Ask me the questions first.

It asks for ads of others to study. If you have none yet, say so: it can start with your own footage and your own older ads, and look at others later.

5. Pick one of the three ideas. The AI makes a table with every sentence and every clip. **Read it before it cuts.** Then: "Cut it."

After each cut the finished ad lies in `ads/<name>/out/ad.mp4`. After that you talk like with any editor: "the splash has to come earlier", "start with the other sentence", "too fast at the end", "make me three different openings".

## What you decide

Five things stay yours: which idea, every word, which take, if the rough cut works, and if it goes live. The AI never publishes and never spends anything.

## What's in here

| | |
|---|---|
| `GUIDE.md` | The whole guide in one piece, for reading, or to drop into any other AI |
| `CLAUDE.md`, `AGENTS.md` | What the AI reads by itself when it opens this folder |
| `.claude/skills`, `.agents/skills` | Nine skills, one for each step. The same ones, once for Claude Code and once for Codex |
| `tools/` | Ten small programs: watch an ad, find sentences, find moments, clean a voice, add a microphone, find the beat, build the ad, check it, listen to it, pick a cover |
| `docs/plan.md` | Every word you can use in the plan of an ad |
| `templates/` | Your own graphics, with HyperFrames or with Remotion |
| `example/` | A finished ad (`ad.mp4`), its plan (`ad.json`), its clips and notes on why it's cut like that (`shots.md`) |
| `LINKS.md` | Every tool and every GitHub page, what it costs, who made it |

The nine skills: **study-ad**, **ad-ideas**, **ad-script**, **film-ad**, **sort-footage**, **cut-ad**, **ad-graphics**, **check-ad**, **test-ads**. You don't have to name them. If the AI forgets one, say "use the cut-ad skill".

## Good to know

- **Everything runs on your computer.** Your films are not uploaded by these tools. The AI looks at pictures it takes out of them, those go to Claude or OpenAI like everything you show them. `tools/listen.py` sends the sound of an ad to OpenAI. The first run downloads a speech model once.
- **Hidden folders:** names that start with a dot (`.claude`, `.agents`) can be invisible on a Mac. Cmd + Shift + dot shows them. If you copy the kit, copy them too.
- **On a Mac:** the kit was built on Windows. If something stops on a Mac, show the message to the AI and let it fix it.
- **What you get out of it:** from an idea to an ad you can test in a day, and you learn something from each one.
