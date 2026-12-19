"""Downloads the chosen driver photos (_tools/drivers-chosen.json: slug -> number on the contact sheet).
Output: images/drivers/<slug>.jpg (1000 px wide max, not cropped) and <slug>.json (credit). Runs on GitHub Actions."""
import io, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from find_photos import fetch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    path = os.path.join(ROOT, "_tools", "drivers-chosen.json")
    if not os.path.exists(path):
        return
    out = os.path.join(ROOT, "images", "drivers")
    os.makedirs(out, exist_ok=True)
    for slug, n in json.load(open(path)).items():
        cands = json.load(open(os.path.join(ROOT, "_tools", "driver-candidates", f"{slug}.json")))
        c = next(x for x in cands if x["n"] == n)
        meta = os.path.join(out, f"{slug}.json")
        if os.path.exists(meta) and json.load(open(meta)).get("page") == c["page"]:
            continue
        im = Image.open(io.BytesIO(fetch(c["src"]))).convert("RGB")
        im.save(os.path.join(out, f"{slug}.jpg"), "JPEG", quality=88, optimize=True, progressive=True)
        json.dump({"page": c["page"], "author": c["author"], "license": c["license"], "w": im.width, "h": im.height},
                  open(meta, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
