"""voice.py: takes the room, the hum and the hiss out of a voice and gives it the tone of a close microphone.

    python tools/voice.py talk/desk.mov                 writes work/voice/desk-before.wav and desk-after.wav, 20 seconds each, to compare
    python tools/voice.py talk/desk.mov --from 95 --strength .6

In a plan you switch it on for a line:  {"clip": "talk/desk.mov", "text": "...", "clean": true}   or a number from .3 (light) to 1 (full).

Every sound in the result was in the recording. Nothing is made up, no other voice, no shift in time. It helps with an empty room, a hall,
a fan or traffic far away. It can't save a voice that is under an engine, wind on the microphone, or two people talking at once:
use another take, or the sound of the scene without words.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from scipy.ndimage import gaussian_filter1d, uniform_filter1d
from scipy.signal import fftconvolve, firwin2, istft, stft, welch
from scipy.special import exp1
import lib as L

SR, WIN, HOP = 48000, 1536, 384
EDGES = [(45, 80), (80, 160), (160, 300), (300, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 12000), (12000, 18000)]
CENTER = [60, 110, 220, 390, 700, 1400, 2800, 5600, 9800, 14500]
WANT = np.array([-14, -1.5, -1, -1.5, 0, -4, -5, -7.5, -14.5, -25.])          # a voice close to a good microphone, dB against 500 to 1000 Hz
_tone = {}


def echo_out(X, taps=26, delay=3, rounds=3):
    """The part of the sound that can be foretold from what was said 24 to 230 thousandths of a second earlier is the room (weighted prediction error)."""
    Y, (F, T) = X.copy(), X.shape
    for f in range(2, F):
        x = X[f]; past = np.stack([np.concatenate((np.zeros(delay + k, complex), x[:T - delay - k])) for k in range(taps)]); y = x
        for _ in range(rounds):
            p = uniform_filter1d(abs(y) ** 2, 3); p = np.maximum(p, 1e-3 * p.mean() + 1e-14)
            W = past / p; R = W @ past.conj().T; R += np.eye(taps) * (np.trace(R).real / taps * 1e-4 + 1e-12)
            y = x - np.linalg.solve(R, W @ x.conj()).conj() @ past
        Y[f] = y
    return Y


def noise_out(X, k):
    """Steady noise and the last bit of echo step back, the voice keeps its shape."""
    P = abs(X) ** 2; e = 10 * np.log10(P[8:120].sum(0) + 1e-14)
    noise = uniform_filter1d(np.median(P[:, e <= np.percentile(e, 9)], 1), 5) / np.log(2)
    d = 6; tail = np.zeros_like(P); tail[:, d:] = np.exp(-2 * 6.9 / .45 * d * HOP / SR) * uniform_filter1d(P, 3, axis=1)[:, :-d]
    G = np.ones_like(P); g = np.ones(len(P)); post = np.ones(len(P)); low = 10 ** ((-6 - 10 * k) / 20)
    for t in range(P.shape[1]):
        before = g ** 2 * post; post = np.clip(P[:, t] / (noise * 1.25 + .55 * k * tail[:, t] + 1e-20), 1e-3, 1e3)
        prior = np.maximum(.94 * before + .06 * np.maximum(post - 1, 0), 10 ** -2.2); v = np.clip(prior / (1 + prior) * post, 1e-4, 500)
        g = np.clip(prior / (1 + prior) * np.exp(.5 * exp1(v)), 0, 1); G[:, t] = np.maximum(g, low)
    return X * gaussian_filter1d(G, .8, axis=0)


def tone(x, k, name=None):
    """One equalizer curve for each clip, so all its lines sound alike."""
    if name not in _tone or name is None:
        m = int(.02 * SR); q = x[:len(x) // m * m].reshape(-1, m); e = 10 * np.log10((q ** 2).mean(1) + 1e-12)
        f, P = welch(q[e > np.percentile(e, 85) - 12].ravel(), SR, nperseg=4096); have = np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() + 1e-20) for a, b in EDGES])
        g = np.clip(WANT - (have - have[4]), -7, 8) * k; g[0] = min(g[0], 0); g[1] = min(g[1], 3); _tone[name] = g
    freq = np.linspace(0, SR / 2, 2049); db = np.interp(np.log(np.maximum(freq, 20)), np.log(CENTER), _tone[name]); db[freq < 62] = -40
    return fftconvolve(x, firwin2(4097, freq / (SR / 2), 10 ** (db / 20)))[2048:2048 + len(x)]


def clean(x, strength=1., name=None):
    """x: mono, 48000 a second, best 10 seconds or more with a few pauses in it. Same length and same timing back."""
    k = 1. if strength is True else float(strength); x = np.asarray(x, float)
    if len(x) < SR or np.abs(x).max() < 1e-5:
        return x
    X = stft(x, SR, "hann", WIN, WIN - HOP)[2]
    y = istft(noise_out(echo_out(X), k), SR, "hann", WIN, WIN - HOP)[1]; y = np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
    return tone(y, k, name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip"); ap.add_argument("--from", dest="start", type=float, default=0); ap.add_argument("--strength", type=float, default=1.)
    a = ap.parse_args(); out = Path("work/voice"); out.mkdir(parents=True, exist_ok=True)
    L.there(a.clip, "voice.py"); x = L.wav(a.clip, a.start, 20, SR); y = clean(x, a.strength)
    if len(x) < SR:
        sys.exit(f"{a.clip} has no sound from second {a.start:g} on.")
    for name, q in (("before", x), ("after", y)):
        p = out / f"{Path(a.clip).stem}-{name}.wav"; raw = p.with_suffix(".f32"); q.astype(np.float32).tofile(raw)
        L.ff(["-y", "-f", "f32le", "-ar", SR, "-ac", "1", "-i", raw, "-af", "loudnorm=I=-16:TP=-1.5", "-ar", SR, p]); raw.unlink(); print("wrote", p)
    print("Both are equally loud, so you compare the sound and not the volume. Let a person listen: does it still sound like them, no metal, no water?")


if __name__ == "__main__":
    main()
