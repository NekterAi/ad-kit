"""check.py: looks a finished ad over before a person does.

    python tools/check.py ads/two-days/ad.json              after build_ad.py
    python tools/check.py ads/two-days/ad.json --opening b
    python tools/check.py ads/two-days/ad.json --video ads/two-days/out/ad-remotion.mp4    a version made with a template

PASS = measured and fine. LOOK = open the picture or play the second before you go on. It also writes, beside the ad:
  cuts.jpg     (only if there is a cut) the last picture before and the first picture after every cut. Same person jumping, a flash, a bad crop: you see it here
  check-N.jpg  two pictures a second with the area drawn in that Instagram and Facebook cover with buttons
Nothing here has listened to the ad. A person has to, or tools/listen.py.
"""
import argparse, difflib, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image, ImageDraw
import lib as L
import watch_ad as V
from clips import strip, join


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan"); ap.add_argument("--opening"); ap.add_argument("--quick", action="store_true", help="look at the half size version"); ap.add_argument("--video"); ap.add_argument("--model", default="small.en")
    a = ap.parse_args(); a.plan = Path(a.plan) / "ad.json" if Path(a.plan).is_dir() else Path(a.plan); L.by_hand(a.plan)
    out = Path(a.plan).parent / ("out" + (f"-{a.opening}" if a.opening else "") + ("-quick" if a.quick else ""))
    video = Path(a.video) if a.video else out / "ad.mp4"
    if not video.exists() or not (out / "timeline.json").exists():
        sys.exit(f"Can't find {video} with its timeline.json. Run build_ad.py first.")
    tl = L.load(out / "timeline.json"); info = L.probe(video); bad = 0

    def say(ok, text):
        nonlocal bad
        bad += not ok
        print(("PASS  " if ok else "LOOK  ") + text)

    if a.plan.stat().st_mtime > video.stat().st_mtime + 2:
        say(False, "the plan was changed after this video was made. Build it again, or you check an old version")
    say(abs(info["seconds"] - tl["seconds"]) < .12, f"length {info['seconds']:.1f} s, planned {tl['seconds']:.1f} s")
    say(info["w"] == tl["size"][0] and info["h"] == tl["size"][1], f"size {info['w']}x{info['h']}")
    lufs, peak = V.loudness(video)
    say(lufs not in ("?", "-inf") and abs(float(lufs) + 14) <= 1, f"loudness {lufs} LUFS (wanted: about -14)")
    say(peak not in ("?", "-inf") and float(peak) <= -1, f"highest peak {peak} dB (wanted: -1 or lower)")
    black, still = V.faults(video)
    say(not black, "no black pictures" if not black else "black at " + ", ".join(f"{p} to {q} s" for p, q in black))
    say(not still, "nothing frozen" if not still else "the picture stands still at " + ", ".join(f"{p} to {q} s" for p, q in still))

    want = [w["w"] for w in tl["words"]]; heard = L.transcribe(video, a.model)
    x, y = [L.norm(w) for w in want], [L.norm(w["w"]) for w in heard]
    diff = [(want[i:j], heard[k:l], tl["words"][min(i, len(want) - 1)]["s"]) for tag, i, j, k, l in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if tag != "equal"] if want else []
    say(not diff, f"every word is there ({len(want)} words)" if not diff else "the words sound different from the plan:")
    for i, j, t in diff:
        print(f"        at {t:.1f} s   plan: {' '.join(i) or '(nothing)'}   heard: {' '.join(w['w'] for w in j) or '(nothing)'}")
    if want:
        first = tl["words"][0]["s"]; say(first < .6, f"first word at {first:.2f} s" + ("" if first < .6 else ": people are gone by then, start with a word or with a sound that belongs to the picture"))
        speed = len(want) / max(1, tl["words"][-1]["e"] - first) * 60; say(speed < 235, f"{speed:.0f} words a minute")
    quick = [c for c in tl["captions"] if c["e"] - c["s"] < .28]
    say(not quick, "captions stay long enough to read" if not quick else "captions that flash by: " + ", ".join(f"{c['s']:.1f} s ({' '.join(w['w'] for w in c['words'])})" for c in quick[:6]))

    shots = tl["shots"]; long = max(shots, key=lambda s: s["e"] - s["s"])
    say(long["e"] - long["s"] <= 6, f"longest shot {long['e'] - long['s']:.1f} s, at {long['s']:.1f} s")
    act = [s for s in shots if s["kind"] == "action"]
    say(bool(act) and act[0]["s"] <= 4, f"first action clip at {act[0]['s']:.1f} s" if act else "there is no action clip in it")
    if L.exists("work/clips/clips.json"):
        notes = L.load("work/clips/clips.json"); missing = sorted({Path(s["clip"]).name for s in act if str(notes.get(Path(s["clip"]).as_posix(), {}).get("ok", "")).lower() != "yes"})
        say(not missing, "every action clip is marked ok" if not missing else 'no "ok": "yes" in work/clips/clips.json for: ' + ", ".join(missing))

    joins = [s["s"] for s in shots[1:]]; tiles = []
    for t in joins:
        pair = strip(video, [t - 1 / 30, t], 300, info); im = join(pair, 2); ImageDraw.Draw(im).rectangle([0, 0, im.width - 1, im.height - 1], outline=(90, 90, 90), width=3); tiles.append(im)
    if tiles:
        across = max(1, 1700 // (tiles[0].width + 14)); w, h = tiles[0].width + 14, tiles[0].height + 14
        page = Image.new("RGB", (across * w, -(-len(tiles) // across) * h), (30, 30, 30))
        for i, im in enumerate(tiles):
            page.paste(im, (i % across * w, i // across * h))
        page.save(out / "cuts.jpg", quality=86)
    for f in out.glob("check-*.jpg"):
        f.unlink()
    tall = tl["size"][1] / tl["size"][0]; times = [i / 2 + .25 for i in range(int(info["seconds"] * 2))]
    for n in range(0, len(times), 24):
        V.sheet(video, times[n:n + 24], out / f"check-{n // 24 + 1}.jpg", tl["zone"], across=8 if tall > 1.5 else 6 if tall > 1 else 4, wide=220 if tall > 1.5 else 290 if tall > 1 else 440)
    print(f"\n{'Everything measured is fine.' if not bad else f'{bad} to look at.'} Now look at {(out / 'cuts.jpg').as_posix() + ' and ' if tiles else ''}{out.as_posix()}/check-*.jpg yourself, then let a person watch it once with sound.")


if __name__ == "__main__":
    main()
