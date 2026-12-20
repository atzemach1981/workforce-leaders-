#!/usr/bin/env python3
"""Put every honoree on the soft pastel studio background (scripts/bg-soft.jpg).

Run AFTER scripts/build_from_final.py (which writes the plain photos to assets/people/):

  python3 scripts/stylize_photos.py

1. macOS Vision (scripts/cutout.swift, no network, no model download) cuts the person out of each photo.
2. The cut-out is placed on scripts/bg-soft.jpg (stretched to 800x1000).
3. assets/people/<id>.jpg is overwritten with the 800x1000 result. If Vision finds no person the plain photo is kept.
Needs: macOS with swiftc, Pillow, numpy.
"""
import hashlib, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PEOPLE = os.path.join(ROOT, "assets", "people")
W, H = 800, 1000


def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def lerp(a, b, t): return a + (b - a) * t


def radial(c_in, c_out, cx=.62, cy=.5, r=.75):
    y, x = np.mgrid[0:H, 0:W]
    t = np.clip(np.sqrt((x / W - cx) ** 2 + (y / H - cy) ** 2) / r, 0, 1)[..., None]
    return lerp(hexc(c_in), hexc(c_out), t)


def linear(stops, ax=1.0, ay=.35):
    y, x = np.mgrid[0:H, 0:W]
    t = np.clip((x / W * ax + y / H * ay) / (ax + ay), 0, 1)[..., None]
    out = np.zeros((H, W, 3))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        k = np.clip((t - t0) / (t1 - t0), 0, 1)
        out = np.where((t >= t0) & (t <= t1), lerp(hexc(c0), hexc(c1), k), out)
    return out


BGS = [Image.fromarray(b.astype("uint8")) for b in (
    radial("#b45cf5", "#4b22d6"),
    linear([(0, "#f4745a"), (.5, "#d9458f"), (1, "#7a3de6")], 1, .4),
    linear([(0, "#f2733c"), (1, "#e23d4f")], 1, .3),
)]


SOFT = Image.open(os.path.join(ROOT, 'scripts', 'bg-soft.jpg')).convert('RGB').resize((W, H), Image.LANCZOS)


def main():
    tmp = tempfile.mkdtemp(prefix="gwl-")
    src, cut, exe = os.path.join(tmp, "src"), os.path.join(tmp, "cut"), os.path.join(tmp, "cutout")
    os.makedirs(src); os.makedirs(cut)
    ids = [f[:-4] for f in os.listdir(PEOPLE) if f.endswith(".jpg")]
    for i in ids: os.symlink(os.path.join(PEOPLE, i + ".jpg"), os.path.join(src, i + ".jpg"))
    subprocess.run(["swiftc", "-O", os.path.join(ROOT, "scripts", "cutout.swift"), "-o", exe], check=True)
    print(subprocess.run([exe, src, cut], capture_output=True, text=True).stdout.strip())
    done = 0
    for i in sorted(ids):
        cp = os.path.join(cut, i + ".png")
        if not os.path.exists(cp): continue
        p = Image.open(cp).convert("RGBA")
        bb = p.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        bw = bb[2] - bb[0] if bb else 0; bh = bb[3] - bb[1] if bb else 0
        if bb and (bw < 0.62 * p.width or bh > 1.5 * bw):   # small / full-body subject: re-frame on head and torso
            if bh > (1.15 if bw < 0.62 * p.width else 1.5) * bw: ch = 0.5 * bh; cw = ch * W / H
            else: cw = bw * 1.5; ch = cw * H / W
            cx = (bb[0] + bb[2]) / 2; top = bb[1] - 0.08 * ch
            box = (round(cx - cw / 2), round(top), round(cx + cw / 2), round(top + ch))
            canvas = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), (0, 0, 0, 0))
            canvas.paste(p, (-box[0], -box[1])); p = canvas
        s = max(W / p.width, H / p.height); p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        bg = SOFT.copy()
        y = 0 if p.height > H else H - p.height   # tall photo: keep the head; short photo: sit on the bottom edge
        bg.paste(p, ((W - p.width) // 2, y), p)
        bg.save(os.path.join(PEOPLE, i + ".jpg"), quality=88); done += 1
    print("styled", done, "of", len(ids))


if __name__ == "__main__":
    main()
