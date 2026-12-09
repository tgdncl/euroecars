#!/usr/bin/env python3
"""Cuts each car out of its photos for the drag-to-rotate viewer (runs on GitHub Actions).

Reads _tools/turntable.json ({car slug: [photo, ...]}) and writes
images/cars/<slug>/<n>.webp: the car alone on a transparent background,
all scaled and placed the same way so the turntable looks steady.
It also saves each original photo, untouched, as images/cars/<slug>/<n>-photo.jpg
(used on the site since the person chose real photos over cut-outs).
Photos that already have a cut-out or a saved original are skipped.
"""
import io, json, os, urllib.request
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from rembg import new_session, remove

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1600, 900          # every cut-out has this size
CAR_W, CAR_H = 0.86, 0.78  # the car fills at most this much of it
UA = "euroecars-image-tool/1.0 (static site build)"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=90) as r:
        return Image.open(io.BytesIO(r.read())).convert("RGB")


def cut(img, session):
    rgba = remove(img, session=session)
    alpha = np.array(rgba.split()[-1])
    solid = alpha > 128
    lab, n = ndimage.label(solid)
    if n > 1:  # keep only the biggest object: the car
        sizes = ndimage.sum(solid, lab, range(1, n + 1))
        keep = ndimage.binary_dilation(lab == (int(np.argmax(sizes)) + 1), iterations=3)
        alpha = np.where(keep, alpha, 0).astype("uint8")
    rgba.putalpha(Image.fromarray(alpha))
    return rgba.crop(rgba.getbbox())


def place(car):
    s = min(W * CAR_W / car.width, H * CAR_H / car.height)
    car = car.resize((round(car.width * s), round(car.height * s)), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.paste(car, ((W - car.width) // 2, int(H * 0.90) - car.height), car)  # wheels on one floor line
    return out


def main():
    data = json.load(open(os.path.join(ROOT, "_tools", "turntable.json")))
    session = new_session(os.environ.get("MODEL", "birefnet-general"))
    for slug, photos in data.items():
        folder = os.path.join(ROOT, "images", "cars", slug)
        os.makedirs(folder, exist_ok=True)
        for n, p in enumerate(photos, 1):
            photo = os.path.join(folder, f"{n}-photo.jpg")
            if not os.path.exists(photo) and not p.get("skip"):
                print("saving original", slug, n, flush=True)
                fetch(p["src"]).save(photo, "JPEG", quality=88, optimize=True, progressive=True)
            path = os.path.join(folder, f"{n}.webp")
            if os.path.exists(path):
                continue
            print("cutting out", slug, n, flush=True)
            place(cut(fetch(p["src"]), session)).save(path, "WEBP", quality=90, method=6)


if __name__ == "__main__":
    main()
