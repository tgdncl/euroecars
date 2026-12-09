"""Stands a TripoSR car model upright for the web viewer: wheels on the floor, nose pointing +X.

TripoSR models come out Z-up and turned the way the car sat in the photo. All our input photos
are front three-quarter views with the hood on the left, so the nose always points roughly
along FRONT (found by checking the first model by eye).

    python3 _tools/upright.py models/<slug>.glb [...]
"""
import sys

import numpy as np
import trimesh

FRONT = np.array([-1.0, 1.0])   # rough nose direction (x, y) in TripoSR space for hood-left photos


def biggest_piece(mesh):
    """Drops small floating bits the 3D tool sometimes leaves around the car."""
    parts = mesh.split(only_watertight=False, repair=False)
    if len(parts) < 2:
        return mesh
    big = max(len(m.faces) for m in parts)
    keep = [m for m in parts if len(m.faces) >= 0.03 * big]   # keeps wings and mirrors, drops specks
    return trimesh.util.concatenate(keep)


def upright(mesh):
    mesh = biggest_piece(mesh)
    v = mesh.vertices.copy()
    xy = v[:, :2] - v[:, :2].mean(0)
    w, vecs = np.linalg.eigh(np.cov(xy.T))
    a = vecs[:, np.argmax(w)]                      # long axis of the car seen from above
    if a @ FRONT < 0:
        a = -a
    ang = np.arctan2(a[1], a[0])
    c, s = np.cos(-ang), np.sin(-ang)
    x = c * xy[:, 0] - s * xy[:, 1]                # along the car (nose = +x)
    y = s * xy[:, 0] + c * xy[:, 1]                # across the car
    z = v[:, 2] - v[:, 2].min()                    # up, wheels at 0
    # glTF is Y-up: (x, up, -across)
    out = np.stack([x, z, -y], 1)
    out[:, 0] -= (out[:, 0].max() + out[:, 0].min()) / 2
    out[:, 2] -= (out[:, 2].max() + out[:, 2].min()) / 2
    out /= np.ptp(out[:, 0])                       # car length = 1
    mesh.vertices = out
    return mesh


if __name__ == "__main__":
    for path in sys.argv[1:]:
        m = upright(trimesh.load(path, force="mesh"))
        m.export(path)
        print(path, "extents", np.round(m.extents, 3))
