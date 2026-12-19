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
    "mcmurtry-speirling": ["McMurtry Speirling", "McMurtry Spéirling"],
    "estrema-fulminea": ["Estrema Fulminea", "Automobili Estrema"],
    # 2026-12: classic, hyper, super and F1 cars
    "bugatti-la-voiture-noire": ["Bugatti La Voiture Noire", "La Voiture Noire", "Voiture Noire Geneva 2019"],
    "rolls-royce-boat-tail": ["Rolls-Royce Boat Tail", "Boat Tail Rolls Royce", "Rolls Royce Boattail"],
    "koenigsegg-ccxr-trevita": ["Koenigsegg CCXR Trevita", "Koenigsegg Trevita", "Trevita"],
    "pagani-zonda-hp-barchetta": ["Pagani Zonda HP Barchetta", "Zonda HP Barchetta", "Zonda Barchetta"],
    "pagani-huayra-codalunga": ["Pagani Huayra Codalunga", "Pagani Codalunga"],
    "mclaren-f1-lm": ["McLaren F1 LM"],
    "koenigsegg-one-1": ["Koenigsegg One:1", "Koenigsegg One 1"],
    "w-motors-lykan-hypersport": ["Lykan HyperSport", "W Motors Lykan"],
    "lamborghini-veneno-roadster": ["Lamborghini Veneno Roadster", "Lamborghini Veneno"],
    "bugatti-centodieci": ["Bugatti Centodieci", "Centodieci"],
    "packard-predictor": ["Packard Predictor", "1956 Packard Predictor", "Predictor concept Studebaker museum"],
    "dual-ghia": ["Dual-Ghia", "Dual Ghia convertible"],
    "kaiser-darrin": ["Kaiser Darrin"],
    "packard-caribbean-1953": ["1953 Packard Caribbean", "Packard Caribbean"],
    "mercedes-benz-500k-roadster": ["Mercedes-Benz 500K Spezial Roadster", "Mercedes-Benz 500K Roadster", "Mercedes-Benz 500 K"],
    "ferrari-250-gto": ["Ferrari 250 GTO", "250 GTO", "Ferrari 250GTO"],
    "alfa-romeo-33-stradale": ["Alfa Romeo 33 Stradale", "Alfa Romeo Tipo 33 Stradale"],
    "toyota-2000gt": ["Toyota 2000GT", "Toyota 2000 GT"],
    "aston-martin-db4-gt-zagato": ["Aston Martin DB4 GT Zagato", "DB4 GT Zagato", "DB4GT Zagato"],
    "bizzarrini-5300-gt-strada": ["Bizzarrini 5300 GT Strada", "Bizzarrini 5300 GT"],
    "f1-mclaren-mcl40": ["McLaren MCL40", "MCL40", "Norris 2026 McLaren", "Piastri 2026"],
    "f1-mercedes-w17": ["Mercedes W17", "Mercedes-AMG F1 W17"],
    "f1-ferrari-sf-26": ["Ferrari SF-26", "Ferrari SF26"],
    "f1-red-bull-rb22": ["Red Bull RB22", "RB22 Verstappen"],
    "f1-racing-bulls-vcarb-03": ["VCARB 03", "Racing Bulls 2026"],
    "f1-aston-martin-amr26": ["Aston Martin AMR26"],
    "f1-williams-fw48": ["Williams FW48", "FW48", "Albon 2026 Williams", "Sainz 2026 Williams"],
    "f1-alpine-a526": ["Alpine A526", "A526", "Gasly 2026 Alpine", "Colapinto 2026"],
    "f1-haas-vf-26": ["Haas VF-26", "Haas VF26"],
    "f1-audi-r26": ["Audi R26 Formula One", "Audi F1 2026"],
    "f1-cadillac-mac-26": ["Cadillac MAC-26", "MAC-26", "Cadillac F1 2026", "Bottas 2026 Cadillac", "Perez 2026 Cadillac"],
    "ferrari-f80": ["Ferrari F80"],
    "mclaren-w1": ["McLaren W1"],
    "lamborghini-temerario": ["Lamborghini Temerario"],
    "mclaren-750s": ["McLaren 750S", "McLaren 750 S", "750S Spider"],
    "porsche-911-turbo-s-992-2": ["Porsche 911 Turbo S 2025", "Porsche 992.2 Turbo S", "Porsche 911 Turbo S T-Hybrid"],
}
LIC_OK = ("CC BY-SA 4.0", "CC BY-SA 3.0", "CC BY-SA 2.5", "CC BY-SA 2.0", "CC BY 4.0", "CC BY 3.0", "CC BY 2.5", "CC BY 2.0", "CC0", "Public domain", "Public Domain")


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
    for attempt in range(4):
        d = search(term)
        if "query" in d or "error" not in d:
            break
        print("search error, retrying:", term, d.get("error"), flush=True)
        time.sleep(20 * (attempt + 1))
    pages = (d.get("query", {}).get("pages", {}) or {}).values()
    print(f"  '{term}': {len(pages)} search results", flush=True)
    return keep(pages)


def search(term):
    return get({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {term}", "gsrnamespace": 6,
             "gsrlimit": 50, "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920})


def keep(pages):
    out = []
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 1200 or w < h * 1.2:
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
        cands = ([c for c in cands if c["w"] >= 1600] + [c for c in cands if c["w"] < 1600])[:30]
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
