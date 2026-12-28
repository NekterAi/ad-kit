"""beats.py: finds the beat and the big hits of a piece of music, so a clip can change right on them.

    python tools/beats.py music/track.mp3              the first minute
    python tools/beats.py music/track.mp3 --from 34    from second 34 on, with times counted from there (use the same "from" in the plan)
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from scipy.signal import find_peaks, stft
import lib as L

SR, HOP = 16000, 160                                                      # 100 steps a second


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("music"); ap.add_argument("--from", dest="start", type=float, default=0); ap.add_argument("--seconds", type=float, default=60); a = ap.parse_args()
    x = L.wav(a.music, a.start, a.seconds, SR); S = np.log1p(200 * abs(stft(x, SR, "hann", 1024, 1024 - HOP)[2]))
    rise = np.maximum(np.diff(S, axis=1, prepend=S[:, :1]), 0).sum(0); rise = np.maximum(rise - uniform_filter1d(rise, 60), 0); rise /= rise.max() + 1e-9
    r = gaussian_filter1d(rise, 1.2); c = np.correlate(r - r.mean(), r - r.mean(), "full")[len(r) - 1:]
    lag = np.arange(30, 101); score = [(c[k] + .5 * c[min(2 * k, len(c) - 1)]) * np.exp(-.5 * (np.log2(60 / (k / 100) / 115) / .9) ** 2) for k in lag]; k = int(lag[int(np.argmax(score))])
    best = None
    for p in np.arange(k - .6, k + .6, .02):                              # tempo and start together: the grid that catches the most
        n = int((len(r) - 1) / p)
        for s in np.arange(0, p, 1.0):
            i = np.round(s + p * np.arange(n)).astype(int); i = i[i < len(r)]; v = r[i].mean()
            if best is None or v > best[0]:
                best = (v, p, s)
    _, p, s = best; beats = s + p * np.arange(int((len(r) - s) / p)); clear = best[0] / (r.mean() + 1e-9)
    print(f"{6000 / p:.1f} beats a minute, one every {p / 100:.3f} s" + ("" if clear > 2 else ". The beat isn't clear, trust the hits more than the grid."))
    print("beats:", " ".join(f"{b / 100:.2f}" for b in beats))
    m = np.sqrt(uniform_filter1d(x ** 2, SR // 4))[::HOP][:len(r)]; jump = r[:len(m)] * (.4 + np.clip(m / (np.percentile(m, 90) + 1e-9), 0, 1.4))
    q, _ = find_peaks(jump, distance=70); q = sorted(sorted(q, key=lambda i: -jump[i])[:12]); print("big hits:", " ".join(f"{i / 100:.2f}" for i in q))
    loud = np.array([20 * np.log10(np.sqrt((x[i * SR:(i + 2) * SR] ** 2).mean()) + 1e-6) for i in range(0, max(1, int(len(x) / SR) - 1), 2)])
    print("loudness, every 2 seconds:", " ".join(f"{v:.0f}" for v in loud), "(the place where it jumps up is where the best clip belongs)")


if __name__ == "__main__":
    main()
