"""Finds candidate car photos on Wikimedia Commons and makes numbered contact sheets to choose from.

Runs on GitHub Actions (the build computer can't reach Wikimedia). For each car it searches
Commons, keeps large photos (at least 1600 px wide, landscape), and writes:
  _tools/photo-candidates/<slug>.jpg   numbered thumbnails
  _tools/photo-candidates/<slug>.json  the same list with file page, author, licence, 1920px URL
"""
import io, json, os, re, time, urllib.error, urllib.parse, urllib.request
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_tools", "photo-candidates")
UA = "euroecars-image-tool/1.0 (static site build)"
API = "https://commons.wikimedia.org/w/api.php"
SEARCH = {
    "aspark-owl": ["Aspark Owl"],
    "pininfarina-battista": ["Pininfarina Battista"],
    "lotus-evija": ["Lotus Evija"],
    "rimac-nevera": ["Rimac Nevera"],
    "hispano-suiza-carmen": ["Hispano Suiza Carmen"],
    "nio-ep9": ["NIO EP9"],
    "rolls-royce-spectre": ["Rolls-Royce Spectre"],
    "cadillac-celestiq": ["Cadillac Celestiq"],
    "porsche-taycan-turbo-gt": ["Porsche Taycan Turbo GT"],
    "lucid-air-sapphire": ["Lucid Air Sapphire", "Lucid Air"],
    "yangwang-u9": ["Yangwang U9"],
    "maserati-granturismo-folgore": ["Maserati GranTurismo Folgore", "Maserati Folgore"],
    "tesla-roadster": ["Tesla Roadster second generation", "Tesla Roadster 2020 prototype", "Tesla Roadster 2017 prototype", "Tesla Roadster 2026"],
}
LIC_OK = ("CC BY-SA 4.0", "CC BY-SA 3.0", "CC BY-SA 2.0", "CC BY 4.0", "CC BY 3.0", "CC BY 2.0", "CC0", "Public domain")


def fetch(url):
    """Download politely: one request at a time, waiting longer if Wikimedia says 'too many requests'."""
    for wait in (2, 5, 15, 30, 60):
        time.sleep(1)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as ex:
            if ex.code != 429:
                raise
            time.sleep(wait)
    raise RuntimeError("still rate limited: " + url)


def get(params):
    return json.loads(fetch(API + "?" + urllib.parse.urlencode({**params, "format": "json"})))


def strip(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def candidates(term):
    d = get({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {term}", "gsrnamespace": 6,
             "gsrlimit": 50, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920})
    out = []
    for p in (d.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 1600 or w < h * 1.2:
            continue
        md = ii.get("extmetadata", {})
        lic = strip(md.get("LicenseShortName", {}).get("value"))
        if not any(lic.startswith(x) for x in LIC_OK):
            continue
        out.append({"title": p["title"], "page": ii.get("descriptionurl"), "src": ii.get("thumburl"),
                    "author": strip(md.get("Artist", {}).get("value"))[:80], "license": lic, "w": w, "h": h})
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    for slug, terms in SEARCH.items():
        if os.path.exists(os.path.join(OUT, f"{slug}.json")):
            continue    # already searched
        seen, cands = set(), []
        for t in terms:
            for c in candidates(t):
                if c["title"] not in seen:
                    seen.add(c["title"]); cands.append(c)
        cands = cands[:30]
        tiles = []
        for i, c in enumerate(cands, 1):
            try:
                url = c["src"].replace("/1920px-", "/330px-")
                im = Image.open(io.BytesIO(fetch(url))).convert("RGB")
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
        print(slug, len(cands), "candidates", flush=True)


if __name__ == "__main__":
    main()
