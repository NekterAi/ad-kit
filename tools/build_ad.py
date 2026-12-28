"""build_ad.py: builds the ad from a plan. People talk, action clips lie over their words, the voice never stops.

    python tools/build_ad.py ads/two-days/ad.json              the whole ad
    python tools/build_ad.py ads/two-days/ad.json --opening b  the same ad with another beginning (see "openings")
    python tools/build_ad.py ads/two-days/ad.json --plan       no video yet: only checks the plan and prints the shot list, in seconds
    python tools/build_ad.py ads/two-days/ad.json --quick      half size, to look at the rhythm

It writes into ads/two-days/out/:
  ad.mp4          finished, with captions, first line on the screen, name tags and end
  base.mp4        the same cut without any graphics, for HyperFrames or Remotion (see templates/)
  timeline.json   every word, shot and graphic with its time, both templates read it
  shots.md        the shot list for people

docs/plan.md explains every word of ad.json. Times are seconds. Paths start in the folder of the kit.
"""
import argparse, copy, difflib, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import lib as L
import cv2
from PIL import Image, ImageDraw, ImageFont
from talk import words_of, face, sentences

cv2.setNumThreads(4)
FPS, SRT = 30, 48000
HOP = SRT // FPS
LOOK = []


def look(t):
    if t not in LOOK:
        LOOK.append(t)


# ---------------------------------------------------------------- 0. the plan: typing mistakes first

SIDE = "speed x y zoom light contrast color warm fit note"
WORDS = {
    "the plan": "size say show hook captions key spell tags end colors caption_px caption_y zone music effects pause air band_y openings note",
    "say": f"clip text after pause air clean db seconds from moment land_at sound {SIDE}",
    "show": f"cover at clip from moment land land_at sound lead tail after {SIDE}",
    "hook": "text key until y captions_too note", "tags": "on text small seconds note", "end": f"text small seconds hold clip from sound {SIDE}",
    "music": "file from db duck out note", "effects": "file on at shift db note"}
NUMBERS = set("after pause air seconds from moment land_at speed light contrast color warm lead tail db duck out shift hold caption_px caption_y band_y".split())


def check_plan(plan, a=""):
    """Every mistake that can be seen without opening a film."""
    def words(d, where, kind):
        if not isinstance(d, dict):
            sys.exit(f"{a}{where}: this has to stand in curly brackets {{ }}")
        for k, v in d.items():
            if k not in WORDS[kind].split() and k != "_skip":
                near = difflib.get_close_matches(k, WORDS[kind].split(), 1, .5)
                sys.exit(f'{a}{where}: "{k}" is not a word I know' + (f'. Did you mean "{near[0]}"?' if near else ". docs/plan.md lists them all."))
            if k in NUMBERS and (isinstance(v, bool) or not isinstance(v, (int, float))):
                sys.exit(f'{a}{where}: "{k}" has to be a number without quotes, like "{k}": 1.5')

    def need(d, where, *ways):
        if not any(k in d for k in ways):
            sys.exit(f'{a}{where}: it needs {" or ".join(chr(34) + k + chr(34) for k in ways)}')
    words(plan, "the plan", "the plan")
    if not re.fullmatch(r"\d{3,4}x\d{3,4}", str(plan.get("size", "1080x1920"))) or any(int(q) % 2 for q in str(plan.get("size", "1080x1920")).split("x")):
        sys.exit(f'{a}"size" is "{plan["size"]}". Write it like "1080x1920": width, a small x, height, even numbers, no spaces.')
    if not plan.get("say"):
        sys.exit(f'{a}the plan has no "say", so there is nothing to hear.')
    for kind in ("say", "show", "tags", "effects"):
        for n, d in enumerate(plan.get(kind, []), 1):
            w = f"{kind} {n}"; words(d, w, kind)
            if kind in ("say", "show"):
                need(d, w, "clip"); L.there(d["clip"], a + w)
            if kind == "show":
                need(d, w, "cover", "at")
                if "land" in d and "moment" not in d:
                    look(f'{w}: "land" does nothing without "moment", the second of the clip that has to fall on "{d["land"]}".')
            if kind == "tags":
                need(d, w, "on"); need(d, w, "text")
            if kind == "effects":
                need(d, w, "file"); need(d, w, "on", "at"); L.there(d["file"], a + w)
    for kind in ("hook", "end", "music"):
        if plan.get(kind):
            words(plan[kind], kind, kind); need(plan[kind], kind, "file" if kind == "music" else "text")
    if plan.get("music"):
        L.there(plan["music"]["file"], a + "music")
    e = plan.get("end") or {}
    if "hold" in e:
        if not e.get("clip"):
            sys.exit(f'{a}end: "hold" needs a "clip" that runs in these seconds after the last word, and best also "from", the second where it starts')
        L.there(e["clip"], a + "end")
    if not a:
        for name, o in (plan.get("openings") or {}).items():
            check_plan({**{k: v for k, v in plan.items() if k == "say"}, **o}, f"opening {name}: ")


# ---------------------------------------------------------------- 1. the voice: find the words, cut tight

def voiced(x, t0, times, sr):
    """True where a voice sings through: it repeats itself 70 to 400 times a second. A breath, a click or wind doesn't."""
    n = int(sr * .04); lo, hi = sr // 400, sr // 70; out = np.zeros(len(times), bool)
    for k, t in enumerate(times):
        a = int((t - t0) * sr) - n // 2
        if a < 0 or a + n + hi > len(x):
            continue
        s = x[a:a + n + hi]; f = s[:n] - s[:n].mean(); e = np.dot(f, f) + 1e-9
        c = np.correlate(s - s.mean(), f, "valid")[lo:hi]; out[k] = c.max() > .5 * e
    return out


def tight(clip, words, i, j, pause, clean=None):
    """Exact start and end of words i to j in the clip, cut by the sound itself. Returns pieces [(from, to)] with long pauses taken out."""
    a = max(0, words[i]["s"] - .7)
    if clean:                                                             # the cuts are measured on what will be heard: the cleaned voice
        from voice import clean as cleaner
        from scipy.signal import resample_poly
        b = max(0, a - 6); x = resample_poly(cleaner(L.wav(clip, b, words[j]["e"] + 1.5 - b, SRT), clean, clip), 1, SRT // L.SR)[round((a - b) * L.SR):].astype(np.float32)
    else:
        x = L.wav(clip, a, words[j]["e"] + 1.0 - a)
    t, db = L.envelope(x); t = t + a
    inside = (t > words[i]["s"]) & (t < words[j]["e"])
    loud = np.percentile(db[inside], 80); floor = np.percentile(db, 6)
    noisy = loud - floor < 15
    thr = max(floor + 7, loud - 30) if not noisy else None
    before = words[i - 1]["e"] if i else -9
    after = words[j + 1]["s"] if j + 1 < len(words) else 1e9
    if noisy:
        look(f"{Path(clip).name} is loud behind the voice, so its cuts follow the word times and pauses inside a sentence stay longer. Listen to the joins." + ("" if clean else ' "clean": true in its lines may help.'))
        start = max(before, words[i]["s"] - .07); end = min(after, words[j]["e"] + .12)
    else:
        on = db > thr; sung = voiced(x, a, t, L.SR); breath = ~sung & (db < loud - 12); edge = db > max(thr, loud - 27)
        k = int(np.searchsorted(t, words[i]["s"] + .08)); quiet = 0; k0 = k
        while k > 0 and t[k] > max(before - .02, words[i]["s"] - .22) and quiet < 12:
            quiet = 0 if edge[k] else quiet + 1
            if edge[k]:
                k0 = k
            k -= 1
        start = max(before - .02, t[k0] - .045)
        k = int(np.searchsorted(t, words[j]["e"] - .08)); k = min(k, len(t) - 1); quiet = 0; k0 = k
        while k < len(t) - 1 and t[k] < min(after - .01, words[j]["e"] + .5) and quiet < 18:
            quiet = 0 if on[k] else quiet + 1
            if on[k]:
                k0 = k
            k += 1
        end = min(after, t[k0] + .04)
    pieces, now = [], start
    if noisy:
        holes = [(words[k]["e"], words[k + 1]["s"]) for k in range(i, j)]
    else:                                                                 # by the sound, not by the word times: those hide pauses inside a word
        m = np.where((t > start) & (t < end) & ((db < thr) | breath))[0]
        holes = [(t[q[0]], t[q[-1]]) for q in np.split(m, np.where(np.diff(m) > 1)[0] + 1) if len(q)]
        joined = []
        for h in holes:                                                   # a tick between two quiet stretches is still a pause
            if joined and h[0] - joined[-1][1] < .035:
                joined[-1] = (joined[-1][0], h[1])
            else:
                joined.append(h)
        holes = joined
    for p, q in holes:
        if q - p > pause + .06 and p > start and q < end:
            pieces.append((now, p + pause * .5)); now = q - pause * .5
    pieces.append((now, end))
    if not noisy:                                                         # a click or a breath alone is no piece
        pieces = [(p, q) for p, q in pieces if q - p > .22 or sung[(t > p) & (t < q)].any()] or pieces
    out = []
    for p, q in (x for x in pieces if x[1] - x[0] > .05):                 # a single short word keeps its pause, cut out alone it would flash by
        if out and (q - p < .35 or out[-1][1] - out[-1][0] < .35) and p - out[-1][1] < .5:
            out[-1] = (out[-1][0], float(q))
        else:
            out.append((float(p), float(q)))
    return out


def lay_out(plan):
    """All spoken pieces and inserted clips, one after the other, on whole pictures."""
    out, at = [], 0
    for n, it in enumerate(plan["say"]):
        clip = it["clip"]
        if "text" not in it:
            if "seconds" not in it:
                sys.exit(f'say {n + 1}: it has no "text". A clip without words needs "seconds" and "from" or "moment"')
            frames = round(it["seconds"] * FPS)
            out.append({"kind": "insert", "item": n, "at": at, "frames": frames, **it, "in": start_of(it, frames, None)}); at += frames
            continue
        words = words_of(clip)["words"]
        first = next((k for k, w in enumerate(words) if w["e"] > it.get("after", -1)), 0)
        hit = L.find_phrase(words, it["text"], first)
        if not hit:
            sys.exit(f'say {n + 1}: these words are not in {clip}: "{it["text"]}"\nThe closest there is: "{L.closest(words, it["text"])}"\nCopy them exactly from work/talk/lines.md. For a long part write the first words ... the last words.')
        times, more = [words[hit[0]]["s"]], L.find_phrase(words, it["text"], hit[0] + 1)
        while more and len(times) < 9:
            times.append(words[more[0]]["s"]); more = L.find_phrase(words, it["text"], more[0] + 1)
        if len(times) > 1 and "after" not in it:
            look(f'"{it["text"][:40]}" is said {len(times)} times in {Path(clip).name}, at {", ".join(f"{q:.1f}" for q in times)} s. The first one is used. "after": {times[1] - .3:.1f} takes the second one.')
        i, j = hit
        cuts = tight(clip, words, i, j, it.get("pause", plan.get("pause", .2)), it.get("clean"))
        air = it.get("air", plan.get("air", .09))
        if it is plan["say"][-1] and "air" not in it and not plan.get("end", {}).get("hold"):
            air = .4                                                      # the last word may ring out
        spans = []
        for k, (a, b) in enumerate(cuts):
            if k == len(cuts) - 1:
                b = min(b + air, words[j + 1]["s"] - .02 if j + 1 < len(words) else b + air) if air else b
                b = max(b, cuts[k][1])
            spans.append((a, max(1, int(np.ceil((b - a) * FPS - .15)))))
        for k, (a, fr) in enumerate(spans):
            low, high = (a - .05 if k else -9), (spans[k + 1][0] - .05 if k + 1 < len(spans) else 1e9)     # every word lands in exactly one piece
            ws = []
            for w in (w for w in words[i:j + 1] if low <= (w["s"] + w["e"]) / 2 < high):
                s0 = min(max(0, w["s"] - a), fr / FPS - .05); ws.append({"w": w["w"], "s": round(at / FPS + s0, 3), "e": round(at / FPS + min(fr / FPS, max(s0 + .08, w["e"] - a)), 3)})
            out.append({"kind": "talk", "item": n, "at": at, "frames": fr, "in": a, "words": ws, **{q: v for q, v in it.items() if q != "from"}}); at += fr
    return out, at


PHOTO = (".jpg", ".jpeg", ".png", ".webp")


def start_of(it, frames, land):
    """Where a clip has to begin, so that its moment falls on the right word (land = seconds after the start of the shot)."""
    sp = it.get("speed", 1)
    if "moment" in it:
        land = land if land is not None else it.get("land_at", frames / FPS * .45)
        s = it["moment"] - land * sp
        if s < 0:
            look(f"{Path(it['clip']).name}: the clip starts too late for its moment to land there, it comes {-s / sp:.2f} s early.")
        return max(0, s)
    if Path(it["clip"]).suffix.lower() in PHOTO:
        return 0
    if "from" not in it:
        sys.exit(f'{it["clip"]}: say where it starts, with "from" or with "moment"')
    return it["from"]


# ---------------------------------------------------------------- 2. the picture: which clip is on the screen when

def begin(d, pieces):
    """With another opening the first ad starts later. Its clips, tags and effects look for their words only from there on."""
    return next((p["at"] / FPS for p in pieces if p["item"] >= d.get("_skip", 0)), 0)


def shots_of(plan, pieces, total):
    words = [w for p in pieces if p["kind"] == "talk" for w in p["words"]]
    cover = []
    for n, s in enumerate(plan.get("show", [])):
        t0 = begin(s, pieces)
        if "at" in s:
            f0, f1 = round((t0 + s["at"][0]) * FPS), round((t0 + s["at"][1]) * FPS)
        else:
            k = next((k for k, w in enumerate(words) if w["s"] >= t0 + s.get("after", 0) - .02), 0)
            hit = L.find_phrase(words, s["cover"], k)
            if not hit:
                sys.exit(f'show {n + 1}: the ad never says "{s["cover"]}"')
            f0 = round(words[hit[0]]["s"] * FPS) - 1 + round(s.get("lead", 0) * FPS); f1 = round((words[hit[1]]["e"] + s.get("tail", 0)) * FPS) + 1
        cover.append({**s, "kind": "action", "f0": max(0, f0), "f1": min(total, f1)})
    cover += [{**p, "f0": p["at"], "f1": p["at"] + p["frames"], "kind": "action", "own": True} for p in pieces if p["kind"] == "insert"]
    cover.sort(key=lambda s: s["f0"])
    for a, b in zip(cover, cover[1:]):
        if a["f1"] > b["f0"]:
            a["f1"] = b["f0"]                                            # the next clip wins
        elif b["f0"] - a["f1"] < 9:
            a["f1"] = b["f0"]                                            # no flash of a face between two clips
    starts = [p["at"] for p in pieces if p["kind"] == "talk"]; ends = [p["at"] + p["frames"] for p in pieces if p["kind"] == "talk"]
    for k, s in enumerate(cover):                                         # no flash of a face at the start or the end of a piece of talking either
        low = cover[k - 1]["f1"] if k else 0; high = cover[k + 1]["f0"] if k + 1 < len(cover) else total
        s["f0"] = max([low] + [q for q in starts if 0 < s["f0"] - q < 9] or [0]) if any(0 < s["f0"] - q < 9 for q in starts) else s["f0"]
        s["f1"] = min([high] + [q for q in ends if 0 < q - s["f1"] < 9]) if any(0 < q - s["f1"] < 9 for q in ends) else s["f1"]
    if cover and cover[0]["f0"] < 6:
        cover[0]["f0"] = 0
    if cover and total - cover[-1]["f1"] < 9:
        cover[-1]["f1"] = total
    shots = []
    for s in cover:
        n = s["f1"] - s["f0"]
        if n < 1:
            look(f"{Path(s['clip']).name} is completely hidden by the clip after it."); continue
        land = None
        if "land" in s:
            hit = L.find_phrase(words, s["land"], next((k for k, w in enumerate(words) if w["s"] * FPS >= s["f0"] - 2), 0))
            if not hit or words[hit[0]]["s"] * FPS >= s["f1"]:
                sys.exit(f'{s["clip"]}: "land" says "{s["land"]}", but the ad doesn\'t say that during this clip')
            land = words[hit[0]]["s"] - s["f0"] / FPS
        if not s.get("own"):
            s["in"] = start_of(s, n, land)
        photo = Path(s["clip"]).suffix.lower() in PHOTO
        if not photo:
            info = L.probe(s["clip"]); sp = s.get("speed", 1)
            if s["in"] + n / FPS * sp > info["seconds"] + .05:
                sys.exit(f"{s['clip']}: it is {info['seconds']:.1f} s long, this shot needs {s['in']:.1f} to {s['in'] + n / FPS * sp:.1f} s. Start earlier, cover fewer words, or use a slower speed.")
            if info["fps"] * sp < 23:
                look(f"{Path(s['clip']).name}: at speed {sp} only {info['fps'] * sp:.0f} pictures a second are left, that stutters. {24 / info['fps']:.2f} is the slowest it can go.")
        if n < 12 and not s.get("own"):
            look(f"{Path(s['clip']).name} is on the screen for only {n / FPS:.2f} s.")
        shots.append({**s, "photo": photo})
    free = np.ones(total, bool)
    for s in shots:
        free[s["f0"]:s["f1"]] = False
    last, side, jumps = None, 0, []
    for p in pieces:
        if p["kind"] != "talk":
            continue
        f = p["at"]
        while f < p["at"] + p["frames"]:
            if not free[f]:
                f += 1; continue
            g = f
            while g < p["at"] + p["frames"] and free[g]:
                g += 1
            seen_before = f > 0 and free[f - 1]
            if seen_before and last == p["clip"] and "zoom" not in p:
                side = 1 - side                                           # same person right after a cut: the other framing hides the jump
                jumps.append(f / FPS)
            elif not seen_before:
                side = 0
            zoom = p.get("zoom", [1.0, 1.16][side])
            shots.append({**p, "kind": "talk", "f0": f, "f1": g, "in": p["in"] + (f - p["at"]) / FPS, "zoom": zoom, "auto": "zoom" not in p, "photo": False})
            if g - f < 14 and g < total:
                look(f"The talker is back for only {(g - f) / FPS:.2f} s at {f / FPS:.1f} s. Cover that too, or give them at least a second.")
            last = p["clip"]; f = g
    shots.sort(key=lambda s: s["f0"]); W, H = map(int, plan.get("size", "1080x1920").split("x")); wide = []
    for s in shots:
        if s["kind"] == "talk":
            s["face"] = face_of(s)
        elif "x" not in s and s.get("fit") != "band":
            w, h = (lambda q: (q.shape[1], q.shape[0]))(photo_of(s["clip"])) if s["photo"] else (L.probe(s["clip"])["w"], L.probe(s["clip"])["h"])
            if w / h > 1.6 * W / H and Path(s["clip"]).name not in wide:
                wide.append(Path(s["clip"]).name)
    if wide:
        look(f'Only the middle of these wide clips is on the screen: {", ".join(wide)}. Is the action in it? "x" moves the crop, "fit": "band" shows the whole width.')
    used = {}; notes = L.by_hand("work/clips/clips.json") if Path("work/clips/clips.json").exists() else {}
    for s in shots:
        if s["kind"] == "action":
            e = notes.get(Path(s["clip"]).as_posix(), {}); ok = str(e.get("ok") or "yes").strip(); a = s.get("in") or 0; b = a + (s["f1"] - s["f0"]) / FPS * s.get("speed", 1)
            if not ok.lower().startswith("yes"):
                look(f'{Path(s["clip"]).name}: your notes in clips.json say "{ok}".')
            if not s["photo"] and (a < e.get("use_from", 0) - .05 or b > e.get("use_to", 1e9) + .05):
                look(f'{Path(s["clip"]).name}: the ad uses second {a:.1f} to {b:.1f}, your notes allow {e.get("use_from", 0)} to {e.get("use_to", "the end")}.')
            for (a, b) in used.get(s["clip"], []):
                if s["in"] < b and s["in"] + (s["f1"] - s["f0"]) / FPS * s.get("speed", 1) > a and not s["photo"]:
                    look(f"The same second of {Path(s['clip']).name} is shown twice.")
            used.setdefault(s["clip"], []).append((s["in"] if not s["photo"] else 0, (s["in"] if not s["photo"] else 0) + (s["f1"] - s["f0"]) / FPS))
    return shots, words, jumps


def photo_of(path):
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


def face_of(s):
    """Where the face is in exactly this shot. One film can hold two people or two places, so one crop for all of it would show an empty wall."""
    whole = words_of(s["clip"])["face"] or {}; a, b = s["in"], s["in"] + (s["f1"] - s["f0"]) / FPS
    store = Path("work/faces.json"); known = L.load(store) if store.exists() else {}
    k = f"{L.key(s['clip'])} {Path(s['clip']).stat().st_size} {a:.1f} {b:.1f}"
    if k not in known:
        known[k] = face(s["clip"], L.probe(s["clip"]), a + .04, max(a + .05, b - .08), 5); L.save(store, known)
    f = known[k]
    if not f:
        if "x" not in s:
            t = s["f0"] / FPS
            look(f'No face found in the shot at {t:.1f} s ({Path(s["clip"]).name}, second {a:.0f}). ' + ("It is cropped like the rest of that film: look at it, " if whole else "The middle of the picture is used: look at it, ") + '"x" in that line moves it.')
        return whole
    same = whole and abs(f["x"] - whole["x"]) < .15 and .6 < f["tall"] / whole["tall"] < 1.6
    return {**f, "ev": whole["ev"]} if same and "ev" in whole else f          # one light for one place, or the picture pumps at every cut


def who_is(p):
    """Film and picture number: two pieces with the same answer show the same person in the same place."""
    if p["kind"] != "talk":
        return p["kind"]
    d = words_of(p["clip"]); at = [k for k, q in enumerate(sentences(d["words"])) if q[0] <= p["in"] + .4]; pics = d.get("pics") or []
    return p["clip"], pics[at[-1]] if at and at[-1] < len(pics) else 0


def two(v):
    return (v[0], v[1]) if isinstance(v, (list, tuple)) else (v, v)


def frames_of(s, W, H, plan):
    """The pictures of one shot, cropped, moved and zoomed. Smooth, because it moves in parts of a pixel."""
    n = s["f1"] - s["f0"]; clip = s["clip"]
    info = None if s["photo"] else L.probe(clip)
    if s["photo"]:
        im = photo_of(clip); w, h = im.shape[1], im.shape[0]
    else:
        w, h = info["w"], info["h"]
    f = s.get("face") or {}
    z0, z1 = two(s.get("zoom", [1.0, 1.06] if s["photo"] else 1.0))
    band = s.get("fit") == "band"
    fill = W / w if band else max(W / w, H / h)
    if f and s.get("auto") and f["tall"] < .14:                          # a small person in a wide picture: come closer, but not so close that it gets soft
        near = max(1, min(.14 / f["tall"], 1.7, 1.35 / fill)); z0, z1 = z0 * near, z1 * near
    top = max(z0, z1, 1.0)
    scale = fill * top
    dw, dh = max(W, round(w * scale / 2) * 2), max(2 if band else H, round(h * scale / 2) * 2)
    if scale > 1.9:
        look(f"{Path(clip).name} is blown up {scale:.1f} times, it will look soft. {'Try fit band.' if w > h and H > W else 'Use a bigger file.'}")
    if f.get("moves", 0) > .12 and "x" not in s and w > h:
        look(f'The face moves a lot in the shot at {s["f0"] / FPS:.1f} s, or two people are in it. Check the crop. "x": [0.3, 0.6] moves it along during the line.')
    x0, x1 = two(s.get("x", f.get("x", .5))); y0, y1 = two(s.get("y", f.get("y", .5)))
    tone = f"eq=gamma={s.get('light', 1)}:contrast={s.get('contrast', 1)}:saturation={s.get('color', 1)}," if any(q in s for q in ("light", "contrast", "color")) else ""
    warm = s.get("warm", 0)
    if warm:
        tone += f"colorbalance=rm={warm * .5:.3f}:bm={-warm * .5:.3f},"
    if s["photo"]:
        base = cv2.resize(im, (dw, dh), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC); proc = None
    else:
        sp = s.get("speed", 1)
        cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-threads", "4", "-filter_threads", "4", "-ss", f"{s['in']:.4f}", "-t", f"{n / FPS * sp + 1:.3f}", "-i", str(clip), "-an",
               "-vf", f"setpts=(PTS-STARTPTS)/{sp},fps={FPS}:start_time=0,scale={dw}:{dh}:flags=bicubic,{L.sdr(info, f.get('ev') or (L.ev_of(str(clip)) if info['hdr'] else None))}{tone}null", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"]
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=dw * dh * 3)
        base = None
    for i in range(n):
        u = i / max(1, n - 1)
        if proc:
            raw = proc.stdout.read(dw * dh * 3)
            if len(raw) == dw * dh * 3:
                base = np.frombuffer(raw, np.uint8).reshape(dh, dw, 3)
            elif base is None:
                sys.exit(f"{clip}: no picture at {s['in']:.2f} s")
        z = (z0 + (z1 - z0) * u) / top
        cx = x0 + (x1 - x0) * u; cy = y0 + (y1 - y0) * u
        if band:
            small = cv2.resize(base, (W // 12, H // 12), interpolation=cv2.INTER_AREA) if dh >= H else cv2.resize(base[:, dw // 2 - min(dw, dh * W // H) // 2:dw // 2 + min(dw, dh * W // H) // 2], (W // 12, H // 12), interpolation=cv2.INTER_AREA)
            pic = (cv2.resize(cv2.GaussianBlur(small, (0, 0), 6), (W, H), interpolation=cv2.INTER_CUBIC) * .38).astype(np.uint8)
            hh = min(H, round(dh / top)); ox = np.clip(cx * dw - W / z / 2, 0, dw - W / z)
            m = np.float32([[1 / z, 0, ox], [0, 1 / z, dh / 2 - hh / z / 2]])
            y = int(np.clip(H * plan.get("band_y", .4) - hh / 2, 0, H - hh))
            pic[y:y + hh] = cv2.warpAffine(base, m, (W, hh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        else:
            ox = np.clip(cx * dw - W / z / 2, 0, dw - W / z)
            fy = cy if s["kind"] == "action" else None
            oy = np.clip((cy * dh - H / z / 2) if fy is not None else cy * dh - H / z * np.clip(cy, .3, .42), 0, dh - H / z)
            m = np.float32([[1 / z, 0, ox], [0, 1 / z, oy]])
            pic = cv2.warpAffine(base, m, (W, H), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
        yield pic
    if proc:
        proc.stdout.close(); proc.kill(); proc.wait()


# ---------------------------------------------------------------- 3. the graphics

def rgb(c):
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def off_the_face(tl, shots, W, H, plan):
    """Without a "y" the first line stands at the top. If that is where a face is while it's on, it goes under the chin."""
    if "hook" not in tl or "y" in tl["hook"]:
        return
    boxes = [b for b in (face_box(s, W, H, plan) for s in shots if s["kind"] == "talk" and s["f0"] < tl["hook"]["e"] * FPS - 6) if b is not None]
    if not boxes:
        return
    g = Graphics(tl); a, _, _, top = g.hook(); low = top + a.shape[0]
    if all(top > y + h or low < y - .22 * h for x, y, w, h in boxes):     # hair counts too
        return
    room = min(g.low, tl["caption_y"] * H - 90 * g.u if tl["captions"] and tl["captions"][0]["s"] < tl["hook"]["e"] else g.low)
    under = max(y + 1.18 * h for x, y, w, h in boxes)
    if under + a.shape[0] < room:
        tl["hook"]["y"] = round(under / H, 3); print("The first line stood on the face, so it went under it. \"y\" in \"hook\" moves it.")
    else:
        look('The first line stands on a face. A smaller "zoom" for that sentence, a shorter line, an earlier "until" or "y" in "hook" helps.')


def face_box(first, W, H, plan):
    """The face in the finished picture at the start of a shot: x, y, width, height."""
    find = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml"); got = []
    for i, pic in enumerate(frames_of(first, W, H, plan)):
        if i > 24:
            break
        if i % 6 == 0:
            k = 540 / min(W, H); small = cv2.cvtColor(cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
            got += [[v / k for v in max(f, key=lambda r: r[2])] for f in [find.detectMultiScale(small, 1.1, 6, minSize=(40, 40))] if len(f)]
    return np.median(np.array(got), 0) if got else None


class Graphics:
    def __init__(self, tl):
        self.tl = tl; self.W, self.H = tl["size"]; self.u = min(self.W, self.H * (.62 if self.H > self.W else .85)) / 1080
        self.cache = {}; z = tl["zone"]
        self.left, self.right = self.W * z["side"], self.W * (1 - z["side"])
        self.top, self.low = self.H * z["top"], self.H * (1 - z["bottom"])
        self.acc = rgb(tl["colors"]["accent"]); self.back = rgb(tl["colors"]["back"])
        self.at = {}

    def font(self, px, heavy=True):
        k = (round(px), heavy)
        if k not in self.cache:
            self.cache[k] = ImageFont.truetype(str(L.KIT / "fonts" / ("Poppins-ExtraBold.ttf" if heavy else "Poppins-SemiBold.ttf")), round(px))
        return self.cache[k]

    def fit(self, text, px, wide, heavy=True):
        while self.font(px, heavy).getlength(text) > wide and px > 16:
            px -= 2
        return px

    def picture(self, im, x, y):
        a = np.asarray(im).astype(np.float32); return a[..., 2::-1], a[..., 3:] / 255, int(round(x)), int(round(y))

    def hook(self):
        if "hook" in self.at:
            return self.at["hook"]
        h = self.tl["hook"]; wide = self.right - self.left - 56 * self.u
        px = min(self.fit(t, 92 * self.u, wide) for t in h["text"]); f = self.font(px); pad, gap = 28 * self.u, 10 * self.u
        rows = []; key = {L.norm(k) for k in h.get("key", [])}
        hh = px * 1.36
        im = Image.new("RGBA", (self.W, round((hh + gap) * len(h["text"]) + 4))); d = ImageDraw.Draw(im)
        for i, t in enumerate(h["text"]):
            w = f.getlength(t); x = (self.W - w) / 2; y = i * (hh + gap)
            d.rounded_rectangle([x - pad, y, x + w + pad, y + hh], 16 * self.u, fill=(*self.back, 238))
            for word in t.split(" "):
                d.text((x, y + hh / 2), word, font=f, fill=self.acc if L.norm(word) in key else (255, 255, 255), anchor="lm"); x += f.getlength(word + " ")
        self.at["hook"] = self.picture(im, 0, h.get("y", self.tl["zone"]["top"]) * self.H + 6 * self.u)
        return self.at["hook"]

    def caption(self, c, now):
        g = self.tl["captions"][c]; k = (c, now)
        if k in self.at:
            return self.at[k]
        px = self.tl.get("caption_px", 78 if self.H > self.W else 62) * self.u; wide = self.right - self.left
        words = [w["w"] for w in g["words"]]; f = self.font(self.fit(max(words, key=len), px, wide)); px = f.size
        lines = [[]]
        for i, w in enumerate(words):
            if lines[-1] and f.getlength(" ".join(words[j] for j in lines[-1] + [i])) > wide:
                lines.append([])
            lines[-1].append(i)
        if len(lines) > 1 and len(lines[-1]) == 1 and len(lines[-2]) > 2:
            lines[-1].insert(0, lines[-2].pop())
        lh = px * 1.18; m = round(30 * self.u)
        im = Image.new("RGBA", (self.W, round(lh * len(lines) + 2 * m))); sh = Image.new("L", im.size); d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh)
        for r, line in enumerate(lines):
            x = (self.W - f.getlength(" ".join(words[j] for j in line))) / 2; y = m + lh * (r + .5)
            for j in line:
                col = (255, 255, 255, 255) if j <= now else (255, 255, 255, 160)
                if g["words"][j].get("key") and j <= now:
                    col = (*self.acc, 255)
                s.text((x, y + 3 * self.u), words[j], font=f, fill=255, anchor="lm", stroke_width=round(5 * self.u))
                d.text((x, y), words[j], font=f, fill=col, anchor="lm"); x += f.getlength(words[j] + " ")
        soft = cv2.GaussianBlur(np.asarray(sh), (0, 0), 7 * self.u)
        soft = np.clip(soft.astype(np.float32) * 1.25, 0, 215).astype(np.uint8)
        whole = Image.merge("RGBA", (*[Image.new("L", im.size, 0)] * 3, Image.fromarray(soft))); whole.alpha_composite(im)
        y = self.tl["caption_y"] * self.H - im.height / 2
        self.at[k] = self.picture(whole, 0, y)
        return self.at[k]

    def tag(self, i):
        if ("tag", i) in self.at:
            return self.at["tag", i]
        t = self.tl["tags"][i]; wide = (self.right - self.left) * .8
        a = self.font(self.fit(t["text"], 50 * self.u, wide)); b = self.font(self.fit(t.get("small", ""), 40 * self.u, wide, False), False); p = 20 * self.u
        w = max(a.getlength(t["text"]), b.getlength(t.get("small", ""))) + 2 * p + 8 * self.u; h = a.size * 1.25 + (b.size * 1.35 if t.get("small") else 0) + 1.5 * p
        im = Image.new("RGBA", (round(w), round(h))); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w - 1, h - 1], 12 * self.u, fill=(*self.back, 235)); d.rounded_rectangle([0, 0, 8 * self.u, h - 1], 4 * self.u, fill=self.acc)
        d.text((p + 8 * self.u, p * .7), t["text"], font=a, fill="white"); d.text((p + 8 * self.u, p * .7 + a.size * 1.25), t.get("small", ""), font=b, fill=(215, 215, 215))
        cap = self.tl["caption_y"] * self.H - 120 * self.u
        self.at["tag", i] = self.picture(im, self.left, min(self.low, cap) - h)
        return self.at["tag", i]

    def end(self):
        if "end" in self.at:
            return self.at["end"]
        e = self.tl["end"]; wide = self.right - self.left; f = self.font(self.fit(max(e["text"].split("\n"), key=len), 104 * self.u, wide)); g = self.font(self.fit(e.get("small", ""), 46 * self.u, wide - 90 * self.u))
        rows = e["text"].split("\n"); h = f.size * 1.2 * len(rows) + (g.size * 2.6 if e.get("small") else 0)
        im = Image.new("RGBA", (self.W, round(h + 8))); d = ImageDraw.Draw(im)
        for i, t in enumerate(rows):
            d.text((self.W / 2, f.size * 1.2 * (i + .5)), t, font=f, fill="white", anchor="mm")
        if e.get("small"):
            w = g.getlength(e["small"]); y = f.size * 1.2 * len(rows) + g.size * 1.5
            d.rounded_rectangle([self.W / 2 - w / 2 - 44 * self.u, y - g.size * .95, self.W / 2 + w / 2 + 44 * self.u, y + g.size * .95], g.size * .95, fill=self.acc); d.text((self.W / 2, y), e["small"], font=g, fill=self.back, anchor="mm")
        self.at["end"] = self.picture(im, 0, self.low - h - 26 * self.u)
        return self.at["end"]

    def draw(self, pic, t):
        pic = pic.copy(); tl = self.tl; e = tl.get("end"); ending = e and e["s"] <= t
        if ending:
            pic = (pic * (1 - .55 * min(1, (t - e["s"]) * FPS / 10))).astype(np.uint8)
            self.put(pic, self.end(), 0, 0, min(1, (t - e["s"]) * FPS / 8))
            return pic
        h = tl.get("hook")
        if h and t < h["e"]:
            self.put(pic, self.hook(), 0, 26 * self.u * (1 - min(1, t * FPS / 9)) ** 3, min(1, (h["e"] - t) * FPS / 4))
        for i, g in enumerate(tl["tags"]):
            if g["s"] <= t < g["e"]:
                u = min(1, (t - g["s"]) * FPS / 8); self.put(pic, self.tag(i), -self.W * .5 * (1 - u) ** 3, 0, min(1, (g["e"] - t) * FPS / 6))
        for i, c in enumerate(tl["captions"]):
            if c["s"] <= t < c["e"]:
                now = max([k for k, w in enumerate(c["words"]) if w["s"] <= t + .04] or [0]); self.put(pic, self.caption(i, now), 0, 0, 1)
        return pic

    def put(self, pic, layer, dx, dy, alpha):
        col, a, x, y = layer; x += int(round(dx)); y += int(round(dy)); h, w = a.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.W, x + w), min(self.H, y + h)
        if x1 <= x0 or y1 <= y0 or alpha <= 0:
            return
        a = a[y0 - y:y1 - y, x0 - x:x1 - x] * alpha; col = col[y0 - y:y1 - y, x0 - x:x1 - x]
        pic[y0:y1, x0:x1] = (pic[y0:y1, x0:x1] * (1 - a) + col * a + .5).astype(np.uint8)


def timeline(plan, pieces, shots, words, total, W, H):
    tall = H / W
    z = plan.get("zone") or ({"top": .14, "bottom": .35, "side": .06} if tall > 1.5 else {"top": .05, "bottom": .08, "side": .05})
    tl = {"size": [W, H], "fps": FPS, "seconds": round(total / FPS, 3), "frames": total, "base": "base.mp4",
          "colors": {"accent": "#F5A524", "text": "#FFFFFF", "back": "#101010", **plan.get("colors", {})}, "zone": z,
          "caption_y": plan.get("caption_y", .585 if tall > 1.5 else .80 if tall > 1 else .87), "tags": [], "captions": []}
    if "caption_px" in plan:
        tl["caption_px"] = plan["caption_px"]
    end = plan.get("end")
    if end:
        s = total / FPS - end.get("seconds", end.get("hold") or 2.5)
        tl["end"] = {"s": round(s, 3), "e": round(total / FPS, 3), "text": end["text"], "small": end.get("small", "")}
        under = [w["w"] for w in words if w["s"] > s - .15]
        if under:
            look(f'The end text lies over the last {total / FPS - s:.1f} s, so these words have no captions: "{" ".join(under)}". "hold": 2.5 with a "clip" gives the end its own seconds after the last word.')
    h = plan.get("hook")
    if h:
        until = h.get("until", 3.0)
        if isinstance(until, str):
            hit = L.find_phrase(words, until)
            if not hit:
                sys.exit(f'hook: "until" says "{until}", but the ad never says that. Copy the words from a "text" under "say", or write a number of seconds.')
            until = words[hit[1]]["e"] + .1
        rows = h["text"] if isinstance(h["text"], list) else [h["text"]]
        if len(rows) == 1 and tall > 1 and len(rows[0]) > 17 and " " in rows[0]:         # one long row would come out tiny
            t = rows[0]; k = min((i for i, c in enumerate(t) if c == " "), key=lambda i: abs(i - len(t) / 2)); rows = [t[:k], t[k + 1:]]
        tl["hook"] = {"text": rows, "key": h.get("key", []), "s": 0, "e": round(until, 3), **({"y": h["y"]} if "y" in h else {})}
    for t in plan.get("tags", []):
        t0 = begin(t, pieces); hit = L.find_phrase(words, t["on"], next((k for k, w in enumerate(words) if w["s"] >= t0 - .02), 0))
        if not hit:
            sys.exit(f'tag "{t["text"]}": the ad never says "{t["on"]}"')
        s = words[hit[0]]["s"]; tl["tags"].append({"s": round(s, 3), "e": round(s + t.get("seconds", 2.5), 3), "text": t["text"], "small": t.get("small", "")})
    if plan.get("captions", True):
        most, chars = (3, 17) if tall > 1 else (6, 34)
        spell = {L.norm(k): v for k, v in plan.get("spell", {}).items()}; keys = {L.norm(k) for k in plan.get("key", [])}
        groups, now = [], []
        for i, w in enumerate(words):
            now.append(i)
            nxt = words[i + 1] if i + 1 < len(words) else None
            text = " ".join(words[k]["w"] for k in now)
            if not nxt or w["w"][-1:] in ".,?!;:" or nxt["s"] - w["e"] > .35 or len(now) >= most or len(text + " " + nxt["w"]) > chars:
                groups.append(now); now = []
        for a, b in zip(groups, groups[1:]):
            if len(b) == 1 and len(a) > 2 and words[a[-1]]["w"][-1:] not in ".,?!;:" and words[b[0]]["s"] - words[a[-1]]["e"] < .35:
                b.insert(0, a.pop())                                     # no single leftover word
        k = 0
        while k + 1 < len(groups):                                       # the last word of a sentence doesn't stand alone
            a, b = groups[k], groups[k + 1]
            if len(b) == 1 and words[a[-1]]["w"][-1:] not in ".?!" and words[b[0]]["s"] - words[a[-1]]["e"] < .35 and len(" ".join(words[q]["w"] for q in a + b)) <= chars * 1.35:
                groups[k] = a + b; del groups[k + 1]
            k += 1
        k = 0
        while k + 1 < len(groups):                                       # too short to read: join it with the next one
            a, b = groups[k], groups[k + 1]
            if (words[b[0]]["s"] - words[a[0]]["s"] < .42 or words[b[-1]]["e"] - words[b[0]]["s"] < .3) and words[a[-1]]["w"][-1:] not in ".?!" and words[b[0]]["s"] - words[a[-1]]["e"] < .35 \
                    and len(a) + len(b) <= most + 2 and len(" ".join(words[q]["w"] for q in a + b)) <= chars * 1.7:
                groups[k] = a + b; del groups[k + 1]
            else:
                k += 1
        for g in groups:
            c = []
            for k in g:
                t = words[k]["w"]; n = L.norm(t)
                if n in spell:
                    tail = t[len(t.rstrip(".,?!;:")):]; t = spell[n] + tail
                c.append({"w": t.strip("\u201c\u201d\""), "s": words[k]["s"], "e": words[k]["e"], **({"key": True} if n in keys else {})})
            tl["captions"].append({"s": c[0]["s"], "e": round(c[-1]["e"] + .12, 3), "words": c})
        starts = [p["at"] / FPS for n, p in enumerate(pieces) if n and p["item"] != pieces[n - 1]["item"]] + [total / FPS]
        for a, b in zip(tl["captions"], tl["captions"][1:] + [None]):
            if b and b["s"] - a["e"] < .3:
                a["e"] = b["s"]
            a["e"] = min([a["e"]] + [q for q in starts if q > a["s"] + .1])  # never over the next speaker
        cut = tl["hook"]["e"] if h and not h.get("captions_too") else 0
        for c in tl["captions"]:
            if c["s"] < cut < c["e"] and c["e"] - cut < .6:
                cut = tl["hook"]["e"] = c["e"]                           # the first line stays until this caption is over
        tl["captions"] = [{**c, "s": max(c["s"], cut)} for c in tl["captions"] if c["e"] > cut + .25 and (not end or c["s"] < tl["end"]["s"] - .15)]
    people = [who_is(p) for p in pieces] if tl["tags"] else []
    turns = [p["at"] / FPS for p, a, b in zip(pieces[1:], people[1:], people) if a != b] + [tl["end"]["s"] if end else total / FPS]
    for g in tl["tags"]:                                                 # a name belongs to one person: it comes after the first line and goes with them
        gone = min([q for q in turns if q > g["s"] + .05] or [total / FPS]); s = max(g["s"], tl["hook"]["e"] + .1 if h else 0); e = min(max(g["e"], s + 1.5), gone)
        if e - s < 1:
            look(f'The tag "{g["text"]}" ' + ("has no room" if e - s < .4 else f"is on the screen for only {e - s:.1f} s") + ': the first line is still there, or the next person already talks. Let this person talk longer, or end the first line earlier.')
        g["s"], g["e"] = round(s, 3), round(max(s, e), 3)
    tl["tags"] = [g for g in tl["tags"] if g["e"] - g["s"] >= .4]
    tl["words"] = words
    tl["shots"] = [{"s": round(s["f0"] / FPS, 3), "e": round(s["f1"] / FPS, 3), "kind": s["kind"], "clip": s["clip"], "from": round(s.get("in") or 0, 3)} for s in shots]
    return tl


# ---------------------------------------------------------------- 4. the sound

def level(x, sr=SRT):
    n = sr // 20; k = len(x) // n
    if not k:
        return -60
    r = 10 * np.log10((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12); return float(np.mean(np.sort(r)[-max(1, int(k * .6)):]))


def sound(plan, pieces, shots, words, total, out):
    n = total * HOP; voice = np.zeros(n + HOP, np.float32); rest = np.zeros((n + HOP, 2), np.float32); target = -20.0
    groups = {}
    for p in pieces:
        if p["kind"] == "talk":
            groups.setdefault(p["item"], []).append(p)
    for ps in groups.values():
        a0, a1 = ps[0]["in"], ps[-1]["in"] + ps[-1]["frames"] / FPS
        off = min(6. if ps[0].get("clean") else .5, a0)                    # the cleaner needs to hear some of the room around the line
        raw = np.frombuffer(L.ffraw(["-ss", f"{a0 - off:.4f}", "-t", f"{a1 - a0 + 2 * max(off, .5):.3f}", "-i", ps[0]["clip"], "-vn", "-af", "highpass=f=75", "-ac", "1", "-ar", SRT, "-f", "f32le", "-"]), np.float32)
        if ps[0].get("clean"):
            from voice import clean
            raw = clean(raw, ps[0]["clean"], ps[0]["clip"]).astype(np.float32)
        lv = level(raw[int(off * SRT):int((off + a1 - a0) * SRT)]); gain = 10 ** ((np.clip(target - lv, -24, 24) + ps[0].get("db", 0)) / 20)
        for p in ps:
            i = int((p["in"] - a0 + off) * SRT); x = raw[i:i + p["frames"] * HOP].copy() * gain; m = min(240, len(x) // 4)
            if m:
                x[:m] *= np.linspace(0, 1, m); x[-m:] *= np.linspace(1, 0, m)
            voice[p["at"] * HOP:p["at"] * HOP + len(x)] += x
    on = np.zeros(n + HOP, np.float32)
    for w in words:
        on[int(w["s"] * SRT):int(w["e"] * SRT)] = 1
    k = int(.18 * SRT); c = np.cumsum(np.r_[0, on]); soft = np.zeros_like(on); lo = np.clip(np.arange(len(on)) - k, 0, len(on)); hi = np.clip(np.arange(len(on)) + k, 0, len(on)); soft = np.clip((c[hi] - c[lo]) / k, 0, 1).astype(np.float32)

    def stereo(path, start, seconds, speed=1.0):
        t = "" if speed == 1 else ",".join(f"atempo={q}" for q in ([speed] if speed >= .5 else [.5, speed / .5])) + ","
        r = L.ffraw(["-ss", f"{start:.4f}", "-t", f"{seconds * speed:.3f}", "-i", path, "-vn", "-af", f"{t}aresample={SRT}", "-ac", "2", "-ar", SRT, "-f", "f32le", "-"])
        return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
    for s in shots:
        want = s.get("sound", -8 if s.get("own") else None)
        if want is None or s["photo"] or s["kind"] != "action" or not L.probe(s["clip"])["audio"]:
            continue
        x = stereo(s["clip"], s["in"], (s["f1"] - s["f0"]) / FPS, s.get("speed", 1))
        if len(x) < 2000:
            continue
        pk = level(x.mean(1)); x *= 10 ** ((target + want - pk) / 20); m = min(1900, len(x) // 4); x[:m] *= np.linspace(0, 1, m)[:, None]; x[-m:] *= np.linspace(1, 0, m)[:, None]
        i = s["f0"] * HOP; j = min(len(rest), i + len(x)); rest[i:j] += x[:j - i]
    for q in plan.get("effects", []):
        t0 = begin(q, pieces); hit = L.find_phrase(words, q["on"], next((k for k, w in enumerate(words) if w["s"] >= t0 - .02), 0)) if "on" in q else None
        if "on" in q and not hit:
            sys.exit(f'effects: the ad never says "{q["on"]}"')
        t = (words[hit[0]]["s"] if hit else t0 + q["at"]) + q.get("shift", 0); x = stereo(q["file"], 0, 6)
        pk = 20 * np.log10(np.abs(x).max() + 1e-6); x *= 10 ** ((target + 6 + q.get("db", -10) - pk) / 20); i = max(0, int(t * SRT)); j = min(len(rest), i + len(x)); rest[i:j] += x[:j - i]
    mu = plan.get("music")
    if mu:
        x = stereo(mu["file"], mu.get("from", 0), total / FPS + .1)
        if len(x) < n * .98:
            look(f"The music ends after {len(x) / SRT:.0f} s, before the ad does.")
        x = np.pad(x, ((0, max(0, len(rest) - len(x))), (0, 0)))[:len(rest)]; db = mu.get("db", -20); duck = mu.get("duck", 6)
        x *= 10 ** ((target + db - level(x[:n].mean(1))) / 20); x *= (10 ** (duck * (1 - soft) / 20))[:, None]
        m = int(mu.get("out", .8) * SRT); x[n - m:n] *= np.linspace(1, 0, m)[:, None] ** 1.5; x[n:] = 0; rest += x
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SRT), "-ac", "1", "-i", "-", "-af", "acompressor=threshold=-22dB:ratio=2.2:attack=15:release=200:knee=6", "-f", "f32le", "-"], input=voice.tobytes(), capture_output=True)
    even = np.frombuffer(r.stdout, np.float32)                            # loud and quiet words come a little closer to each other
    voice = np.pad(even, (0, max(0, len(voice) - len(even))))[:len(voice)] if not r.returncode else voice
    mix = rest + voice[:, None]; mix = mix[:n]
    tmp = out / "mix.wav"

    def write(y, extra="anull"):
        p = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-f", "f32le", "-ar", str(SRT), "-ac", "2", "-i", "-", "-af", extra, "-c:a", "pcm_s24le", str(tmp)], input=y.astype(np.float32).tobytes(), capture_output=True)
        if p.returncode:
            sys.exit(p.stderr.decode()[-500:])
    from watch_ad import loudness
    write(mix); gain = 0
    for _ in range(3):
        i, _p = loudness(tmp)
        if i in ("?", "-inf"):
            break
        gain += -14 - float(i)
        if abs(-14 - float(i)) < .25 and gain:
            break
        write(mix * 10 ** (gain / 20), "aresample=192000,alimiter=limit=0.76:level=false:latency=1:attack=4:release=60,aresample=48000")
    return tmp


# ---------------------------------------------------------------- 5. all of it together

def merge(plan, name):
    o = plan.get("openings", {}).get(name)
    if o is None:
        sys.exit(f'No opening "{name}". There are: {", ".join(plan.get("openings", {})) or "none"}')
    new = {**plan, **{k: v for k, v in o.items() if k not in ("say", "show", "tags")}}
    for k in ("say", "show", "tags"):
        new[k] = copy.deepcopy(o.get(k, [])) + copy.deepcopy(plan.get(k, []))
    skip = len(o.get("say", []))
    for d in [d for k in ("show", "tags") for d in new[k][len(o.get(k, [])):]] + ([] if "effects" in o else new.get("effects", [])):
        d["_skip"] = skip                                                 # these belong to the first ad, which now starts later
    if skip and plan.get("hook") and "hook" not in o:
        look(f'Opening {name} has no "hook" of its own, so the first line of the first ad stands over the new words.')
    return new


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plan"); ap.add_argument("--opening"); ap.add_argument("--plan", dest="only", action="store_true"); ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    a.plan = Path(a.plan) / "ad.json" if Path(a.plan).is_dir() else Path(a.plan)
    plan = L.by_hand(a.plan); check_plan(plan)
    if a.opening:
        plan = merge(plan, a.opening)
    W, H = map(int, plan.get("size", "1080x1920").split("x"))
    if a.quick:
        W, H = W // 4 * 2, H // 4 * 2
    out = Path(a.plan).parent / ("out" + (f"-{a.opening}" if a.opening else "") + ("-quick" if a.quick else "") + ("-plan" if a.only else "")); out.mkdir(parents=True, exist_ok=True)
    pieces, total = lay_out(plan)
    end = plan.get("end") or {}
    if end.get("hold"):                                                  # the last picture stays a little longer for the end text
        more = round(end["hold"] * FPS); last = pieces[-1]
        clip = end["clip"]
        pieces.append({"kind": "insert", "item": 999, "at": total, "frames": more, "clip": clip, "in": end.get("from", 0), "sound": end.get("sound"), **{k: end[k] for k in ("speed", "x", "zoom", "fit", "light") if k in end}}); total += more
    shots, words, jumps = shots_of(plan, pieces, total)
    tl = timeline(plan, pieces, shots, words, total, W, H)
    if not a.only:
        off_the_face(tl, shots, W, H, plan)
    L.save(out / "timeline.json", tl)
    rows = [f"# {Path(a.plan).parent.name}{' ' + a.opening if a.opening else ''}: {total / FPS:.1f} seconds, {len(words)} words", "", "| from | to | what | clip | second in the clip | words |", "|---|---|---|---|---|---|"]
    for s in shots:
        t = " ".join(w["w"] for w in words if s["f0"] / FPS - .05 <= w["s"] < s["f1"] / FPS - .05)
        rows.append(f"| {s['f0'] / FPS:.2f} | {s['f1'] / FPS:.2f} | {'talks' if s['kind'] == 'talk' else 'action'} | {s['clip']} | {(s.get('in') or 0):.2f} | {t} |")
    act = sum(s["f1"] - s["f0"] for s in shots if s["kind"] == "action") / total; long = max((s["f1"] - s["f0"]) / FPS for s in shots)
    rows += ["", f"Action on the screen {act:.0%} of the time. {len(shots)} shots, the longest stays {long:.1f} s. First word at {words[0]['s']:.2f} s." if words else "Nobody talks."]
    if jumps:
        rows.append(f"Cuts inside the talking that you can see: {', '.join(f'{j:.1f}' for j in jumps)} s. The builder changes the framing there. Covering them with a clip is better.")
    (out / "shots.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    print("\n".join(rows if a.only else rows[0:1] + rows[-2 if jumps else -1:]))
    if not a.only:
        mix = sound(plan, pieces, shots, words, total, out); g = Graphics(tl)

        def writer(path):
            return subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", str(mix), "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                                     "-c:v", "libx264", "-preset", "veryfast" if a.quick else "medium", "-crf", "17", "-threads", "4", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
        outs = [writer(out / "base.mp4"), writer(out / "ad.mp4")]
        f = 0
        for n, s in enumerate(shots, 1):
            print(f"\rshot {n} of {len(shots)}", end="", flush=True)
            for pic in frames_of(s, W, H, plan):
                outs[0].stdin.write(pic.tobytes()); outs[1].stdin.write(g.draw(pic, f / FPS).tobytes()); f += 1
        for p in outs:
            p.stdin.close(); p.wait()
        mix.unlink(missing_ok=True); print()
        if f != total or any(p.returncode for p in outs):
            sys.exit(f"Something went wrong: {f} of {total} pictures were written.")
        print(f"Done: {(out / 'ad.mp4').as_posix()}")
    for t in LOOK:
        print("LOOK:", t)


if __name__ == "__main__":
    main()
