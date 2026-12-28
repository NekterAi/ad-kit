"""Shared helpers. Everything runs on your own computer, nothing is sent anywhere."""
import difflib, json, os, re, subprocess, sys
from functools import lru_cache
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "4")                                # leaves the rest of the computer free
import numpy as np
from PIL import ImageFont

for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8")
    except Exception:
        pass
KIT = Path(__file__).resolve().parent.parent
SR = 16000


def ff(args, why="ffmpeg"):
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-threads", "4", "-filter_threads", "4", *map(str, args)], stdin=subprocess.DEVNULL, capture_output=True)
    if r.returncode:
        sys.exit(f"{why} did not work:\n{r.stderr.decode('utf-8', 'replace')[-1200:]}")


def ffraw(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-threads", "4", "-filter_threads", "4", *map(str, args)], stdin=subprocess.DEVNULL, capture_output=True)
    return r.stdout


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,avg_frame_rate,r_frame_rate,color_transfer:stream_side_data=rotation:format=duration",
                        "-of", "json", str(path)], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"Can't read {path}: {r.stderr.strip()[-300:]}")
    d = json.loads(r.stdout); v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    if not v:
        return {"w": 0, "h": 0, "fps": 0, "seconds": float(d["format"].get("duration", 0)), "audio": True, "hdr": ""}
    turn = abs(int(next((x["rotation"] for x in v.get("side_data_list", []) if "rotation" in x), 0))) % 180
    w, h = (v["height"], v["width"]) if turn == 90 else (v["width"], v["height"])
    def rate(s):
        a, b = (s or "0/1").split("/"); return float(a) / float(b) if float(b) else 0
    return {"w": w, "h": h, "fps": rate(v.get("avg_frame_rate")) or rate(v.get("r_frame_rate")) or 30, "seconds": float(d["format"].get("duration", 0)),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"]), "hdr": {"arib-std-b67": "hlg", "smpte2084": "pq"}.get(v.get("color_transfer"), "")}


# iPhone clips are often HDR: they hold more light than a normal video. The usual conversions push a bright face into white.
# This one keeps the skin: straight in the dark, a long soft shoulder in the light. "ev" says how bright, talk.py finds it from the face.
_TO709 = np.array([[1.6605, -.5876, -.0728], [-.1246, 1.1329, -.0083], [-.0182, -.1006, 1.1187]])
_LUMA = np.array([.2126, .7152, .0722])
EV = 1.6


def _light(e, kind):
    if kind == "pq":
        p = np.clip(e, 0, 1) ** (1 / 78.84375)
        return np.clip((np.maximum(p - .8359375, 0) / (18.8515625 - 18.6875 * p)) ** (1 / .1593017578) * 10, 0, 1)
    return np.where(e <= .5, e ** 2 / 3, (np.exp((np.maximum(e, .5) - .55991073) / .17883277) + .28466892) / 12)


def normal(rgb, kind, ev=EV):
    """HDR colors (0 to 1) as the colors of a normal video (0 to 1)."""
    def soft(v, a=.18, top=.98, white=5.0):
        u = np.maximum(v - a, 0) / (white - a); k = (white - a) / (top - a)
        return np.where(v < a, v, a + (top - a) * k * u / (1 + (k - 1) * u))
    x = np.maximum(_light(np.asarray(rgb, float), kind) @ _TO709.T, 0) * [.98, 1.015, .97] * ev
    y = x @ _LUMA; z = .45 * x * (soft(y) / np.maximum(y, 1e-6))[..., None] + .55 * soft(x); g = (z @ _LUMA)[..., None]
    return np.clip(g + (z - g) * .96 - .003, 0, 1) ** (1.30 / 2.2)


def _table(kind, ev):
    f = Path("work/color") / f"{kind}-{round(ev * 100)}.cube"
    if not f.exists():
        n = 33; g = np.linspace(0, 1, n); b, gr, r = np.meshgrid(g, g, g, indexing="ij")
        f.parent.mkdir(parents=True, exist_ok=True); part = f.with_suffix(f".{os.getpid()}")
        part.write_text(f"LUT_3D_SIZE {n}\n" + "\n".join("%.5f %.5f %.5f" % tuple(v) for v in normal(np.stack([r, gr, b], -1).reshape(-1, 3), kind, ev)) + "\n"); os.replace(part, f)
    return f.as_posix()


@lru_cache(None)
def ev_of(path):
    """How bright to make an HDR clip nobody measured yet. A face in it decides. Without one the light parts end up light, not white."""
    info = probe(path); k = 300 / min(info["w"], info["h"]); w, h = (max(2, round(info[s] * k / 2) * 2) for s in "wh"); seen, skin = [], []
    try:
        import cv2
        find = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    except Exception:
        find = None
    for t in np.linspace(.08, .92, 8) * info["seconds"]:
        raw = ffraw(["-ss", f"{t:.2f}", "-i", path, "-frames:v", "1", "-vf", f"scale={w}:{h}:flags=area:in_color_matrix=bt2020:in_range=tv:out_range=pc,format=gbrp16le", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-"])
        if len(raw) != w * h * 6:
            continue
        pic = np.frombuffer(raw, np.uint16).reshape(h, w, 3) / 65535; seen.append(pic[::4, ::4].reshape(-1, 3))
        for x, y, a, b in find.detectMultiScale((np.clip(pic @ _LUMA, 0, 1) * 255).astype(np.uint8), 1.1, 7, minSize=(30, 30)) if find else []:
            skin.append(pic[y + b // 5:y + b * 4 // 5, x + a // 5:x + a * 4 // 5].reshape(-1, 3))
    if not seen:
        return EV
    if len(skin) > 1:
        skin = np.concatenate(skin)[::3]
        return round(float(min(np.geomspace(.9, 2.6, 25), key=lambda e: abs(np.median(normal(skin, info["hdr"], e) @ _LUMA) - .57))), 2)
    pic = np.concatenate(seen)
    def off(e):
        y = normal(pic, info["hdr"], e) @ _LUMA
        return abs(max(np.percentile(y, 92) - .84, np.percentile(y, 50) - .55))
    return round(float(min(np.geomspace(.9, 3.2, 32), key=off)), 2)


def sdr(info, ev=None):
    """HDR to normal color as a filter that ends with a comma. Nothing for a normal clip."""
    if not info["hdr"]:
        return ""
    return (f"scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=gbrp12le,lut3d=file={_table(info['hdr'], ev or EV)}:interp=tetrahedral,"
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=colorspace=bt709:color_primaries=bt709:color_trc=bt709,")


def font(px, bold=True):
    return ImageFont.truetype(str(KIT / "fonts" / ("Poppins-Bold.ttf" if bold else "Poppins-SemiBold.ttf")), px)


_model = {}
def transcribe(path, model="small.en"):
    from faster_whisper import WhisperModel
    if model not in _model:
        _model[model] = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=4)
    segs, _ = _model[model].transcribe(str(path), word_timestamps=True, beam_size=5, condition_on_previous_text=False)
    out = []
    for w in (w for s in segs for w in s.words or []):
        t = w.word.strip()
        if out and t and not w.word.startswith(" ") and out[-1]["w"][-1:] not in ".?!" and w.start - out[-1]["e"] < .3:
            out[-1]["w"] += t; out[-1]["e"] = round(w.end, 3)             # "5" and ".6" belong together
        elif t:
            out.append({"w": t, "s": round(w.start, 3), "e": round(w.end, 3), "p": round(w.probability, 3)})
    return out


def wav(path, start=None, seconds=None, sr=SR):
    a = (["-ss", f"{start:.4f}"] if start is not None else []) + ["-i", path] + (["-t", f"{seconds:.4f}"] if seconds is not None else [])
    return np.frombuffer(ffraw([*a, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]), np.float32).copy()


def envelope(x, hop_ms=5, win_ms=20):
    hop, win = SR * hop_ms // 1000, SR * win_ms // 1000
    n = max(1, (len(x) - win) // hop)
    c = np.r_[0, np.cumsum(x.astype(np.float64) ** 2)]
    i = np.arange(n) * hop
    return i / SR + win / SR / 2, 10 * np.log10((c[i + win] - c[i]) / win + 1e-14)


def norm(s):
    return re.sub(r"[^a-z0-9$%']", "", s.lower().replace("\u2019", "'")).strip("'")


def toks(s):
    return [t for t in map(norm, s.split()) if t]


def find_phrase(words, phrase, start=0):
    """First and last index of a phrase in a list of words. '...' in the phrase stands for any words in between."""
    t = [norm(w["w"]) for w in words]
    parts = [p for p in (toks(x) for x in phrase.replace("\u2026", "...").split("...")) if p]
    if not parts:
        return None
    first, last = parts[0], parts[-1]
    for i in range(start, len(t) - len(first) + 1):
        if t[i:i + len(first)] == first:
            if len(parts) == 1:
                return i, i + len(first) - 1
            for j in range(i + len(first), len(t) - len(last) + 1):
                if t[j:j + len(last)] == last:
                    return i, j + len(last) - 1
    return None


def closest(words, phrase):
    """The passage that sounds most like the phrase, to show what the machine wrote down instead."""
    want = [w for part in phrase.replace("\u2026", "...").split("...") for w in toks(part)]
    t = [norm(w["w"]) for w in words]; a = " ".join(want)
    i, n = max(((k, n) for n in range(max(1, len(want) - 2), len(want) + 3) for k in range(len(t) - n + 1)),
               key=lambda q: difflib.SequenceMatcher(None, a, " ".join(t[q[0]:q[0] + q[1]]), autojunk=False).ratio(), default=(0, 0))
    return " ".join(w["w"] for w in words[i:i + n])


def key(path):
    """A short name for a file that no other file has, folders included."""
    p = Path(path)
    return (p.parent.as_posix().replace("/", "-").replace(":", "").replace(" ", "-") + "-" + p.stem.replace(" ", "-") + p.suffix.replace(".", "-")).strip("-.").lower()


def there(path, where):
    """Stops with a hint when a file from a plan doesn't exist."""
    p = Path(str(path))
    if p.is_file():
        return
    names = [q.as_posix() for q in p.parent.iterdir() if q.is_file()] if p.parent.is_dir() else []
    near = difflib.get_close_matches(p.as_posix(), names, 1, .5)
    sys.exit(f"{where}: can't find the file {path}" + (f". Did you mean {near[0]}?" if near else ". Names start in the main folder of the kit, like talk/anna.mov."))


def by_hand(path):
    """Reads a file that people write themselves, and explains a typing mistake in plain words."""
    p = Path(path)
    if not p.is_file():
        have = sorted(q.parent.as_posix() for q in Path("ads").glob("*/ad.json"))
        sys.exit(f"Can't find {p.as_posix()}." + (f" There are plans in: {', '.join(have)}" if have else " Start in the main folder of the kit."))
    t = p.read_text(encoding="utf-8-sig")
    try:
        return json.loads(t)
    except json.JSONDecodeError as e:
        line = (t.splitlines() + [""])[e.lineno - 1]
        if "escape" in e.msg:
            why = 'there is a backslash in a path. Write "/" instead: "talk/anna.mov"'
        elif any(q in line for q in "\u201c\u201d\u201e"):
            why = 'the quotes are curly ones. Use straight ones: "'
        elif "trailing comma" in e.msg or "property name" in e.msg or (e.msg == "Expecting value" and line.strip()[:1] in "]}"):
            why = "a comma too many, right before a bracket closes"
        elif "delimiter" in e.msg:
            why = "a comma or a colon is missing, here or at the end of the line before"
        else:
            why = e.msg
        sys.exit(f"{p.as_posix()} has a typing mistake in line {e.lineno}: {why}\n    {line.strip()[:140]}")


def exists(path):
    return Path(path).exists()


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def save(p, obj):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
