"""Downloads the chosen car photos (see _tools/photos-chosen.json) at 1920 px (runs on GitHub Actions).

photos-chosen.json maps each car to the number of its photo on the contact sheet in
_tools/photo-candidates/<slug>.jpg. Output per car: images/cars/<slug>/main.jpg (the untouched
photo, nothing cropped) and main.json (file page, author, licence for the credit line).
Cars not listed keep their earlier photo.
"""
import io, json, os, time, urllib.error, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "euroecars-image-tool/1.0 (static site build)"


def fetch(url):
    for wait in (2, 5, 15, 30, 60):
        time.sleep(1)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as ex:
            if ex.code != 429:
                raise
            time.sleep(wait)
    raise RuntimeError("still rate limited: " + url)


def main():
    chosen = json.load(open(os.path.join(ROOT, "_tools", "photos-chosen.json")))
    for slug, n in chosen.items():
        folder = os.path.join(ROOT, "images", "cars", slug)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "main.jpg")
        meta = os.path.join(folder, "main.json")
        cands = json.load(open(os.path.join(ROOT, "_tools", "photo-candidates", f"{slug}.json")))
        c = next(x for x in cands if x["n"] == n)
        if os.path.exists(path) and os.path.exists(meta) and json.load(open(meta)).get("page") == c["page"]:
            continue
        print("downloading", slug, c["title"], flush=True)
        im = Image.open(io.BytesIO(fetch(c["src"]))).convert("RGB")
        im.save(path, "JPEG", quality=88, optimize=True, progressive=True)
        json.dump({"page": c["page"], "author": c["author"], "license": c["license"], "w": im.width, "h": im.height},
                  open(meta, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
