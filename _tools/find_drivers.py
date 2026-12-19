"""Finds candidate photos of the F1 drivers on Wikimedia Commons and makes numbered contact sheets.

Runs on GitHub Actions (the build computer can't reach Wikimedia). Output per driver:
  _tools/driver-candidates/<slug>.jpg / .json
"""
import io, json, os, re, subprocess, sys, time, urllib.parse
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from find_photos import fetch, get, strip, LIC_OK

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_tools", "driver-candidates")
DRIVERS = {
    "lando-norris": "Lando Norris", "oscar-piastri": "Oscar Piastri", "george-russell": "George Russell",
    "kimi-antonelli": "Kimi Antonelli", "charles-leclerc": "Charles Leclerc", "lewis-hamilton": "Lewis Hamilton",
    "max-verstappen": "Max Verstappen", "isack-hadjar": "Isack Hadjar", "liam-lawson": "Liam Lawson",
    "arvid-lindblad": "Arvid Lindblad", "fernando-alonso": "Fernando Alonso", "lance-stroll": "Lance Stroll",
    "alexander-albon": "Alexander Albon", "carlos-sainz": "Carlos Sainz Jr", "pierre-gasly": "Pierre Gasly",
    "franco-colapinto": "Franco Colapinto", "esteban-ocon": "Esteban Ocon", "oliver-bearman": "Oliver Bearman",
    "nico-hulkenberg": "Nico Hülkenberg", "gabriel-bortoleto": "Gabriel Bortoleto", "sergio-perez": "Sergio Pérez",
    "valtteri-bottas": "Valtteri Bottas",
}


def search(term):
    for attempt in range(4):
        d = get({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {term}", "gsrnamespace": 6,
                 "gsrlimit": 50, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1200})
        if "query" in d or "error" not in d:
            break
        time.sleep(20 * (attempt + 1))
    out = []
    last = term.split()[-1].lower()
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        w, h = ii.get("width", 0), ii.get("height", 0)
        md = ii.get("extmetadata", {})
        lic = strip(md.get("LicenseShortName", {}).get("value"))
        if w < 700 or h < 700 or not any(lic.startswith(x) for x in LIC_OK):
            continue
        if last not in p["title"].lower() and last not in strip(md.get("ImageDescription", {}).get("value")).lower():
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "src": ii.get("thumburl"),
                    "author": strip(md.get("Artist", {}).get("value"))[:80], "license": lic, "w": w, "h": h})
    return out


CATEGORY = {"Carlos Sainz Jr": "Carlos Sainz Jr.", "Kimi Antonelli": "Andrea Kimi Antonelli"}
FILES = {"kimi-antonelli": ["File:Kimi Antonelli at the 2025 US Grand Prix in Austin, TX (cropped).jpg"],
         "isack-hadjar": ["File:Isack Hadjar 2025.png"]}


def info(pages):
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        w, h = ii.get("width", 0), ii.get("height", 0)
        md = ii.get("extmetadata", {})
        lic = strip(md.get("LicenseShortName", {}).get("value"))
        if w < 500 or h < 500 or not any(lic.startswith(x) for x in LIC_OK):
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "src": ii.get("thumburl"),
                    "author": strip(md.get("Artist", {}).get("value"))[:80], "license": lic, "w": w, "h": h})
    return out


def by_title(titles):
    d = get({"action": "query", "titles": "|".join(titles), "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1200})
    return info((d.get("query", {}).get("pages", {}) or {}).values())


def subcategories(name):
    d = get({"action": "query", "list": "categorymembers", "cmtitle": "Category:" + name, "cmtype": "subcat", "cmlimit": 30})
    return [m["title"][len("Category:"):] for m in d.get("query", {}).get("categorymembers", [])]


def category(name):
    """Files in Commons' own category for this person, which are almost all photos of them."""
    out = []
    for cat in [name] + [c for c in subcategories(name) if any(k in c.lower() for k in ("20", "portrait", "photo", "grand prix"))][:6]:
        d = get({"action": "query", "generator": "categorymembers", "gcmtitle": "Category:" + cat, "gcmtype": "file", "gcmlimit": 60,
                 "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1200})
        out += info((d.get("query", {}).get("pages", {}) or {}).values())
    seen_t = set()
    out = [c for c in out if not (c["title"] in seen_t or seen_t.add(c["title"]))]
    return sorted(out, key=lambda c: (c["h"] < c["w"] * 0.9, -c["w"] * c["h"]))
    for p in []:
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        w, h = ii.get("width", 0), ii.get("height", 0)
        md = ii.get("extmetadata", {})
        lic = strip(md.get("LicenseShortName", {}).get("value"))
        if w < 700 or h < 700 or not any(lic.startswith(x) for x in LIC_OK):
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "src": ii.get("thumburl"),
                    "author": strip(md.get("Artist", {}).get("value"))[:80], "license": lic, "w": w, "h": h})
    # upright photos (portraits) first, then the biggest
    out.sort(key=lambda c: (c["h"] < c["w"] * 0.9, -c["w"] * c["h"]))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, name in DRIVERS.items():
        if os.path.exists(os.path.join(OUT, f"{slug}.json")):
            continue
        seen, cands = set(), []
        for c in (by_title(FILES[slug]) if slug in FILES else []) + category(CATEGORY.get(name.replace(" Jr", ""), name.replace(" Jr", ""))):
            if c["title"] not in seen:
                seen.add(c["title"]); cands.append(c)
        for t in (name, name + " Formula 1") if len(cands) < 8 else ():
            for c in search(t):
                if c["title"] not in seen:
                    seen.add(c["title"]); cands.append(c)
            if len(cands) >= 12:
                break
        cands = cands[:18]
        tiles = []
        for i, c in enumerate(cands, 1):
            try:
                im = Image.open(io.BytesIO(fetch(c["src"].replace("/1200px-", "/330px-")))).convert("RGB")
            except Exception as ex:  # noqa: BLE001
                print("skip", c["title"], ex); im = Image.new("RGB", (330, 220), "gray")
            im.thumbnail((330, 220))
            tile = Image.new("RGB", (330, 240), "white"); tile.paste(im, ((330 - im.width) // 2, 20))
            ImageDraw.Draw(tile).text((4, 3), f"{i}  {c['w']}x{c['h']}", fill="black")
            tiles.append(tile); c["n"] = i
        cols = 6
        rows = max(1, (len(tiles) + cols - 1) // cols)
        sheet = Image.new("RGB", (330 * cols, 240 * rows), "white")
        for i, t in enumerate(tiles):
            sheet.paste(t, ((i % cols) * 330, (i // cols) * 240))
        sheet.save(os.path.join(OUT, f"{slug}.jpg"), quality=80)
        json.dump(cands, open(os.path.join(OUT, f"{slug}.json"), "w"), indent=1, ensure_ascii=False)
        print(slug, len(cands), flush=True)
        if os.environ.get("CI"):   # save after every driver so progress is visible and never lost
            ref = os.environ.get("GITHUB_REF_NAME", "main")
            subprocess.run("git config user.name github-actions[bot] && git config user.email 41898282+github-actions[bot]@users.noreply.github.com"
                           f" && git add _tools/driver-candidates && git commit -qm 'Driver photo sheet: {slug}'"
                           f" && git pull -q --rebase origin {ref} && git push -q origin HEAD:{ref}", shell=True, cwd=ROOT)


if __name__ == "__main__":
    main()
