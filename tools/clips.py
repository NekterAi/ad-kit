"""clips.py: goes through a folder of action clips and finds the good second in each one.

    python tools/clips.py action                    everything in the folder "action"
    python tools/clips.py action --only dunes       only the clips with "dunes" in the name, again

What it does for every clip:
  - measures size, pictures a second, light, sharpness, how much moves
  - looks for the moment: a sudden sound while the picture moves (an engine kicks in, a shot, a landing, a cheer), or the strongest movement
  - makes pictures you can look at: sheet-1.jpg (pictures over the whole clip) and moments/<folder-clip>.jpg (picture by picture around each moment)

What it can't do: it doesn't know what a clip shows. Look at the pictures, then write into work/clips/clips.json for every clip
    "shows": "two buggies over the dune, sand flies, no faces"      "ok": "yes"      "moment": 4.317
    Only a part of it may be used? Add "use_from": 1.0, "use_to": 2.5. The ad builder warns when a shot goes past it.
"moment" is the exact time when it happens, read off the picture by picture sheet. The sound alone is not enough: filmed from 30 meters
away it arrives about 3 pictures late. Running the tool again keeps what you wrote.
The small numbers along the bottom of a landscape picture (.1 to .9) tell you where something is, for "x" in the plan of an ad.
"""
import argparse, json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw, ImageOps
import lib as L

VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts"}
PHOTO = {".jpg", ".jpeg", ".png", ".webp"}


def movement(path, info):
    """Mean change between pictures (60 a second at most), how sharp each one is, and the light. On small gray pictures."""
    fps = min(60.0, info["fps"])
    w = 160; h = max(2, round(info["h"] / info["w"] * w / 2) * 2)
    p = subprocess.Popen(["ffmpeg", "-hide_banner", "-v", "error", "-threads", "4", "-filter_threads", "4", "-i", str(path), "-an", "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    move, sharp, light, last = [], [], [], None
    while True:                                                  # a few seconds at a time, so an hour of film fits into the memory
        raw = p.stdout.read(w * h * 240); n = len(raw) // (w * h)
        if not n:
            break
        f = np.frombuffer(raw[:n * w * h], np.uint8).reshape(n, h, w).astype(np.float32)
        move += np.abs(np.diff(np.concatenate([f[:1] if last is None else last, f]), axis=0)).mean((1, 2)).tolist()
        sharp += sharpness(f).tolist(); light += f.mean((1, 2)).tolist(); last = f[-1:]
    p.stdout.close(); p.wait()
    return fps, np.array(move or [0.]), np.array(sharp or [0.]), float(np.mean(light or [0.]))


def sharpness(gray):
    lap = 4 * gray[:, 1:-1, 1:-1] - gray[:, :-2, 1:-1] - gray[:, 2:, 1:-1] - gray[:, 1:-1, :-2] - gray[:, 1:-1, 2:]
    return lap.var((1, 2))


def bangs(path, info):
    """Short, sudden sounds: (time, how many dB it jumps over the sound just before)."""
    if not info["audio"]:
        return []
    raw = L.ffraw(["-i", path, "-vn", "-ac", "1", "-ar", "16000", "-af", "highpass=f=700", "-f", "s16le", "-"])
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 32                                                     # 2 ms
    n = len(x) // hop
    if n < 100:
        return []
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-5)
    out = []
    for i in range(4, n - 4):
        if db[i] < db.max() - 25 or db[i] < db[max(0, i - 40):i + 60].max() - .01:
            continue
        before = np.median(db[max(0, i - 75):max(1, i - 6)])     # 150 ms before
        rise = db[i] - before
        if rise < 12:
            continue
        k = i
        while k > 0 and db[k - 1] > before + rise * .35:         # walk back to where it starts
            k -= 1
        out.append((k * hop / 16000, float(rise)))
    return out


def find_moments(path, info, fps, move):
    calm = max(.15, float(np.median(move)))
    found = []
    for t, rise in bangs(path, info):
        i = int(t * fps)
        near = float(move[max(0, i - int(.2 * fps)):i + int(.2 * fps) + 1].max()) if len(move) > 1 else 0
        found.append({"at": round(t, 3), "from": "sound", "score": round(rise + 6 * min(3, near / calm), 1)})
    found.sort(key=lambda d: -d["score"])
    keep = []
    for f in found:
        if all(abs(f["at"] - k["at"]) > .25 for k in keep):
            keep.append(f)
    if not keep and len(move) > 3:
        i = int(np.argmax(move))
        keep = [{"at": round(i / fps, 3), "from": "movement only, look closely", "score": 0}]
    return keep[:min(12, 3 + int(info["seconds"] // 30))]                # a long clip can hold more than one


def strip(path, times, height, info, digits=2, ruler=False):
    w = max(2, round(info["w"] / info["h"] * height / 2) * 2)
    cells = []
    for t in times:
        raw = L.ffraw(["-ss", f"{max(0, t - .004):.4f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{height}," + (L.sdr(info, L.ev_of(path) if info["hdr"] else None) or "null,")[:-1], "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
        im = Image.frombytes("RGB", (w, height), raw) if len(raw) == w * height * 3 else Image.new("RGB", (w, height), (60, 0, 0))
        d = ImageDraw.Draw(im); d.rectangle([0, 0, 22 + 12 * (digits + 4), 28], fill=(0, 0, 0)); d.text((5, 1), f"{t:.{digits}f}s", fill="white", font=L.font(20))
        if ruler:
            for k in range(1, 10):
                x = w * k // 10; d.line([x, height - 14, x, height], fill="white", width=1)
                if k % 2:
                    d.text((x - 8, height - 30), f".{k}", fill="white", font=L.font(13), stroke_width=2, stroke_fill="black")
        cells.append(im)
    return cells


def join(cells, cols, gap=4, back=(28, 28, 28)):
    w, h = cells[0].size; cols = min(cols, len(cells))
    rows = -(-len(cells) // cols)
    im = Image.new("RGB", (cols * (w + gap) - gap, rows * (h + gap) - gap), back)
    for i, c in enumerate(cells):
        im.paste(c, ((i % cols) * (w + gap), (i // cols) * (h + gap)))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder"); ap.add_argument("--out", default="work/clips"); ap.add_argument("--only")
    a = ap.parse_args()
    out = Path(a.out); (out / "moments").mkdir(parents=True, exist_ok=True)
    store = out / "clips.json"
    old = L.by_hand(store) if store.exists() else {}
    files = sorted(p for p in Path(a.folder).rglob("*") if p.suffix.lower() in VIDEO | PHOTO and not p.name.startswith("."))
    heic = [p.name for p in Path(a.folder).rglob("*") if p.suffix.lower() in (".heic", ".heif")]
    if heic:
        print(f"Can't open these iPhone photos, save them as JPG first: {', '.join(heic[:8])}")
    if not files:
        sys.exit(f"No clips or photos in {a.folder}.")
    new, rows = {k: v for k, v in old.items() if Path(k).exists()}, []        # notes on clips in other folders stay
    for p in files:
        key = p.as_posix(); was = old.get(key, {})
        if a.only and a.only.lower() not in p.name.lower() and was:
            new[key] = was; continue
        if p.suffix.lower() in PHOTO:
            im = ImageOps.exif_transpose(Image.open(p)).convert("RGB"); size = list(im.size); im.thumbnail((620, 320))
            new[key] = {"kind": "photo", "size": size, "shows": was.get("shows", ""), "ok": was.get("ok", "")}; rows.append((p.name, new[key], [im]))
            continue
        print("looking at", p.name, flush=True)
        info = L.probe(p)
        fps, move, sh, light = movement(p, info)
        found = find_moments(p, info, fps, move)
        entry = {"kind": "video", "seconds": round(info["seconds"], 2), "size": [info["w"], info["h"]], "fps": round(info["fps"], 2),
                 "slow_motion": f"down to {max(1, round(3000 / info['fps']))}%" if info["fps"] > 45 else "no, only 30 frames a second",
                 "light": round(light / 2.55), "sharp": round(float(np.percentile(sh, 75)) if len(sh) else 0), "movement": round(float(np.median(move)), 1),
                 "hdr": info["hdr"], "sound": info["audio"], "maybe": found,
                 "moment": was.get("moment"), **{k: was[k] for k in ("use_from", "use_to") if k in was}, "shows": was.get("shows", ""), "ok": was.get("ok", "")}
        new[key] = entry
        wide = info["w"] > info["h"]
        n = int(min(48, 8 * np.ceil((min(16, info["seconds"]) + max(0, info["seconds"] - 16) / 2) / 8)))      # one a second, later one every two
        times = [info["seconds"] * (i + .5) / n for i in range(n)]
        rows.append((p.name, entry, strip(p, times, 176 if wide else 320, info, ruler=wide)))
        if found:
            step = 1 / min(60.0, info["fps"])
            cells = []
            for h in found[:8]:
                cells += strip(p, [h["at"] + step * k for k in range(-7, 5)], 300, info, 3)
            join(cells, 6).save(out / "moments" / f"{L.key(p)}.jpg", quality=88)
    store.write_text(json.dumps(new, indent=1, ensure_ascii=False), encoding="utf-8")
    if not a.only:
        for f in out.glob("sheet-*.jpg"):
            f.unlink()
    pages, now, high = [], [], 0
    for name, e, cells in rows:
        r = join(cells, 8); im = Image.new("RGB", (max(r.width, 1200), r.height + 34), (12, 12, 12)); im.paste(r, (0, 34))
        at = ", ".join(f"{h['at']:.2f}" for h in e.get("maybe", []))
        facts = f"photo   {e['size'][0]}x{e['size'][1]}" if e["kind"] == "photo" else f"{e['seconds']} s   {e['size'][0]}x{e['size'][1]}   {e['fps']:g} fps   light {e['light']}   sharp {e['sharp']}   maybe a moment at {at or '-'}"
        ImageDraw.Draw(im).text((6, 4), f"{name}   {facts}", fill="white", font=L.font(20))
        if now and high + im.height > 1700:
            pages.append(now); now, high = [], 0
        now.append(im); high += im.height + 8
    if now:
        pages.append(now)
    for n, lines in enumerate(pages, 1):
        w = max(i.width for i in lines); sheet = Image.new("RGB", (w, sum(i.height + 8 for i in lines)), (45, 45, 45)); y = 0
        for i in lines:
            sheet.paste(i, (0, y)); y += i.height + 8
        sheet.save(out / (f"only-{a.only}-{n}.jpg" if a.only else f"sheet-{n}.jpg"), quality=86)
    todo = [k for k, v in new.items() if not v.get("shows")]
    print(f"\n{len(new)} files. Look at every {out.as_posix()}/sheet-*.jpg, one row for each file, and at {out.as_posix()}/moments/, where a clip has a sudden movement.")
    if todo:
        print(f'{len(todo)} of them have no "shows" yet: write it into {store}.')


if __name__ == "__main__":
    main()
