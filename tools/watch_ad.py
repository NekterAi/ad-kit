"""watch_ad.py: turns a video into things an AI can look at and read.

    python watch_ad.py ad.mp4                      study somebody's ad, or your own
    python watch_ad.py ad.mp4 --zone               the same, with Meta's no-text areas drawn on the sheets
    python watch_ad.py ad.mp4 --script script.txt  also compares the spoken words with your script

Needs: ffmpeg on the PATH, and  pip install faster-whisper pillow
Everything runs on this computer. The first run downloads the speech model once.
It writes a folder next to the video: report.md, words.json, first.jpg, opening.jpg, sheet-1.jpg, cuts-1.jpg and so on.
"""
import argparse, difflib, io, json, os, re, subprocess, sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "4")        # leaves the rest of the computer free
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")

import numpy as np
from PIL import Image, ImageDraw, ImageFont

FPS, W, H = 30, 64, 112


def run(*cmd):
    cmd = [str(c) for c in cmd]
    if cmd[0] == "ffmpeg":
        cmd[1:1] = ["-threads", "4", "-filter_threads", "4"]
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True)


def probe(video):
    r = run("ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", video)
    d = json.loads(r.stdout or b"{}")
    if not any(s["codec_type"] == "video" for s in d.get("streams", [])):
        sys.exit(f"No picture in {video}. Is the path right, and is it a video?")
    return float(d["format"]["duration"]), any(s["codec_type"] == "audio" for s in d["streams"])


def cuts(video):
    """Two kinds: 'new picture' (most of the picture changes) and 'jump' (same person, same place, a piece was taken out)."""
    r = run("ffmpeg", "-v", "error", "-i", video, "-an", "-vf", f"fps={FPS},scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-")
    a = np.frombuffer(r.stdout, np.uint8)
    a = a[:len(a) // (W * H) * (W * H)].reshape(-1, H, W).astype(np.int16)
    if len(a) < 5:
        return [], []
    diff = np.abs(np.diff(a, axis=0))
    level = diff.mean(axis=(1, 2))
    share = (diff.reshape(len(diff), 14, 8, 8, 8).mean(axis=(2, 4)) > 16).mean(axis=(1, 2))
    new, jump, last = [], [], -99
    for i in range(len(level) - 3):
        near = np.r_[level[max(0, i - 12):i], level[i + 1:i + 13]]
        calm = float(np.median(near)) if len(near) else 0.0
        if level[i] < level[max(0, i - 2):i + 3].max() or i - last < 8:
            continue
        if share[i] >= .45 and level[i] > 2.2 * calm + 3:
            new.append((i + 1) / FPS); last = i
        elif level[i] > 1.0 and level[i] > 2.6 * calm + .25:
            jump.append((i + 1) / FPS); last = i
    return new, jump


def spoken(video, out, model):
    from faster_whisper import WhisperModel
    wav = out / "sound.wav"
    run("ffmpeg", "-y", "-v", "error", "-i", video, "-vn", "-ac", 1, "-ar", 16000, wav)
    segments, _ = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4).transcribe(str(wav), word_timestamps=True)
    words = []
    for w in (w for s in segments for w in s.words):
        if words and not w.word.startswith(" ") and w.start - words[-1]["e"] < .3:
            words[-1]["w"] += w.word.strip(); words[-1]["e"] = round(w.end, 2)      # "5" and ".6" belong together
        else:
            words.append({"w": w.word.strip(), "s": round(w.start, 2), "e": round(w.end, 2)})
    wav.unlink(missing_ok=True)
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False), encoding="utf-8")
    return words


def sentences(words):
    now, rows = [], []
    for i, w in enumerate(words):
        now.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if w["w"][-1:] in ".?!" or gap > .7:
            rows.append((now[0]["s"], now[-1]["e"], " ".join(x["w"] for x in now))); now = []
    return rows


def loudness(video):
    t = run("ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode("utf-8", "replace")
    t = t[t.rfind("Summary:"):]
    pick = lambda name: (re.search(name + r":\s+(-?[\d.]+|-inf)", t) or [0, "?"])[1]
    return pick("I"), pick("Peak")


def faults(video):
    t = run("ffmpeg", "-hide_banner", "-nostats", "-i", video, "-an", "-vf", "blackdetect=d=0.03:pix_th=0.06,freezedetect=n=0.0005:d=1", "-f", "null", "-").stderr.decode("utf-8", "replace")
    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", t)
    still = list(zip(re.findall(r"freeze_start: ([\d.]+)", t), re.findall(r"freeze_end: ([\d.]+)", t) + ["the end"]))
    return black, still


def sheet(video, times, target, zone, across=6, wide=300):
    font, tiles = ImageFont.load_default(size=26), []
    for t in times:
        r = run("ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", 1, "-vf", f"scale='if(gt(iw,ih),{2500 // across},{wide})':-2", "-f", "image2pipe", "-c:v", "ppm", "-")
        if not r.stdout:
            continue
        im = Image.open(io.BytesIO(r.stdout)).convert("RGB")
        if zone:
            d = ImageDraw.Draw(im)
            w, h = im.size
            z = zone if isinstance(zone, dict) else {"top": .14, "bottom": .35, "side": .06}
            d.rectangle([w * z["side"], h * z["top"], w * (1 - z["side"]), h * (1 - z["bottom"])], outline=(255, 60, 60), width=3)
        tile = Image.new("RGB", (im.width, im.height + 30), (0, 0, 0)); tile.paste(im, (0, 30))      # the time stands above the picture, so it hides nothing
        ImageDraw.Draw(tile).text((6, 0), f"{t:.2f}s", fill=(255, 255, 255), font=font); tiles.append(tile)
    if not tiles:
        return
    w, h = tiles[0].size
    page = Image.new("RGB", (across * (w + 6), -(-len(tiles) // across) * (h + 6)), (30, 30, 30))
    for i, im in enumerate(tiles):
        page.paste(im, (i % across * (w + 6), i // across * (h + 6)))
    page.save(target, quality=88)


def against(script, words):
    clean = lambda t: re.findall(r"[a-z0-9']+", t.lower().replace("\u2019", "'"))
    a, b = clean(Path(script).read_text(encoding="utf-8")), clean(" ".join(w["w"] for w in words))
    rows = [f"- script: \"{' '.join(a[i:j]) or '(nothing)'}\"  heard: \"{' '.join(b[k:l]) or '(nothing)'}\""
            for tag, i, j, k, l in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes() if tag != "equal"]
    return rows or ["- no difference"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"); p.add_argument("--script"); p.add_argument("--zone", action="store_true")
    p.add_argument("--model", default="small.en", help="base.en is faster, medium.en hears better, small for other languages")
    o = p.parse_args()
    video = Path(o.video)
    if not video.is_file():
        sys.exit(f"Can't find {video}")
    out = video.with_name(video.stem + "-watched"); out.mkdir(exist_ok=True)
    for old in [*out.glob("sheet-*.jpg"), *out.glob("cuts-*.jpg")]:
        old.unlink()
    length, sound = probe(video)
    new, jump = cuts(video)
    words = spoken(video, out, o.model) if sound else []
    loud = "- Loudness: {} LUFS, highest peak {} dBFS".format(*loudness(video)) if sound else "- This file has no sound track"
    black, still = faults(video)
    sheet(video, [i / 10 for i in range(30) if i / 10 < length - .05], out / "opening.jpg", o.zone, across=10, wide=250)
    seen = sorted(new + jump)
    for n in range(0, len(seen), 15):                                    # the last picture before every cut and the first one after it
        sheet(video, [t for c in seen[n:n + 15] for t in (max(0, c - .05), min(length - .05, c + .02))], out / f"cuts-{n // 15 + 1}.jpg", False, across=10, wide=250)
    run("ffmpeg", "-y", "-v", "error", "-i", video, "-frames:v", 1, "-q:v", 2, out / "first.jpg")
    step = .5 if length <= 90 else 1 if length <= 240 else 2
    every = [(i + .5) * step for i in range(int(length / step)) if (i + .5) * step < length - .3] + [max(0, length - .1)]
    for n in range(0, len(every), 24):
        sheet(video, every[n:n + 24], out / f"sheet-{n // 24 + 1}.jpg", o.zone)

    talk = words[-1]["e"] - words[0]["s"] if words else 0
    ten = lambda c: len(c) / length * 10
    gaps = np.diff([0, *sorted(new + jump), length])
    rep = [f"# {video.name}", "", f"- Length: {length:.1f} seconds",
           f"- Words: about {len(words)}" + (f", {len(words) / talk * 60:.0f} a minute while talking, first word at {words[0]['s']:.1f} s, last one ends at {words[-1]['e']:.1f} s" if talk else ""),
           f"- New pictures: {len(new)} ({ten(new):.1f} in ten seconds) at {', '.join(f'{t:.1f}' for t in new) or 'none'}",
           f"- Jump cuts, same person same place: about {len(jump)} at {', '.join(f'{t:.1f}' for t in jump) or 'none'} (small ones get missed, a fast hand or a moving light can count as one: check by eye)",
           f"- Longest stretch without any cut found: {gaps.max():.1f} seconds",
           loud,
           f"- Black: {', '.join(f'{a} to {b} s' for a, b in black) or 'none'}",
           f"- Picture frozen for over a second: {', '.join(f'{a} to {b} s' for a, b in still) or 'none'}",
           "", "Fades, slow zooms and wipes are not counted. Nobody has listened to this file: loudness is a number, not an opinion.",
           "", "## What is said", ""]
    rep += [f"- {a:.1f} to {b:.1f} s ({len(t.split())} words): {t}" for a, b, t in sentences(words)] or ["- no speech found"]
    if o.script:
        rep += ["", "## Script against sound", "", *against(o.script, words), "", "Names, numbers and small words can be misheard: play the spot before you change anything."]
    rep += ["", "## Look at these pictures now", "", "- first.jpg: the very first frame", "- opening.jpg: the first three seconds, ten pictures a second",
            *[f"- {f.name}: one picture every {step:g} seconds" for f in sorted(out.glob("sheet-*.jpg"), key=lambda f: int(f.stem[6:]))], *[f"- {f.name}: the picture before and after every cut, in pairs" for f in sorted(out.glob("cuts-*.jpg"), key=lambda f: int(f.stem[5:]))], "", "The last picture is the end of the film."]
    (out / "report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    head = rep.index("## What is said")
    print("\n".join(rep[:head])); print(f"Saved in {out.as_posix()}. Look at first.jpg, opening.jpg, the sheets and the cuts, then read the words in report.md.")
    if o.script:
        i = rep.index("## Script against sound"); print("\n".join(rep[i:i + 40]))


if __name__ == "__main__":
    main()
