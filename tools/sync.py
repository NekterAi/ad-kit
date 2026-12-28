"""sync.py: puts the good sound of a separate microphone or recorder under a film.

    python tools/sync.py talk/interview.mov sound/mic1.wav            writes talk/interview-mic.mov
    python tools/sync.py talk/interview.mov sound/mic1.wav --look     only says where they fit together

It compares the camera's own sound with the recorder's. Both have to have run at the same time, a clap at the start helps but isn't needed.
The picture isn't touched. Over a long recording two devices drift apart a little; the tool measures that and stretches the sound to fit.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.signal import fftconvolve
import lib as L

SR = 16000


def edges(x):
    """How the loudness rises and falls, 200 times a second: the same in both recordings, however different they sound."""
    t, db = L.envelope(x); d = np.maximum(np.diff(db), 0); return (d - d.mean()) / (d.std() + 1e-9)


def fit(a, b):
    """Where b sits in a (in steps), and how clearly: the best match against the second best somewhere else."""
    c = fftconvolve(a, b[::-1]); k = int(np.argmax(c)); best = c[k]; d = c.copy(); d[max(0, k - 60):k + 60] = -1e9
    return k - len(b) + 1, best / max(d.max(), 1e-9)


def fine(cam, mic, off, at, span=4.0):
    """The same to a thousandth of a second, around second `at` of the camera's sound."""
    a = cam[int((at - .05) * SR):int((at + span + .05) * SR)]; i = int((at - off) * SR); b = mic[max(0, i):i + int(span * SR)]
    if i < 0 or len(b) < span * SR * .9 or len(a) < len(b) or np.abs(b).max() < 1e-4:
        return None
    h = lambda x: np.diff(x, prepend=x[0]); c = np.abs(fftconvolve(h(a), h(b)[::-1], "valid")); k = int(np.argmax(c))
    return at - .05 + k / SR - i / SR, c[k] / (np.median(c) + 1e-12)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film"); ap.add_argument("sound"); ap.add_argument("--look", action="store_true"); a = ap.parse_args()
    cam, mic = L.wav(a.film), L.wav(a.sound); step, clear = fit(edges(cam), edges(mic)); off = step * .005
    print(f"The recorder starts {abs(off):.2f} s {'after' if off >= 0 else 'before'} the camera. The match is {clear:.1f} times better than any other place.")
    if clear < 1.35:
        sys.exit("That's not clear enough. Did both really run at the same time? Try a shorter piece with talking in it.")
    lo, hi = max(0, off) + 1, min(len(cam) / SR, off + len(mic) / SR) - 6
    pts = [(t, *r) for t in np.linspace(lo, max(lo, hi), 12) if (r := fine(cam, mic, off, t))]
    good = [(t, o) for t, o, q in pts if q > 12 and abs(o - off) < .05 + .0002 * len(cam) / SR]; speed = 1.0
    if len(good) >= 4 and hi - lo > 120:
        t, o = np.array(good).T; m, c = np.polyfit(t, o, 1); keep = abs(o - (m * t + c)) < .004
        if keep.sum() >= 4:
            m, c = np.polyfit(t[keep], o[keep], 1); speed = 1 - m; off = c / (1 - m)
    elif good:
        off = float(np.median([o for _, o in good]))
    print(f"Exact start {off:+.3f} s." + (f" The two clocks drift {abs(speed - 1) * 3600:.2f} s an hour, that gets corrected." if abs(speed - 1) > 1e-6 else ""))
    if a.look:
        return
    film = Path(a.film); out = film.with_name(film.stem + "-mic" + film.suffix); secs = L.probe(a.film)["seconds"]
    place = f"atrim=start={-off:.4f},asetpts=PTS-STARTPTS" if off < 0 else f"adelay={round(off * 48000)}S:all=1"
    tempo = f",asetrate={48000 * speed:.4f},aresample=48000" if abs(speed - 1) > 1e-6 else ""
    codec = ["-c:a", "pcm_s16le"] if film.suffix.lower() == ".mov" else ["-c:a", "aac", "-b:a", "256k"]
    L.ff(["-y", "-i", film, "-i", a.sound, "-filter_complex", f"[1:a]aresample=48000{tempo},{place},apad[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", *codec, "-t", f"{secs:.3f}", out])
    print("wrote", out)


if __name__ == "__main__":
    main()
