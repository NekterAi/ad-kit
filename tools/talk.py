"""talk.py: turns everything people say on camera into one list of sentences you can search and pick from.

    python tools/talk.py talk                 every clip and film in the folder "talk"
    python tools/talk.py talk --model medium.en   hears better, takes three times as long (small or medium, without .en, for other languages)

It writes into work/talk/:
  - lines.md      every sentence of every film with its file and its time. This is what you read, search and choose from
                  [p1], [p2] say which picture belongs to a line: another place, another person or another distance gets another number
  - <clip>.json   every word with its time, the ad builder needs it
  - <clip>.jpg    pictures over the clip, to see who talks, from where, and what stands behind them
  - <clip>-who.jpg    one picture for each number, so you can write down who p1 and p2 are

A long film is fine too, one with hours of interviews as well. About one minute of work for five minutes of talking.
The words are written down by a machine: names, numbers and slang can be wrong. Before you use a line, play it.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from PIL import Image, ImageDraw
import lib as L
from clips import strip, join, VIDEO


key = L.key


def words_of(path, model=None):
    """The words of a clip, from the store or freshly heard. With a model named, the store only counts if that model wrote it."""
    f = Path("work/talk") / (key(path) + ".json")
    if f.exists():
        d = L.load(f)
        if d["size"] == Path(path).stat().st_size and model in (None, d.get("model", "small.en")):
            return d
    print("listening to", Path(path).name, flush=True)
    info = L.probe(path)
    model = model or "small.en"; words = L.transcribe(path, model) if info["audio"] else []
    d = {"clip": Path(path).as_posix(), "size": Path(path).stat().st_size, "model": model, "seconds": round(info["seconds"], 2), "words": words, "noise": noise(path, words), "face": face(path, info), "pics": pictures(path, info, sentences(words))}
    L.save(f, d)
    return d


def noise(path, words):
    """How far the voice stands above everything else, in dB. Under 15 the room or an engine is nearly as loud as the talking."""
    if len(words) < 3:
        return None
    a = max(0, words[0]["s"] - 2); t, db = L.envelope(L.wav(path, a, min(600, words[-1]["e"] + 2 - a)))
    on = np.zeros(len(t), bool)
    for w in words:
        on[np.searchsorted(t, w["s"] - a):np.searchsorted(t, w["e"] - a)] = True
    return round(float(np.percentile(db[on], 80) - np.percentile(db, 6)), 1) if on.any() else None


def pictures(path, info, lines):
    """A number for each line: lines with the same picture behind them get the same one. It compares places, it doesn't recognize anybody."""
    if not info["h"] or not lines:
        return []
    step = -(-len(lines) // 240); out, kinds = [], []
    for n, (s, e, *_) in enumerate(lines):
        if n % step == 0:
            raw = L.ffraw(["-ss", f"{(s + e) / 2:.2f}", "-i", path, "-frames:v", "1", "-vf", "scale=48:48:flags=area,format=gray", "-f", "rawvideo", "-"])
            if len(raw) == 48 * 48:
                v = np.frombuffer(raw, np.uint8).astype(float); v = (v - v.mean()) / (v.std() * 48 + 1e-6)
                like = [float(v @ k) for k in kinds]
                if like and max(like) > .72:
                    now = int(np.argmax(like))
                else:
                    now = len(kinds); kinds.append(v)
        out.append(now + 1 if kinds else 1)
    return out


def face(path, info, a=None, b=None, n=12):
    """Where the face is between second a and b, as shares of the picture. None when no face was found."""
    try:
        import cv2
        find = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except Exception:
        return None
    if not info["h"]:
        return None
    seen, skin = [], []
    h = 480; w = round(info["w"] / info["h"] * h / 2) * 2
    for t in np.linspace(.5 if a is None else a, max(.6, info["seconds"] - .5) if b is None else b, n):
        raw = L.ffraw(["-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h},format=gray", "-f", "rawvideo", "-"])
        if len(raw) != w * h:
            continue
        g = np.frombuffer(raw, np.uint8).reshape(h, w)
        got = find.detectMultiScale(g, 1.1, 6, minSize=(h // 12, h // 12))
        if len(got):
            x, y, fw, fh = max(got, key=lambda r: r[2] * r[3])
            seen.append(((x + fw / 2) / w, (y + fh / 2) / h, fh / h))
            cut = f"scale={w}:{h}:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=gbrp16le" if info["hdr"] else f"scale={w}:{h},format=rgb24"
            raw = L.ffraw(["-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", cut, "-f", "rawvideo", "-pix_fmt", "rgb48le" if info["hdr"] else "rgb24", "-"])
            pic = np.frombuffer(raw, np.uint16 if info["hdr"] else np.uint8)
            if pic.size == w * h * 3:
                skin.append((pic.reshape(h, w, 3) / (65535 if info["hdr"] else 255))[y + fh // 5:y + fh * 4 // 5, x + fw // 5:x + fw * 4 // 5].reshape(-1, 3)[::7])
    if len(seen) < (3 if a is None else 2):
        return None
    m = np.median(np.array(seen), 0)
    if a is not None:                                                    # inside one shot a plate on the wall that looks like a face doesn't count
        near = [q for q in seen if abs(q[0] - m[0]) < .1 and .6 < q[2] / m[2] < 1.6]
        if len(near) * 2 > len(seen):
            seen = near; m = np.median(np.array(seen), 0)
    spread = float(np.abs(np.array(seen)[:, 0] - m[0]).max())
    out = {"x": round(float(m[0]), 3), "y": round(float(m[1]), 3), "tall": round(float(m[2]), 3), "moves": round(spread, 2)}
    if skin:
        skin = np.concatenate(skin); bright = lambda c: float(np.median(c @ [.2126, .7152, .0722])) * 100
        if info["hdr"]:                                                  # an HDR clip holds enough light to set the face right without losing anything
            tries = np.geomspace(.9, 2.6, 25); out["ev"] = round(float(min(tries, key=lambda e: abs(bright(L.normal(skin, info["hdr"], e)) - 57))), 2)
            skin = L.normal(skin, info["hdr"], out["ev"])
        out["light"] = round(bright(skin))
    return out


def shine(f):
    """Says when a face is too dark or too bright."""
    n = f.get("light")
    if n is None:
        return ""
    if n < 42:
        return f' The face is dark ({n} of 100): "light": {min(1.6, 1 + (55 - n) / 60):.2f} in the plan makes it brighter.'
    if n > 80:
        return f' The face is very bright ({n} of 100): "light": 0.80 in the plan helps a little, but what is white in the film stays white.'
    return f" Face brightness {n} of 100, good."


def sentences(words):
    out, now = [], []
    for i, w in enumerate(words):
        now.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        if w["w"][-1:] in ".?!" or gap > .8:
            out += short(now); now = []
    return [(q[0]["s"], q[-1]["e"], " ".join(x["w"] for x in q), [x["w"].strip(".,?!;:") for x in q if x["p"] < .4]) for q in out]


def short(ws):
    """Sometimes the machine forgets the full stops. Then a long line is cut at its longest pause."""
    if len(ws) <= 26:
        return [ws]
    gap = lambda i: ws[i]["s"] - ws[i - 1]["e"] + (.15 if ws[i - 1]["w"][-1:] in ",;:" else 0)
    k = max(range(5, len(ws) - 5), key=lambda i: gap(i) - .3 * abs(i / len(ws) - .5))
    if gap(k) < .12 and len(ws) <= 60:
        return [ws]
    return short(ws[:k]) + short(ws[k:])


def loud(q):
    if q is None or q >= 15:
        return ""
    return f' The voice is only {q:.0f} dB above the noise: write "clean": true into every line you take from here, and listen to one with tools/voice.py first.'


def who(path, d, lines, info, out):
    """One picture for each number."""
    pics = d.get("pics") or []; many = sorted(set(pics), key=pics.index)
    if len(many) < 2:
        return ""
    many = sorted(sorted(many, key=lambda q: -pics.count(q))[:24]); tiles = []
    for q in many:
        s, e, *_ = lines[pics.index(q)]; im = strip(path, [(s + e) / 2], 260, info)[0]
        tile = Image.new("RGB", (im.width, im.height + 34), (0, 0, 0)); tile.paste(im, (0, 34)); k = pics.count(q)
        ImageDraw.Draw(tile).text((6, 3), f"p{q}: {k} line{'s' if k > 1 else ''}", fill="white", font=L.font(22)); tiles.append(tile)
    join(tiles, max(1, min(len(tiles), 1900 // tiles[0].width))).save(out / f"{key(path)}-who.jpg", quality=88)
    return f" The numbers p1, p2 are different pictures (work/talk/{key(path)}-who.jpg)."


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder"); ap.add_argument("--model", help="small.en is the normal one")
    a = ap.parse_args()
    root = Path(a.folder)
    files = [root] if root.is_file() else sorted(p for p in root.rglob("*") if p.suffix.lower() in VIDEO and not p.name.startswith("."))
    if not files:
        sys.exit(f"No clips in {a.folder}.")
    out = Path("work/talk"); out.mkdir(parents=True, exist_ok=True)
    for p in files:
        d = words_of(p, a.model)
        info = L.probe(p)
        n = min(24, max(8, int(info["seconds"] // 10)))
        wide = info["w"] > info["h"]
        join(strip(p, [info["seconds"] * (i + .5) / n for i in range(n)], 176 if wide else 320, info, ruler=wide), 8).save(out / f"{key(p)}.jpg", quality=86)
    films = [d for d in (L.load(f) for f in sorted(out.glob("*.json"))) if Path(d["clip"]).exists()]     # everything heard so far, not only this time
    md = ["# Everything that is said", "", "Times are seconds in the file. \"Not sure\" = the machine may have misheard these words, listen before you use them.", ""]
    for d in films:
        p = Path(d["clip"]); info = L.probe(p); f = d["face"]; lines = sentences(d["words"]); pics = d.get("pics") or []
        many = len(set(pics)) > 1 and len(pics) == len(lines)
        md += [f"## {d['clip']}", "", f"{d['seconds']} seconds, {info['w']}x{info['h']}. " + (f"Face mostly at x {f['x']}, y {f['y']}.{shine(f)}" if f else "No face found: look at the picture and set x yourself.") + loud(d.get("noise")) + f" Pictures: work/talk/{key(p)}.jpg." + (who(p, d, lines, info, out) if many else ""), ""]
        md += [f"- {s:.1f} to {e:.1f}{f' [p{pics[n]}]' if many else ''}: {t}" + (f"   (not sure: {', '.join(q[:5])})" if q else "") for n, (s, e, t, q) in enumerate(lines)] or ["- nobody talks"]
        md.append("")
    (out / "lines.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{len(files)} files. Read work/talk/lines.md ({len(films)} films in it) and look at the pictures beside it.")


if __name__ == "__main__":
    main()
