---
name: check-ad
description: Check a finished ad - every cut, every caption, sound, safe areas - and say honestly what was seen, measured and not checked. Use it before an ad is shown to anybody or uploaded, whenever somebody says "is it ready", "check this ad", "what's wrong with it", "can we post it".
---

# Check it before it goes live

> Run every command from the main folder of the kit (the one with GUIDE.md in it). On a Mac it may be `python3`.

## Look, measure, listen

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
