#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["opencv-python-headless", "pillow", "pillow-heif", "numpy"]
# ///
"""Local, non-generative photo crop and retouch. Never overwrites a file.

  touchup.py preview SRC OUT.jpg [--max 1600]
  touchup.py crop    SRC OUT.png --box X Y W H   (pixels of the upright SRC)
  touchup.py zoom    SRC OUT.jpg --box X Y W H   (prints the scale for a recipe)
  touchup.py retouch SRC OUT --recipe recipe.json
  touchup.py compare BEFORE AFTER OUT.jpg --box X Y W H

Metadata (GPS included) is dropped on save; the color profile is kept.
"""
import argparse, json, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps
from pillow_heif import register_heif_opener

register_heif_opener()
VIEW = 1200  # longest side of zooms; larger images get rescaled when an agent views them


def load(path):
    im = Image.open(path)
    icc = im.info.get("icc_profile")
    return ImageOps.exif_transpose(im).convert("RGB"), icc


def save(im, path, icc):
    path = Path(path).expanduser()
    if path.exists():
        sys.exit(f"refusing to overwrite {path}")
    im.info.clear()
    kw = {"icc_profile": icc} if icc else {}
    if path.suffix.lower() in (".jpg", ".jpeg"):
        kw |= {"quality": 96, "subsampling": 0}
    im.save(path, **kw)
    print(f"{path}  {im.width}x{im.height}")


def cut(im, box):
    x, y, w, h = box
    if x < 0 or y < 0 or w < 1 or h < 1 or x + w > im.width or y + h > im.height:
        sys.exit(f"box {box} is outside the {im.width}x{im.height} image")
    return im.crop((x, y, x + w, y + h))


def oval(shape, cx, cy, rx, ry, angle, feather):
    m = np.zeros(shape[:2], np.float32)
    cv2.ellipse(m, (round(cx), round(cy)), (round(rx), round(ry)), angle, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), max(feather, 0.5))[..., None]


def retouch(img, recipe):
    X, Y, W, H = recipe["box"]
    s = recipe["scale"]  # zoom pixels per image pixel; recipe values are zoom pixels
    f = np.array(img).astype(np.float32)
    g = f[Y:Y + H, X:X + W].copy()
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    mx, my = xx.copy(), yy.copy()
    ops = recipe["ops"]
    known = {"push", "soften", "shade"}
    for o in ops:
        if o["op"] not in known:
            sys.exit(f"unknown op {o['op']!r}; use one of {sorted(known)}")
    for o in ops:  # all pushes become one warp, so pixels are resampled once
        if o["op"] == "push":
            d = ((xx - o["x"] / s) ** 2 + (yy - o["y"] / s) ** 2) / (o["r"] / s) ** 2
            w = np.clip(1 - d, 0, 1) ** 2
            mx -= w * o["dx"] / s
            my -= w * o["dy"] / s
    if any(o["op"] == "push" for o in ops):
        g = cv2.remap(g, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    for o in ops:
        if o["op"] == "push":
            continue
        m = oval(g.shape, o["x"] / s, o["y"] / s, o["rx"] / s, o["ry"] / s,
                 o.get("angle", 0), o.get("feather", 14) / s)
        a = o.get("amount", 0.6)
        if o["op"] == "soften":  # blur the fold, put fine grain back
            low = cv2.GaussianBlur(g, (0, 0), o.get("blur", 16) / s)
            grain = g - cv2.GaussianBlur(g, (0, 0), 1.2)
            g = g * (1 - m * a) + (low + grain) * m * a
        else:  # shade: multiply by tone, only where brighter than threshold
            t = o.get("threshold", 70)
            bright = np.clip((g.mean(2, keepdims=True) - t) / 60, 0, 1)
            k = m * a * bright
            g = g * (1 - k) + g * np.array(o["tone"], np.float32) * k
    f[Y:Y + H, X:X + W] = g
    return Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = p.add_subparsers(dest="cmd", required=True)
for name in ("preview", "crop", "zoom", "retouch", "compare"):
    q = sub.add_parser(name)
    q.add_argument("src")
    if name == "compare":
        q.add_argument("after")
    q.add_argument("out")
    if name in ("crop", "zoom", "compare"):
        q.add_argument("--box", nargs=4, type=int, required=True)
    if name == "preview":
        q.add_argument("--max", type=int, default=1600)
    if name == "retouch":
        q.add_argument("--recipe", required=True)
a = p.parse_args()
im, icc = load(a.src)
if a.cmd == "preview":
    full = im.size
    im.thumbnail((a.max, a.max))
    print(f"full size {full[0]}x{full[1]}; multiply preview coordinates by {full[0] / im.width:.4f}")
elif a.cmd == "crop":
    im = cut(im, a.box)
elif a.cmd == "zoom":
    im = cut(im, a.box)
    s = VIEW / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    print(json.dumps({"box": a.box, "scale": round(s, 4)}))
elif a.cmd == "retouch":
    recipe = json.loads(Path(a.recipe).read_text())
    cut(im, recipe["box"])
    im = retouch(im, recipe)
else:
    parts = [cut(im, a.box), cut(load(a.after)[0], a.box)]
    s = min(VIEW / parts[0].height, 900 / parts[0].width)
    parts = [q.resize((round(q.width * s), round(q.height * s)), Image.LANCZOS) for q in parts]
    im = Image.new("RGB", (parts[0].width * 2, parts[0].height))
    im.paste(parts[0], (0, 0))
    im.paste(parts[1], (parts[0].width, 0))
save(im, a.out, icc)
