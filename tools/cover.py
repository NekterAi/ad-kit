"""cover.py: finds a good still for the ad's preview picture.

    python tools/cover.py ads/two-days/out/base.mp4                 writes cover-choices.jpg: 18 sharp pictures with their time
    python tools/cover.py ads/two-days/out/base.mp4 --at 7.40       writes cover.jpg, that picture in full size

Take base.mp4, it has no captions on it. Open eyes, a clear expression or the action at its peak, room for the headline.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import cv2
import lib as L
from clips import strip, join

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("video"); ap.add_argument("--at", type=float)
a = ap.parse_args()
v = Path(a.video); L.there(v, "cover.py"); info = L.probe(v)
if a.at is not None:
    if not 0 <= a.at < info["seconds"]:
        sys.exit(f"The ad is only {info['seconds']:.1f} s long.")
    out = v.with_name("cover.jpg"); L.ff(["-y", "-ss", f"{a.at:.3f}", "-i", v, "-frames:v", "1", "-q:v", "2", out]); print("wrote", out); sys.exit()
W = 270; H = round(info["h"] / info["w"] * W / 2) * 2
raw = np.frombuffer(L.ffraw(["-i", v, "-vf", f"fps=6,scale={W}:{H},format=gray", "-f", "rawvideo", "-"]), np.uint8)
pics = raw[:len(raw) // (W * H) * W * H].reshape(-1, H, W)
sharp = np.array([cv2.Laplacian(p, cv2.CV_32F).var() for p in pics]); times = []
for part in np.array_split(np.arange(len(pics)), min(18, len(pics))):
    times.append((part[np.argmax(sharp[part])] + .5) / 6)
out = v.with_name("cover-choices.jpg"); join(strip(v, times, 420, info), 9).save(out, quality=88); print("wrote", out)
