"""Turns one photo of each car into a 3D model for the 360° viewer (runs on GitHub Actions).

Uses TripoSR (MIT licence, by Stability AI and Tripo AI), which guesses a full 3D shape from a
single picture. Input: the cut-out front three-quarter view of each car (hood on the left).
Output: models/<slug>.glb (shown by the 3D viewer on the car page) and a strip of preview
renders in _tools/3d-preview/<slug>.jpg so a person can check the result.

    python _tools/make3d.py [slug ...]     # no slugs = every car without a model yet
"""
import json
import os
import sys

import numpy as np
import torch
from PIL import Image, ImageOps

sys.path.insert(0, os.environ.get("TRIPOSR_DIR", "TripoSR"))
from tsr.system import TSR  # noqa: E402
from tsr.utils import resize_foreground  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from upright import upright  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = int(os.environ.get("MC_RESOLUTION", "320"))


def pick_photo(slug, photos):
    """The first angled (not straight-on) view in turning order: usually the front three-quarter."""
    shots = [(p.get("order", 99), n, p) for n, p in enumerate(photos, 1) if not p.get("skip")]
    shots.sort()
    for _, n, p in shots:
        if not p.get("straight"):
            return n, p
    return shots[0][1], shots[0][2]


def main():
    with open(os.path.join(ROOT, "_tools", "turntable.json"), encoding="utf-8") as f:
        table = json.load(f)
    wanted = sys.argv[1:] or [s for s in table if not os.path.exists(os.path.join(ROOT, "models", f"{s}.glb"))]
    if not wanted:
        print("Every car already has a 3D model.")
        return
    torch.set_num_threads(os.cpu_count() or 2)
    model = TSR.from_pretrained("stabilityai/TripoSR", config_name="config.yaml", weight_name="model.ckpt")
    model.renderer.set_chunk_size(8192)
    os.makedirs(os.path.join(ROOT, "models"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "_tools", "3d-preview"), exist_ok=True)
    for slug in wanted:
        n, p = pick_photo(slug, table[slug])
        img = Image.open(os.path.join(ROOT, "images", "cars", slug, f"{n}.webp")).convert("RGBA")
        if p.get("flip"):
            img = ImageOps.mirror(img)
        img = resize_foreground(img, 0.85)
        a = np.asarray(img).astype(np.float32) / 255.0
        rgb = a[:, :, :3] * a[:, :, 3:4] + (1 - a[:, :, 3:4]) * 0.5
        img = Image.fromarray((rgb * 255).astype(np.uint8))
        print(f"{slug}: photo {n}", flush=True)
        with torch.no_grad():
            codes = model([img], device="cpu")
            views = model.render(codes, n_views=8, height=256, width=256, return_type="pil")[0]
        strip = Image.new("RGB", (256 * 8, 256), "white")
        for i, v in enumerate(views):
            strip.paste(v, (256 * i, 0))
        strip.save(os.path.join(ROOT, "_tools", "3d-preview", f"{slug}.jpg"), quality=85)
        mesh = upright(model.extract_mesh(codes, True, resolution=RES)[0])
        mesh.export(os.path.join(ROOT, "models", f"{slug}.glb"))
        print(f"{slug}: saved, {len(mesh.faces)} faces", flush=True)


if __name__ == "__main__":
    main()
