#!/usr/bin/env python3
"""Builds the HTML pages of euroecars.com from the car list in cars.py.

You only need this when you add or change a car. The finished site is the
plain HTML files in the main folder, which can be uploaded as they are.

    python3 _tools/build.py

The site is built in four languages. English pages are in the main folder,
the others in fil/, ar/ and it/. Translations live in _tools/translations/:
each file maps the English text to the translated text. Any English text
without a translation is listed when you run the build.
"""
import html
import json
import re
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cars import CARS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.dirname(os.path.abspath(__file__))
SITE = "euroecars"
UPDATED = "December 2026"

# Photos of each car from several sides, cut out by _tools/cutout.py
with open(os.path.join(TOOLS, "turntable.json"), encoding="utf-8") as _f:
    TURNTABLE = json.load(_f)

# code, name shown in the menu, flag file, folder
# English only since December 2026 (the build can still make other languages: add them here
# with a translation file in _tools/translations/<code>.json)
LANGS = [
    ("en", "English", "gb", ""),
]
# Exchange rates from 1 euro (mid-market, 9 December 2026). Change them here.
RATES = {"EUR": 1, "USD": 1.0872, "AED": 3.9927, "PHP": 69.72}
LOCALES = {"en": "en-GB", "fil": "fil-PH", "ar": "ar-AE-u-nu-latn", "bn": "bn-BD-u-nu-latn", "it": "it-IT"}
# Currency menu, in this order; the first one is shown when someone visits for the first time
CURRENCIES = [("USD", "$", "US dollar"), ("EUR", "€", "Euro"), ("AED", "AED", "UAE dirham"), ("PHP", "₱", "Philippine peso")]
DEFAULT_CUR = CURRENCIES[0]

# The sections of the site, in the order they are shown: key, title, one-line description
CATEGORIES = [
    ("electric", "Electric hypercars", "The rarest, fastest and most expensive electric cars."),
    ("hyper", "Ultra-rare hypercars", "Modern hypercars built in tiny numbers: 1 to 10 cars each."),
    ("super", "Supercars", "Today's fastest new supercars."),
    ("classic60", "1960s sports classics", "Legendary sports cars of the 1960s."),
    ("classic50", "Pre-war & 1950s icons", "Rare luxury and dream cars from the 1930s and 1950s."),
    ("f1", "Formula 1", "Every team's car for the 2026 season."),
]
CAT_NAME = {k: n for k, n, _ in CATEGORIES}
CAT_ORDER = {k: i for i, (k, _, _) in enumerate(CATEGORIES)}
CARS.sort(key=lambda c: CAT_ORDER[c["cat"]])   # stable: keeps the order inside each section

TR = {}
for _code, *_ in LANGS[1:]:
    with open(os.path.join(TOOLS, "translations", f"{_code}.json"), encoding="utf-8") as _f:
        TR[_code] = json.load(_f)
L = "en"            # language being built right now
MISSING = {}        # English text that still needs a translation

e = html.escape


def T(s, **kw):
    """Translate English text into the current language (falls back to English)."""
    if L != "en":
        if s in TR[L]:
            s = TR[L][s]
        else:
            MISSING.setdefault(L, set()).add(s)
    return s.format(**kw) if kw else s


def nf(x, dec=None):
    """A number written the local way: 1,952 / 1.72 in English, 1.952 / 1,72 in Italian."""
    t = f"{x:,.{dec}f}" if dec is not None else (f"{x:,}" if isinstance(x, int) else f"{x:,g}")
    if L == "it":
        t = t.replace(",", "_").replace(".", ",").replace("_", ".")
    return t


def hp(kw):
    return round(kw * 1.341)


def hp_text(c):
    """Horsepower for display, or 'n/a' where the maker has not published power."""
    return f'{nf(hp(c["power_kw"]))} {T("hp")}' if c["power_kw"] else "—"


def eur(n):
    """Euro price as text; the page script switches it to the chosen currency."""
    if n is None:
        return T("n/a")
    if n >= 1000000:
        m = nf(round(n / 1000000, 1))
        txt = T("€{m} million", m=m)
    else:
        txt = "€" + nf(n)
    return f'<span class="money" data-eur="{n}">{e(txt)}</span>'


def num(v, unit):
    return f"{nf(v)} {T(unit)}" if v is not None else T("n/a")


def accel(c):
    if c.get("accel") is None:
        return T("n/a")
    if c.get("accel_text"):
        return ("\u200e" if L == "ar" else "") + c["accel_text"]  # keeps "<3" from flipping in Arabic
    return nf(c["accel"])


def framed_img(c, src, alt, lazy=False, R=2.0, pad=0.035):
    """An <img> zoomed so the whole car fills a 2:1 frame (nothing of the car is cut off)."""
    a = c["img_ratio"]
    x0, y0, x1, y1 = c["car_box"]
    Y0, Y1, Hh = y0 / a, y1 / a, 1 / a
    w0, h0 = x1 - x0, Y1 - Y0
    if w0 / h0 < R:
        w0 = h0 * R
    else:
        h0 = w0 / R
    # add some breathing room, but never more than the photo has
    w = max(w0, min(w0 * (1 + 2 * pad), min(1, Hh * R)))
    h = w / R
    cx, cy = (x0 + x1) / 2, (Y0 + Y1) / 2
    left = min(max(cx - w / 2, 0), 1 - w) if w <= 1 else (1 - w) / 2
    top = min(max(cy - h / 2, 0), Hh - h) if h <= Hh else (Hh - h) / 2
    style = f"width:{100 / w:.2f}%;left:{-left / w * 100:.2f}%;top:{-top / h * 100:.2f}%"
    lz = ' loading="lazy"' if lazy else ""
    return f'<span class="frame"><img src="{e(src)}" alt="{e(alt)}" style="{style}"{lz}></span>'


LICENSES = {
    "CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
    "CC BY-SA 3.0": "https://creativecommons.org/licenses/by-sa/3.0/",
    "CC BY-SA 2.0": "https://creativecommons.org/licenses/by-sa/2.0/",
    "CC BY 3.0": "https://creativecommons.org/licenses/by/3.0/",
    "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
    "CC BY 2.0": "https://creativecommons.org/licenses/by/2.0/",
    "CC0": "https://creativecommons.org/publicdomain/zero/1.0/",
    "CC BY-SA 2.5": "https://creativecommons.org/licenses/by-sa/2.5/",
    "CC BY 2.5": "https://creativecommons.org/licenses/by/2.5/",
    "CC BY-SA 2.0 de": "https://creativecommons.org/licenses/by-sa/2.0/de/",
    "Public domain": "https://en.wikipedia.org/wiki/Public_domain",
}


def folder():
    return dict((c, f) for c, _, _, f in LANGS)[L]


def root(depth):
    """Relative path from a page at this depth (in the current language) up to the site root."""
    return "../" * (depth + (1 if folder() else 0))


FLAG = lambda up, code, cls="": f'<img class="flag{cls}" src="{up}images/flags/{code}.svg" alt="" width="24" height="16">'


def page(title, desc, body, path, active=""):
    depth = path.count("/")
    up = root(depth)          # to the site root (images, css, js)
    here = "../" * depth      # to this language's home folder
    nav = [("index.html", T("All cars"), "home"), ("compare.html", T("Compare"), "compare"),
           ("guide.html", T("EV guide"), "guide"), ("about.html", T("About"), "about")]
    links = "".join(
        f'<a href="{here}{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, t, k in nav)
    def rate_txt(k):
        return "" if k == "EUR" else f"1 € = {RATES[k]:,.2f} {k}"
    cur_items = "".join(
        f'<li><button type="button" data-cur="{k}"{" aria-current=\"true\"" if k == DEFAULT_CUR[0] else ""}>'
        f'<span class="cur-sym">{sym}</span><span class="cur-name"><b>{k}</b><small>{T(n)}</small></span>'
        f'<span class="cur-rate">{rate_txt(k)}</span></button></li>' for k, sym, n in CURRENCIES)
    rtl = ' dir="rtl"' if L == "ar" else ""
    return f"""<!DOCTYPE html>
<html lang="{L}"{rtl}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{up}favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="{up}favicon-32x32.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="manifest" href="{up}site.webmanifest">
<meta name="theme-color" content="#0B0B0B">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://euroecars.com/euroecars-share-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}css/style.css">
</head>
<body data-rates='{json.dumps(RATES)}' data-cur="{DEFAULT_CUR[0]}" data-mfmt="{e(T('€{m} million'))}" data-locale="{LOCALES[L]}">
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{here}index.html"><img src="{up}images/logo.png" alt="{SITE}.com" width="591" height="120"></a>
    <nav class="main-nav">{links}</nav>
    <div class="prefs">
      <details class="dd cur">
        <summary aria-label="{T("Currency")}"><span class="cur-sym" id="cur-sym">{DEFAULT_CUR[1]}</span><span class="cur-code" id="cur-code">{DEFAULT_CUR[0]}</span></summary>
        <div class="dd-panel">
          <p class="dd-title">{T("Show prices in")}</p>
          <ul>{cur_items}</ul>
        </div>
      </details>
    </div>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <img class="footer-logo" src="{up}images/logo.png" alt="{SITE}.com" width="591" height="120">
    <p>{T("A friendly guide to the world's most exotic cars.")}</p>
    <p class="small">{T("Specs are the makers' published or claimed figures. Prices are rough prices when new or, for rare and classic cars, rough estimates of what they are worth today, converted to euros where needed.")} {T("Prices in other currencies use exchange rates from {date}.", date=T(UPDATED))} {T('Photos from <a href="https://commons.wikimedia.org">Wikimedia Commons</a>, credited under each photo.')} {T("Last updated {date}.", date=T(UPDATED))}</p>
  </div>
</footer>
<script src="{up}js/site.js"></script>
</body>
</html>
"""


def clean_author(a):
    """Author name for a photo credit: no e-mail addresses, no boilerplate sentences."""
    a = re.sub(r"^This picture has been taken by\s+", "", a or "")
    a = re.split(r"\.\s|Contact", a)[0].strip(" .")
    if "@" in a or not a:
        return "Wikimedia Commons contributor"
    return a[:60]


def credit(c):
    lic = c["img_license"]
    return T('Photo: <a href="{page}">{name}</a> by {author}, <a href="{lic_url}">{lic}</a>, via Wikimedia Commons',
             page=e(c["img_page"]), name=e(c["make"] + " " + c["model"]), author=e(c["img_author"]),
             lic_url=LICENSES[lic], lic=lic)


def cutouts(c):
    """The cut-out photos that exist for this car, in turning order."""
    out = []
    for n, p in enumerate(TURNTABLE.get(c["slug"], []), 1):
        rel = f"images/cars/{c['slug']}/{n}.webp"
        if not p.get("skip") and os.path.exists(os.path.join(ROOT, rel)):
            out.append((rel, p))
    # "order" puts the views in turning order (front, side, back);
    # "flip" mirrors a photo so every car has its hood on the left;
    # "straight" marks a straight-on front or back view (the 360° spin doesn't repeat it mirrored)
    return sorted(out, key=lambda x: x[1].get("order", 99))


def main_shot(c):
    """The one photo shown for a car: the first angled view (not straight-on), hood on the left."""
    mj = os.path.join(ROOT, "images/cars", c["slug"], "main.json")
    if os.path.exists(mj):   # a hand-picked sharp, whole-car photo, hood on the left
        meta = json.load(open(mj))
        return [(f"images/cars/{c['slug']}/main.jpg", meta)]
    shots = cutouts(c)
    angled = [x for x in shots if not x[1].get("straight")]
    return (angled or shots)[:1]


def turntable_credit(c, shots):
    name = e(c["make"] + " " + c["model"])
    if len(shots) == 1:
        p = shots[0][1]
        return T('Photo: <a href="{page}">{name}</a> by {author}, <a href="{lic_url}">{lic}</a>, via Wikimedia Commons',
                 page=e(p["page"]), name=name, author=e(clean_author(p["author"])), lic_url=LICENSES[p["license"]], lic=p["license"])
    parts = []
    for n, (_, p) in enumerate(shots, 1):
        parts.append(f'<a href="{e(p["page"])}">{n}</a> {e(p["author"])} '
                     f'(<a href="{LICENSES[p["license"]]}">{p["license"]}</a>)')
    return (T("Photos of the {name} from Wikimedia Commons, car cut out from the background:", name=name)
            + " " + "; ".join(parts))


def studio_imgs(src, alt, flip, lazy=False):
    """The car on the studio floor: a soft contact shadow and a faint floor reflection under the photo."""
    f = " flip" if flip else ""
    lz = ' loading="lazy"' if lazy else ""
    return (f'<img class="floor-shadow{f}" src="{src}" alt="" aria-hidden="true"{lz}>'
            f'<img class="floor-reflection{f}" src="{src}" alt="" aria-hidden="true"{lz}>'
            f'<img class="car{f}" src="{src}" alt="{e(alt)}"{lz}>')


def photo_of(c):
    """The original, untouched photo for this car (saved by _tools/cutout.py), or None."""
    shots = main_shot(c)
    if not shots:
        return None
    rel = shots[0][0]
    if rel.endswith(".webp"):
        rel = rel.replace(".webp", "-photo.jpg")
    return rel if os.path.exists(os.path.join(ROOT, rel)) else None


def card_img(c, name, up):
    photo = photo_of(c)
    if photo:
        # the whole photo, never cropped; a blurred copy fills the spare space behind it
        return (f'<span class="photo"><img class="ph-bg" src="{up}{photo}" alt="" aria-hidden="true" loading="lazy">'
                f'<img class="ph-main" src="{up}{photo}" alt="{e(name)}" loading="lazy"></span>')
    shots = main_shot(c)
    if shots:
        return f'<span class="studio">{studio_imgs(up + shots[0][0], name, shots[0][1].get("flip"), lazy=True)}</span>'
    if not c.get("img"):
        return '<span class="photo no-photo"></span>'
    return framed_img(c, c['img'].replace('/1920px-', '/960px-'), name, lazy=True)


SHORT = {"United Kingdom": "UK", "United States": "USA", "United Arab Emirates": "UAE"}


def price_line(c):
    """Bottom of a card: a small label (Price new / Value today) over the price, each on one line."""
    if c["price_eur"] is None:
        return f'<span class="pl">{T("Price")}</span><span class="pv dim">{e(T(c["price_note"].capitalize()))}</span>'
    est = ""
    return f'<span class="pl">{T("Price")}{est}</span><span class="pv">{eur(c["price_eur"])}</span>'


def card(c, up):
    name = f'{c["make"]} {c["model"]}'
    words = " ".join(sorted({c['type'], T(c['type']), c['country'], T(c['country']), c.get('drivers', ''), c.get('team', '')})).lower()
    if c["cat"] == "f1":
        minis = f"""<li class="wide"><span>{e(c['power_unit'])}</span>{T("power unit")}</li>
      <li class="wide"><span>{e(c['drivers'])}</span>{T("drivers")}</li>"""
    else:
        minis = f"""<li><span>{hp_text(c)}</span>{T("power")}</li>
      <li><span>{e(accel(c)) + " " + T("s") if c.get("accel") is not None else "—"}</span>0–100</li>
      <li><span>{num(c['top_kmh'], 'km/h') if c['top_kmh'] is not None else "—"}</span>{T("top speed")}</li>"""
    return f"""<a class="car-card" href="cars/{c['slug']}.html" data-name="{e(name.lower())} {e(words)}"
   data-cat="{c['cat']}" data-price="{c['price_eur'] if c['price_eur'] is not None else -1}" data-accel="{c['accel'] if c['accel'] is not None else 99}" data-power="{c['power_kw'] or 0}" data-top="{c['top_kmh'] or 0}">
  <div class="car-img">{card_img(c, name, up)}</div>
  <div class="car-body">
    <p class="car-make">{e(c['make'])}</p>
    <h3>{e(c['model'])}</h3>
    <p class="car-meta">{e(T(SHORT.get(c['country'], c['country'])))} · {e(c['years'].replace('today', T('today')))}</p>
    {"" if c["cat"] == "f1" else '<p class="car-tag">' + e(T(c['tagline'])) + '</p>'}
    <ul class="mini-specs">
      {minis}
    </ul>
    {"" if c["cat"] == "f1" else '<p class="car-price">' + price_line(c) + '</p>'}
  </div>
</a>"""


def record(num, label, value, unit, c, up):
    """One record tile at the top of the home page: the car's photo behind a big number."""
    photo = photo_of(c)
    img = f'<img class="rec-photo" src="{up}{photo}" alt="" loading="lazy">' if photo else ""
    u = f'<small>{unit}</small>' if unit else ""
    return f"""<a class="record" href="cars/{c['slug']}.html">{img}
        <span class="rec-num">{T("Record")} {num}</span>
        <span class="rec-label">{label}</span>
        <span class="rec-value">{value}{u}</span>
        <span class="rec-car">{e(c['make'])} {e(c['model'])} <i aria-hidden="true">→</i></span>
      </a>"""


def build_index():
    up = root(0)
    sections = "\n".join(
        f"""  <section class="cat-section" id="{k}" data-cat="{k}">
    <div class="cat-head"><h2>{T(n)}</h2></div>
    <div class="car-grid">
{chr(10).join(card(c, up) for c in CARS if c['cat'] == k)}
    </div>
  </section>""" for k, n, d in CATEGORIES)
    chips = f'<button type="button" class="chip on" data-cat="">{T("All")}</button>' + "".join(
        f'<button type="button" class="chip" data-cat="{k}">{T(n)}</button>' for k, n, _ in CATEGORIES)
    priced = [c for c in CARS if c["price_eur"]]
    priciest = max(priced, key=lambda c: c["price_eur"])
    fastest = min((c for c in CARS if c["accel"] is not None), key=lambda c: c["accel"])
    strongest = max(CARS, key=lambda c: c["power_kw"] or 0)
    body = f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">{T("The exotic car knowledge base")}</p>
    <h1>{T("The world's most exotic cars, <span>all in one place.</span>")}</h1>
    <p class="lead">{T("{n} of the rarest, fastest and most valuable cars on earth: electric hypercars, one-off coachbuilt cars, legendary classics, today's supercars and every 2026 Formula 1 car. Real photos, key specs, price and the story behind each one.", n=len(CARS))}</p>
    <div class="records">
      {record("01", T("Most valuable"), eur(priciest['price_eur']), "", priciest, up)}
      {record("02", T("Quickest 0–100 km/h"), e(accel(fastest)), T("s"), fastest, up)}
      {record("03", T("Most powerful"), nf(hp(strongest['power_kw'])), T("hp"), strongest, up)}
    </div>
  </div>
</section>
<section class="wrap">
  <div class="toolbar">
    <input id="search" type="search" placeholder="{T("Search a car, brand or country…")}" aria-label="{T("Search cars")}">
    <label class="sort">{T("Sort by")}
      <select id="sort">
        <option value="">{T("By section")}</option>
        <option value="price">{T("Most expensive")}</option>
        <option value="accel">{T("Quickest 0–100")}</option>
        <option value="power">{T("Most powerful")}</option>
        <option value="top">{T("Highest top speed")}</option>
        <option value="cheap">{T("Lowest price")}</option>
      </select>
    </label>
  </div>
  <div class="chips" role="group" aria-label="{T("Sections")}">{chips}</div>
  <div id="car-list">
{sections}
  </div>
  <p id="no-results" class="muted" hidden>{T("No cars match that search.")}</p>
</section>"""
    return page(T("{site} · The world's most exotic cars", site=SITE),
                T("A simple knowledge base of the world's most exotic and expensive cars: electric hypercars, rare classics, supercars and 2026 F1 cars, with real photos, specs and stories."),
                body, "index.html", "home")


def spec(label, value, hint=""):
    h = f'<small>{e(hint)}</small>' if hint else ""
    return f'<div class="spec"><p class="spec-label">{e(label)}</p><p class="spec-value">{value}</p>{h}</div>'


def charge_value(c):
    m = re.match(r"about (\d+) min", c["charge_time"])
    return f'{m.group(1)} <span>{T("min")}</span>' if m else e(T(c["charge_time"]))


def charge_hint(c):
    m = re.search(r"\((.+)\)", c["charge_time"])
    if not m:
        return ""
    if m.group(1) == "full":
        return T("Roughly, for a full charge at a fast charger")
    return T("Roughly, to charge from {span} at a fast charger", span=m.group(1))


def other_specs(c):
    """Key specs for petrol, hybrid, classic and F1 cars."""
    if c["cat"] == "f1":
        return "".join([
            spec(T("Team"), e(c["team"])),
            spec(T("Drivers"), e(c["drivers"])),
            spec(T("Power unit"), e(c["power_unit"]), T("The engine and its electric motor")),
            spec(T("Power"), f'{T("about")} 1,000 <span>{T("hp")}</span>', T("Approximate, set by the 2026 rules: about half from electricity")),
            spec(T("Minimum weight"), f'768 <span>kg</span>', T("With the driver, without fuel (2026 rules)")),
        ])
    pv = (eur(c["price_eur"]) if c["price_eur"] is not None else f'<span>{e(T(c["price_note"].capitalize()))}</span>')
    hint = T(c["price_note"].capitalize()) if c["price_eur"] is not None else ""
    if c["price_label"] == "Estimated value":
        hint = (hint + ". " if hint else "") + T("What one is worth today, roughly")

    def v(x, unit):
        return f'{nf(x)} <span>{T(unit)}</span>' if x is not None else f'<span>{T("not published")}</span>'
    return "".join([
        spec(T("Price"), pv, hint),
        spec(T("Power"), f'{nf(hp(c["power_kw"]))} <span>{T("hp")}</span>' if c["power_kw"] else f'<span>{T("not published")}</span>', f'{nf(c["power_kw"])} kW' if c["power_kw"] else ""),
        spec(T("0–100 km/h"), (f'{e(accel(c))} <span>{T("s")}</span>' if c["accel"] is not None else f'<span>{T("not published")}</span>'), T("How quickly it accelerates")),
        spec(T("Top speed"), v(c["top_kmh"], "km/h")),
        spec(T("Engine"), f'<span class="txt">{e(T(c["engine"]))}</span>'),
        spec(T("How many made"), f'<span class="txt">{e(T(c["units"]))}</span>'),
    ])


def facts_extra(c):
    rows = [(T("Section"), T(CAT_NAME[c["cat"]]))]
    if c["cat"] == "electric":
        rows.append((T("Specs shown for"), c["version"]))
    elif c["version"] != c["model"]:
        rows.append((T("Specs shown for"), c["version"]))
    if c["cat"] == "f1":
        rows.append((T("Team"), c["team"]))
    return "".join(f"<dt>{k}</dt><dd>{e(v)}</dd>" for k, v in rows)


# The 2026 Formula 1 drivers: name -> (car number, country, flag, first F1 season, short profile)
DRIVERS = {
    "Lando Norris": (1, "United Kingdom", "🇬🇧", 2019, "Won the 2025 World Championship, his first title. He has raced for McLaren since his debut."),
    "Oscar Piastri": (81, "Australia", "🇦🇺", 2023, "Joined McLaren in 2023 and won his first Grand Prix in 2024. Known for staying calm under pressure."),
    "George Russell": (63, "United Kingdom", "🇬🇧", 2019, "Started with Williams and has driven for Mercedes since 2022. Won his first Grand Prix in Brazil in 2022."),
    "Kimi Antonelli": (12, "Italy", "🇮🇹", 2025, "Italian rising star who joined Mercedes in 2025 at just 18, one of the youngest drivers in F1 history."),
    "Charles Leclerc": (16, "Monaco", "🇲🇨", 2018, "Monaco's home hero, with Ferrari since 2019. One of the fastest qualifiers on the grid."),
    "Lewis Hamilton": (44, "United Kingdom", "🇬🇧", 2007, "Seven-time World Champion, tied for the most titles ever. Moved from Mercedes to Ferrari for 2025."),
    "Max Verstappen": (3, "Netherlands", "🇳🇱", 2015, "Four-time World Champion (2021 to 2024) and the youngest driver ever to start an F1 race. With Red Bull since 2016."),
    "Isack Hadjar": (6, "France", "🇫🇷", 2025, "Made his F1 debut with Racing Bulls in 2025 and moves up to Red Bull for 2026."),
    "Liam Lawson": (30, "New Zealand", "🇳🇿", 2023, "Had a short spell at Red Bull in 2025 and now races for sister team Racing Bulls."),
    "Arvid Lindblad": (41, "United Kingdom", "🇬🇧", 2026, "The rookie of the season, coming through Red Bull's young driver programme."),
    "Fernando Alonso": (14, "Spain", "🇪🇸", 2001, "Two-time World Champion (2005 and 2006) and one of the most experienced drivers in history."),
    "Lance Stroll": (18, "Canada", "🇨🇦", 2017, "In F1 since 2017. His father Lawrence Stroll leads the Aston Martin team."),
    "Alexander Albon": (23, "Thailand", "🇹🇭", 2019, "Races under the Thai flag. A Williams driver since 2022 after time at Red Bull."),
    "Carlos Sainz Jr.": (55, "Spain", "🇪🇸", 2015, "Grand Prix winner who moved from Ferrari to Williams in 2025."),
    "Pierre Gasly": (10, "France", "🇫🇷", 2017, "Won the 2020 Italian Grand Prix and has driven for Alpine since 2023."),
    "Franco Colapinto": (43, "Argentina", "🇦🇷", 2024, "Joined F1 with Williams in 2024 and now drives for Alpine."),
    "Esteban Ocon": (31, "France", "🇫🇷", 2016, "Won the 2021 Hungarian Grand Prix. Drives for Haas, and leaves the team at the end of 2026."),
    "Oliver Bearman": (87, "United Kingdom", "🇬🇧", 2024, "Impressed on his debut for Ferrari in 2024 and has raced for Haas since 2025."),
    "Nico Hülkenberg": (27, "Germany", "🇩🇪", 2010, "A veteran in F1 since 2010, now with Audi. Scored his first podium in 2025."),
    "Gabriel Bortoleto": (5, "Brazil", "🇧🇷", 2025, "Won the Formula 2 title in 2024 and made his F1 debut in 2025."),
    "Sergio Pérez": (11, "Mexico", "🇲🇽", 2011, "Mexican veteran, a Grand Prix winner with Red Bull, back after a year out to lead Cadillac's first season."),
    "Valtteri Bottas": (77, "Finland", "🇫🇮", 2013, "Finnish veteran with 10 Grand Prix wins, returning with the new Cadillac team."),
}


def drivers_section(c):
    """The 'drivers' block on a Formula 1 car page."""
    out = []
    for name in [n.strip() for n in c["drivers"].split(",")]:
        num, country, flag, debut, blurb = DRIVERS[name]
        n = f'<span class="drv-num">{num}</span>' if num else '<span class="drv-num rookie">NEW</span>'
        out.append(f"""<div class="drv">{n}<div class="drv-photo">{driver_photo(name, "../")}</div><div><h3><a href="../drivers/{driver_slug(name)}.html">{e(name)}</a></h3>
        <p class="drv-meta"><span aria-hidden="true">{flag}</span> {e(country)} · F1 since {debut}</p><p>{e(blurb)}</p></div></div>""")
    return f"""<h2>{T("The drivers")}</h2>
  <div class="drv-grid">{"".join(out)}</div>"""


def driver_slug(name):
    import unicodedata
    n = unicodedata.normalize("NFKD", name.replace(" Jr.", "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", n).strip("-")


def driver_photo(name, up):
    """Photo of a driver (images/drivers/<slug>.jpg) as a whole picture on a blurred backdrop, or initials if missing."""
    slug = driver_slug(name)
    f = os.path.join(ROOT, "images", "drivers", f"{slug}.jpg")
    if not os.path.exists(f):
        ini = "".join(w[0] for w in name.replace(" Jr.", "").split()[:2])
        return f'<div class="dp dp-none"><span>{e(ini)}</span></div>'
    src = f"{up}images/drivers/{slug}.jpg"
    return (f'<div class="dp"><img class="ph-bg" src="{src}" alt="" loading="lazy">'
            f'<img class="ph-main" src="{src}" alt="{e(name)}" loading="lazy"></div>')


def driver_cars():
    """driver name -> the F1 car they race in 2026."""
    out = {}
    for c in CARS:
        if c["cat"] == "f1":
            for n in [x.strip() for x in c["drivers"].split(",")]:
                out[n] = c
    return out


def build_driver(name):
    num, country, flag, debut, blurb = DRIVERS[name]
    car = driver_cars()[name]
    mates = [x.strip() for x in car["drivers"].split(",") if x.strip() != name]
    n = f'<span class="dh-num">{num}</span>' if num else '<span class="dh-num rookie">NEW</span>'
    mate = " ".join(f'<a href="{driver_slug(m)}.html">{e(m)}</a>' for m in mates)
    cname = f'{car["make"]} {car["model"]}'
    credit = ""
    mf = os.path.join(ROOT, "images", "drivers", driver_slug(name) + ".json")
    if os.path.exists(mf):
        m = json.load(open(mf))
        credit = (f'<p class="dh-credit">{T("Photo")}: {e(clean_author(m["author"]))} · '
                  f'<a href="{e(m["page"])}" rel="noopener">{e(m["license"])}</a> · Wikimedia Commons</p>')
    body = f"""<section class="wrap driver-hero">
  <a class="back" href="../cars/{car['slug']}.html">← {e(car["make"])} {e(car["model"])}</a>
  <div class="dh-grid">
    <div><div class="dh-photo">{driver_photo(name, "../")}{n}</div>{credit}</div>
    <div class="dh-info">
      <p class="dc-team">{e(car["team"])}</p><h1>{e(name)}</h1>
      <p class="dc-meta"><span aria-hidden="true">{flag}</span> {e(country)}</p>
      <ul class="dh-facts">
        <li><span>{T("Number")}</span><b>{num if num else "New"}</b></li>
        <li><span>{T("Country")}</span><b>{e(country)}</b></li>
        <li><span>{T("First F1 season")}</span><b>{debut}</b></li>
        <li><span>{T("Team")}</span><b>{e(car["team"])}</b></li>
        <li><span>{T("Team mate")}</span><b class="mate">{mate}</b></li>
      </ul>
      <p class="dh-bio">{e(blurb)}</p>
      <a class="dh-car" href="../cars/{car['slug']}.html"><span>{T("Races the")}</span><b>{e(cname)}</b><i>→</i></a>
    </div>
  </div>
</section>"""
    return page(T("{name} · Formula 1 driver · {site}", name=name, site=SITE),
                T("{name}: number, team, country and profile.", name=name), body, f"drivers/{driver_slug(name)}.html", "cars")


def build_drivers():
    teams = {n: c["team"] for n, c in driver_cars().items()}
    cards = []
    for name, (num, country, flag, debut, blurb) in DRIVERS.items():
        n = f'<span class="dc-num">{num}</span>' if num else '<span class="dc-num rookie">NEW</span>'
        cards.append(f"""<a class="dcard" href="drivers/{driver_slug(name)}.html">
  <div class="dc-photo">{driver_photo(name, "")}{n}</div>
  <div class="dc-body"><p class="dc-team">{e(teams.get(name, ""))}</p><h3>{e(name)}</h3>
  <p class="dc-meta"><span aria-hidden="true">{flag}</span> {e(country)}</p></div>
</a>""")
    body = f"""<section class="wrap page-hero"><h1>{T("Formula 1 drivers 2026")}</h1>
  <p class="lead">{T("All 22 drivers on this year's grid, with their team, number and a short profile.")}</p></section>
<section class="wrap"><div class="dgrid">{"".join(cards)}</div></section>"""
    return page(T("Formula 1 drivers 2026 · {site}", site=SITE), T("Every Formula 1 driver of the 2026 season: team, number, country and profile."),
                body, "drivers.html", "drivers")


def build_car(i, c):
    up = root(1)
    name = f'{c["make"]} {c["model"]}'
    prev_c = CARS[i - 1]
    next_c = CARS[(i + 1) % len(CARS)]

    def v(x, unit):
        return f'{nf(x)} <span>{T(unit)}</span>' if x is not None else f'<span>{T("not published")}</span>'
    if c["cat"] != "electric":
        specs = other_specs(c)
    else:
        rn = c["range_note"]
        rhint = T({"WLTP": "European WLTP test", "EPA": "US EPA test", "CLTC": "Chinese CLTC test (usually optimistic)",
                   "claimed": "Maker's claim"}[rn]) + T("; real-life range is usually lower")
        pn = T(c["price_note"].capitalize())
        specs = "".join([
            spec(T("Price"), eur(c["price_eur"]), pn),
            spec(T("Power"), f'{nf(hp(c["power_kw"]))} <span>{T("hp")}</span>' if c["power_kw"] else T("n/a"), f'{nf(c["power_kw"])} kW' if c["power_kw"] else T("not published")),
            spec(T("0–100 km/h"), f'{e(accel(c))} <span>{T("s")}</span>', T("How quickly it accelerates")),
            spec(T("Top speed"), v(c["top_kmh"], "km/h")),
            spec(T("Range"), v(c["range_km"], "km"), rhint),
            spec(T("Battery"), v(c["battery_kwh"], "kWh"), T("Like the size of the fuel tank")),
            spec(T("Fast charging"), v(c["dc_kw"], "kW"), T("Peak charging speed") if c["dc_kw"] else ""),
            spec(T("How many made"), e(T(c["units"]))),
        ] + ([spec(T("Fast charge time"), charge_value(c), charge_hint(c))] if c["charge_time"] else []))
    about = "".join(f"<p>{e(T(p))}</p>" for p in c["about"])
    shots = main_shot(c)    # one photo per car: the front three-quarter view, hood on the left
    if len(shots) > 1:
        frames = "".join(
            f'<img src="{up}{rel}" alt="{e(T("{name}, view {n} of {total}", name=name, n=n, total=len(shots)))}"'
            f' class="{" ".join(k for k, on in (("on", n == 1), ("flip", p.get("flip"))) if on)}"'
            f'{" data-straight" if p.get("straight") else ""} draggable="false">'
            for n, (rel, p) in enumerate(shots, 1))
        hero = f"""<figure>
      <div class="turntable" tabindex="0" role="slider" aria-label="{e(T("Turn the {name}: drag, or use the arrow keys", name=name))}"
           aria-valuemin="1" aria-valuemax="{len(shots)}" aria-valuenow="1">
        <div class="studio tt-stage">{frames}</div>
        <p class="tt-hint"><span aria-hidden="true">⟲</span> {T("Drag to turn the car")}</p>
      </div>
      <figcaption>{turntable_credit(c, shots)}</figcaption>
    </figure>"""
    elif shots:
        hero = f"""<figure>
      {f'<img class="real-photo" src="{up}{photo_of(c)}" alt="{e(name)}">' if photo_of(c) else f'<div class="studio">{studio_imgs(up + shots[0][0], name, shots[0][1].get("flip"))}</div>'}
      <figcaption>{turntable_credit(c, shots)}</figcaption>
    </figure>"""
    elif not c.get("img"):
        hero = '<figure><div class="real-photo no-photo"></div></figure>'
    else:
        hero = f"""<figure>
      <a href="{e(c['img_page'])}" title="{T("See the original full-size photo")}">{framed_img(c, c['img'], name)}</a>
      <figcaption>{credit(c)}</figcaption>
    </figure>"""
    years = e((T(c['years']) if "planned" in c['years'] else c['years']).replace("today", T("today")))
    body = f"""<article class="wrap car-page">
  <p class="crumbs"><a href="../index.html">{T("All cars")}</a> <span class="sep">›</span> {e(name)}</p>
  <div class="car-hero">
    {hero}
    <div class="car-intro">
      <p class="car-make">{e(c['make'])} · {e(T(c['country']))}</p>
      <h1>{e(c['model'])}</h1>
      {"" if c["cat"] == "f1" else '<p class="lead">' + e(T(c['tagline'])) + '</p>'}
      <dl class="facts">
        <dt>{T("Body style")}</dt><dd>{e(T(c['type']))}</dd>
        <dt>{T("Made")}</dt><dd>{years}</dd>
        <dt>{T("Built in")}</dt><dd>{e(T(c['built']))}</dd>
        {facts_extra(c)}
      </dl>
    </div>
  </div>
  <h2>{T("Key specs")}</h2>
  <div class="spec-grid">{specs}</div>
  {drivers_section(c) if c["cat"] == "f1" else ""}
  <h2>{T("About the {name}", name=e(name))}</h2>
  <div class="prose">{about}</div>
  <nav class="pager">
    <a href="{prev_c['slug']}.html"><span class="sep">‹</span> {e(prev_c['make'])} {e(prev_c['model'])}</a>
    <a href="../compare.html">{T("Compare all cars")}</a>
    <a href="{next_c['slug']}.html">{e(next_c['make'])} {e(next_c['model'])} <span class="sep">›</span></a>
  </nav>
</article>"""
    f1 = c["cat"] == "f1"
    return page(T("{name} · specs, drivers & story · {site}" if f1 else "{name} · price, specs & story · {site}", name=name, site=SITE),
                T("{name}: team, drivers, power unit and the story behind it." if f1 else "{name}: price, power, 0-100, top speed and the story behind it.", name=name),
                body, f"cars/{c['slug']}.html")


def build_compare():
    cars = [c for c in CARS if c["cat"] != "f1"]
    max_price = max(c["price_eur"] for c in cars if c["price_eur"])
    max_hp = max(hp(c["power_kw"]) for c in cars if c["power_kw"])
    max_top = max(c["top_kmh"] for c in cars if c["top_kmh"])
    min_acc = min(c["accel"] for c in cars if c["accel"])
    import math

    def bar(pct, cls=""):
        return f'<span class="bar {cls}"><i style="width:{max(0, min(100, pct)):.0f}%"></i></span>'

    def cell(x, text, pct):
        return f'<td data-v="{x if x is not None else -1}"><span class="cv">{text}</span>{bar(pct) if x is not None else ""}</td>'
    rows = []
    for c in cars:
        photo = photo_of(c)
        thumb = f'<img src="{photo}" alt="" loading="lazy">' if photo else ""
        hpv = hp(c["power_kw"]) if c["power_kw"] else None
        rows.append(
            f"""<tr data-cat="{c['cat']}"><td class="cmp-car"><a href="cars/{c['slug']}.html"><span class="cmp-thumb">{thumb}</span>"""
            f"""<span><b>{e(c['make'])} {e(c['model'])}</b><small>{e(T(SHORT.get(c['country'], c['country'])))} · {e(c['years'])}</small></span></a></td>"""
            + cell(c["price_eur"], eur(c["price_eur"]), math.log(c["price_eur"]) / math.log(max_price) * 100 if c["price_eur"] else 0)
            + cell(hpv, f"{nf(hpv)} hp" if hpv else "—", hpv / max_hp * 100 if hpv else 0)
            + cell(c["accel"], f"{e(accel(c))} s" if c["accel"] else "—", min_acc / c["accel"] * 100 if c["accel"] else 0)
            + cell(c["top_kmh"], f"{nf(c['top_kmh'])} km/h" if c["top_kmh"] else "—", c["top_kmh"] / max_top * 100 if c["top_kmh"] else 0)
            + f'<td><span class="cv sm">{e(c["units"])}</span></td>'
            + f'<td><button type="button" class="cmp-btn" data-slug="{c["slug"]}">+ Compare</button></td></tr>')
    data = json.dumps([{
        "slug": c["slug"], "name": f'{c["make"]} {c["model"]}', "make": c["make"], "model": c["model"],
        "photo": photo_of(c) or "", "price": c["price_eur"], "hp": hp(c["power_kw"]) if c["power_kw"] else None,
        "accel": c["accel"], "accel_text": accel(c) if c["accel"] else "", "top": c["top_kmh"], "engine": c["engine"],
        "units": c["units"], "country": c["country"], "years": c["years"]} for c in cars], ensure_ascii=False).replace("</", "<\\/")
    chips = '<button type="button" class="chip on" data-cat="">All</button>' + "".join(
        f'<button type="button" class="chip" data-cat="{k}">{T(n)}</button>' for k, n, _ in CATEGORIES if k != "f1")
    body = f"""<div class="hero guide-hero">
  <div class="wrap">
    <p class="eyebrow">{T("Compare")}</p>
    <h1>{T("Compare exotic cars")}</h1>
    <p class="lead">Pick any two cars for a head-to-head, or scan the whole list below. The red bars show how each car measures up.</p>
  </div>
</div>
<section class="wrap">
  <div class="h2h" id="h2h">
    <div class="h2h-pick"><label>Car A<select id="selA"></select></label><label>Car B<select id="selB"></select></label></div>
    <div id="h2h-body"></div>
  </div>
  <h2>All cars</h2>
  <div class="chips cmp-chips" role="group" aria-label="Sections">{chips}</div>
  <div class="table-wrap">
  <table class="compare" id="compare">
    <thead><tr><th>{T("Car")}</th><th data-sort>{T("Price / value")}</th><th data-sort>{T("Power")}</th><th data-sort data-asc>0–100</th><th data-sort>{T("Top speed")}</th><th>{T("How many made")}</th><th></th></tr></thead>
    <tbody>
{chr(10).join(rows)}
    </tbody>
  </table>
  </div>
</section>
<script id="cars-data" type="application/json">{data}</script>"""
    return page(T("Compare exotic cars · {site}", site=SITE),
                T("Compare price, power, 0-100 and top speed of the world's most exotic cars, head to head."),
                body, "compare.html", "compare")


def ev_records():
    """Record holders among the electric cars on the site, for the guide."""
    ev = [c for c in CARS if c["cat"] == "electric"]

    def best(key, low=False):
        pool = [c for c in ev if c.get(key) is not None]
        return (min if low else max)(pool, key=lambda c: c[key])
    return [
        ("Most powerful", best("power_kw"), lambda c: f'{nf(hp(c["power_kw"]))} hp'),
        ("Quickest 0–100 km/h", best("accel", True), lambda c: f'{accel(c)} s'),
        ("Highest top speed", best("top_kmh"), lambda c: f'{nf(c["top_kmh"])} km/h'),
        ("Longest range", best("range_km"), lambda c: f'{nf(c["range_km"])} km'),
        ("Biggest battery", best("battery_kwh"), lambda c: f'{nf(c["battery_kwh"])} kWh'),
        ("Fastest charging", best("dc_kw"), lambda c: f'{nf(c["dc_kw"])} kW'),
    ]


# The chapters of the EV guide: (id, short label for the jump button, title, intro, [(heading, text)...], tip)
CHAPTERS = [
    ("how", "How an EV works", "How an electric car works",
     "An electric car is simpler than a petrol one. There is no engine with hundreds of moving parts, just three main things working together.",
     [("The battery", "A big, flat battery pack under the floor stores the energy. It is made of thousands of lithium-ion cells, the same kind of cell as in a phone, only far larger. Its size is measured in kilowatt-hours (kWh), a bit like the size of a fuel tank."),
      ("The motor", "Electricity from the battery spins one or more electric motors, which turn the wheels. A motor can deliver its full pulling force from the very first turn, which is why even ordinary electric cars feel so quick off the line."),
      ("The brain", "Software and a power unit called the inverter decide how much power goes to each motor, many times every second. Hypercars with a motor at each wheel use it to steer power to the wheels that have the most grip."),
      ("Getting energy back", "When you lift off the pedal or brake, the motors work in reverse and act as generators, sending energy back to the battery. This is called regenerative braking, and it is why electric cars can be very efficient in town.")],
     "Most electric cars have a single gear. Fewer parts means less to break and a smoother, quieter ride."),
    ("specs", "Reading the specs", "Reading the numbers",
     "Every car page shows the same few numbers. Here is what each one tells you, and what it does not.",
     [("Power: hp and kW", "How strong the motors are. Horsepower (hp) is the number most people know; kilowatts (kW) is the scientific unit. 1 kW is about 1.34 hp. More power usually means a higher top speed and quicker acceleration."),
      ("0–100 km/h", "How many seconds the car needs to go from standing still to 100 km/h. Lower is better. Electric cars do very well here because the motors deliver their force instantly and the wheels are driven all at once."),
      ("Top speed", "Not the same as acceleration. Past a certain point the air pushes back harder and harder, so a car that launches like a rocket can still have a modest top speed. Many electric cars limit it to protect the battery and motors."),
      ("Range", "How far the car can go on a full battery. The same car can have different range numbers depending on the test used (see Range below). Driven hard, a hypercar goes much less far than the number on paper."),
      ("Battery size (kWh)", "A kilowatt-hour is the energy of 1 kW used for one hour. A bigger battery gives more range, but also more weight and cost."),
      ("Price or value", "Price when new for modern cars. For rare classics and one-off cars we show a rough estimate of what one is worth today.")],
     "Compare cars on the Compare page, where you can sort by any of these numbers."),
    ("charging", "Charging", "Charging explained",
     "Charging is the biggest difference in daily life, and the easiest to understand once you know two things: how fast the power flows, and what kind of power it is.",
     [("Slow, medium and fast", "At home you normally use AC charging, usually 3 to 22 kW, which fills a car overnight. At motorway stops you use DC fast chargers, which feed the battery directly at 50 kW up to 350 kW or more. The faster the charger, the quicker the battery fills, up to what the car itself can accept."),
      ("Why 10 to 80%?", "A battery charges fastest when it is fairly empty and slows down as it fills, to protect the cells. That is why charge times on this site are quoted from 10 or 20% up to 80%: the last 20% takes about as long as the first 70%."),
      ("The plug", "The shape of the plug depends on the region. Europe mostly uses Type 2 (AC) and CCS (DC), North America uses the CCS1 and Tesla NACS plugs, China uses GB/T and Japan uses CHAdeMO. Adapters exist, and chargers are becoming more standard."),
      ("Peak power is not average power", "A car quoted at 270 kW only reaches that number for a short time. What matters on a trip is how quickly it adds range on average, which depends on the battery, its temperature and the charger.")],
     "For fun: the Lotus Evija was designed to charge at up to 800 kW, far faster than any public charger when it was revealed."),
    ("range", "Range", "What really decides range",
     "The range on a car's page is a lab number. In real life you will usually get less, sometimes a lot less. These are the things that matter.",
     [("Speed", "The faster you go, the harder the air pushes back, and the power needed rises very quickly. Driving at 130 km/h uses far more energy than at 90 km/h."),
      ("Temperature", "Cold batteries give less energy, and heating the cabin uses power too. In winter, range can fall noticeably. Many modern cars pre-heat the battery to help."),
      ("Weight and tyres", "Heavy cars and wide, sticky tyres use more energy. Hypercars have both."),
      ("Driving style", "Smooth driving and using regenerative braking add range. Full-throttle launches do the opposite."),
      ("Which test?", "WLTP (used in Europe) is fairly realistic. EPA (USA) is usually the most realistic. CLTC (China) is generous. A maker's own claim is the least certain.")],
     "Rule of thumb: an ordinary electric car uses roughly 15 to 20 kWh per 100 km. A hypercar driven hard can use 25 kWh or more."),
    ("fast", "Why they're so fast", "Why electric hypercars are so quick",
     "The quickest accelerating road cars in the world are now electric. It comes down to physics and clever engineering.",
     [("Instant force", "A petrol engine has to build up revs before it gives its best. An electric motor gives its full pulling force from a standstill, so there is no waiting."),
      ("Power at every wheel", "Cars like the Rimac Nevera and Pininfarina Battista have a motor at each wheel. A computer adjusts each wheel's power many times a second, which keeps the car stable and lets it use all the grip."),
      ("A big battery that can deliver", "To make 1,900 horsepower the battery has to push out a huge current. Hypercar batteries are built for that, which is why they are so expensive."),
      ("Where it gets hard", "Weight is the price of speed: the batteries are heavy. Heat is the other limit, because repeated flat-out runs warm the battery and motors until the car has to protect them.")],
     "Even so, the world's quickest-accelerating cars are not always the fastest: some electric hypercars are limited to protect their motors."),
    ("battery", "Batteries", "Batteries and how long they last",
     "The battery is the most valuable part of an electric car. A few things are worth knowing.",
     [("Lithium-ion today", "Nearly every electric car uses lithium-ion cells. They store a lot of energy for their weight and can be charged thousands of times."),
      ("Ageing", "Batteries slowly lose some capacity over the years, faster if they are often fully charged, left very full or empty, or fast-charged a lot. Many makers guarantee the battery for around 8 years."),
      ("Solid-state: the next step", "A solid-state battery swaps the liquid inside for a solid material. It promises more energy in the same space and faster charging. It is still very rare. The Estrema Fulminea is one of the cars claiming it."),
      ("Second life", "When a car battery is no longer good enough for a car, it can still store solar power for homes, and the materials can be recycled.")],
     "Treat the battery well: avoid sitting at 100% for days, and keep out of extreme heat when you can."),
    ("cost", "Running costs", "What does it cost to run?",
     "Electricity is usually cheaper than petrol per kilometre, but the full picture has a few more parts.",
     [("Cost per charge", "Multiply the battery size by your electricity price. For example, 100 kWh at $0.15 per kWh is about $15 for a full charge at home. Public fast chargers cost more, often two or three times as much."),
      ("Cheaper to maintain", "No oil changes, no spark plugs and far fewer moving parts. Brakes also last longer thanks to regenerative braking. Tyres can wear faster because of the weight and instant force."),
      ("The catch", "Electric cars often cost more to buy, and hypercars are in a different league. The big costs here are the battery and the technology, not the electricity.")],
     "For a car like the Rimac Nevera, the energy bill is the smallest cost of all."),
    ("compare", "EV vs hybrid vs petrol", "Electric, hybrid or petrol?",
     "The cars on this site use all of these, so here is how they differ.",
     [("Electric (EV)", "Battery and motors only. No exhaust, no fuel. All the electric hypercars on this site."),
      ("Hybrid", "A petrol engine and an electric motor working together, such as the Ferrari F80, McLaren W1 and Lamborghini Temerario. You get the sound and range of an engine with the instant force of a motor."),
      ("Petrol", "A classic combustion engine, as in the Bugatti W16 or the McLaren F1 LM. No battery, and the engine's sound and character are part of the appeal."),
      ("Formula 1 in 2026", "The 2026 F1 rules changed the sport: a 1.6-litre V6 turbo engine plus a much more powerful electric motor, so that about half of the power now comes from electricity.")],
     "The same technology is moving from the race track to the road. The hybrid supercars here are the proof."),
]

FAQS = [
    ("Do electric cars catch fire more than petrol cars?", "Statistics from several countries suggest they catch fire less often per car than petrol cars. When a battery does burn, though, it is harder to put out."),
    ("Are electric cars really better for the planet?", "Over their whole life they usually produce much less carbon than petrol cars, even counting the battery's production, and the gap grows as electricity gets cleaner. Hypercars are built in tiny numbers, so their total effect is small."),
    ("Can I charge at home?", "Yes, with a normal socket (slow) or a wall box (much faster). Most charging is done overnight at home."),
    ("What does a battery cost to replace?", "Many thousands of dollars for an ordinary car, much more for a hypercar. It is rare, as most batteries outlast the car's other parts."),
    ("Why do the quickest cars use 0–100 km/h?", "It is the standard measure around the world outside the USA, where 0–60 mph is used. They are close: 60 mph is 97 km/h."),
]


def build_guide():
    chips = "".join(f'<a href="#{i}">{e(lbl)}</a>' for i, lbl, *_ in CHAPTERS) + '<a href="#records">Records</a><a href="#faq">Questions</a>'
    chapters = []
    for n, (i, lbl, title, intro, items, tip) in enumerate(CHAPTERS, 1):
        cards = "".join(f'<div class="ch-item"><h3>{e(h)}</h3><p>{e(t)}</p></div>' for h, t in items)
        chapters.append(f"""  <section class="chapter" id="{i}">
    <div class="ch-head"><span class="ch-num">{n:02d}</span><h2>{e(title)}</h2></div>
    <p class="ch-intro">{e(intro)}</p>
    <div class="ch-grid">{cards}</div>
    <p class="ch-tip"><b>{T("Good to know")}</b> {e(tip)}</p>
  </section>""")
    recs = "".join(
        f'<a class="rec-card" href="cars/{c["slug"]}.html"><span class="rc-l">{lbl}</span><span class="rc-v">{val(c)}</span>'
        f'<span class="rc-c">{e(c["make"])} {e(c["model"])}</span></a>' for lbl, c, val in ev_records())
    faq = "".join(f'<section><h3>{e(q)}</h3><p>{e(a)}</p></section>' for q, a in FAQS)
    body = f"""<div class="hero guide-hero">
  <div class="wrap">
    <p class="eyebrow">{T("EV guide")}</p>
    <h1>{T("EV guide: how electric cars really work")}</h1>
    <p class="lead">{T("Everything you need to understand the electric cars on this site: how they work, what the numbers mean, how charging and range really behave, and why they are so fast.")}</p>
    <nav class="g-chips" aria-label="{T("EV guide")}">{chips}</nav>
  </div>
</div>
<article class="wrap prose-page guide-page">
{chr(10).join(chapters)}
  <section class="chapter" id="records">
    <div class="ch-head"><span class="ch-num">09</span><h2>Electric records on this site</h2></div>
    <p class="ch-intro">The best electric car on each measure, out of the {sum(c["cat"] == "electric" for c in CARS)} electric hypercars here. Tap one to see the car.</p>
    <div class="rec-grid">{recs}</div>
  </section>
  <section class="chapter" id="faq">
    <div class="ch-head"><span class="ch-num">10</span><h2>Common questions</h2></div>
    <div class="about-faq">{faq}</div>
  </section>
  <p class="g-cta"><a class="btn" href="compare.html">{T("Compare all cars")}</a></p>
</article>"""
    return page(T("EV guide: how electric cars really work · {site}", site=SITE),
                T("A friendly guide to electric cars: how they work, what the specs mean, charging, range, batteries and running costs."), body, "guide.html", "guide")


def build_about():
    counts = {k: sum(c["cat"] == k for c in CARS) for k, _, _ in CATEGORIES}
    tiles = "\n".join(
        f'    <a class="about-tile" href="index.html#{k}"><span class="about-n">{counts[k]}</span>'
        f'<span class="about-t">{T(n)}</span><span class="about-d">{T(d)}</span></a>' for k, n, d in CATEGORIES)
    faq = [
        ("Are the photos real?", "Yes. Every photo is a real photograph of the car, never an AI picture, and it is shown whole, without cropping. The photographer is credited under each photo on its car page."),
        ("Why do some cars show an estimated value instead of a price?", "Many of these cars were never sold in a shop. For rare and classic cars we show what one is worth today, based on recent auction results and reports. Newer cars show their price when new."),
        ("Why does a car show a dash instead of 0–100 or top speed?", "The maker never published that figure, so rather than guess we leave it out."),
        ("Why are the Formula 1 cars different?", "They are not sold, so there is no price. Instead each page shows the team, the drivers and the power unit for the 2026 season."),
        ("Which currencies can I use?", "US dollars, euros, UAE dirhams and Philippine pesos. Use the menu at the top right of any page. Your choice is remembered."),
    ]
    faqs = "\n".join(f'    <section><h3>{T(q)}</h3><p>{T(a)}</p></section>' for q, a in faq)
    body = f"""<div class="hero guide-hero">
  <div class="wrap">
    <p class="eyebrow">{T("About")}</p>
    <h1>{T("About {site}", site=SITE)}</h1>
    <p class="lead">{T("{n} of the world's rarest, fastest and most valuable cars, each with its key specs, a real photo, its price or value, and a short story. Made to be quick to browse and easy to compare.", n=len(CARS))}</p>
  </div>
</div>
<article class="wrap prose-page about-page">
  <h2>{T("What is inside")}</h2>
  <div class="about-tiles">
{tiles}
  </div>
  <h2>{T("How to use the site")}</h2>
  <ol class="about-steps">
    <li><b>{T("Browse or search.")}</b> {T("Pick a section button on the home page, or type a car, brand or country in the search box.")}</li>
    <li><b>{T("Sort.")}</b> {T("Order the cars by price, power, 0–100 or top speed.")}</li>
    <li><b>{T("Open a car.")}</b> {T("Each page has the key specs, price or value, where it is made, how many were built and its story.")}</li>
    <li><b>{T("Compare.")}</b> {T("The Compare page puts every car in one table you can sort by any column.")}</li>
    <li><b>{T("Not sure what a number means?")}</b> {T("The EV guide explains range, kWh, kW, 0–100 and more in plain words.")}</li>
  </ol>
  <h2>{T("Where the numbers come from")}</h2>
  <div class="prose">
    <p>{T("Specs are the makers' published or claimed figures. Prices are rough prices when new; for rare and classic cars we show a rough estimate of what one is worth today. Values given in US dollars are converted to euros. Prices in other currencies use exchange rates from {date}, so treat them as a guide only.", date=T(UPDATED))}</p>
  </div>
  <h2>{T("Questions")}</h2>
  <div class="about-faq">
{faqs}
  </div>
  <p class="g-cta"><a class="btn" href="index.html">{T("Explore all cars")}</a></p>
</article>"""
    return page(T("About · {site}", site=SITE), T("What {site} is, how to use it and where the numbers come from.", site=SITE), body, "about.html", "about")


def clean_links(text):
    """Internal links without .html (GitHub Pages serves cars/foo for cars/foo.html); index.html becomes the folder."""
    def fix(m):
        url = m.group(1)
        if url.startswith(("http:", "https:", "//", "mailto:")):
            return m.group(0)
        url = re.sub(r"(^|/)index\.html", r"\1", url)
        if url == "" or url.startswith("#") and "index.html" in m.group(1):
            url = "./" + url
        url = re.sub(r"\.html(?=$|#|\?)", "", url)
        return f'href="{url or "./"}"'
    return re.sub(r'href="([^"]*)"', fix, text)


def write(path, text):
    if path.endswith(".html"):
        text = clean_links(text)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    global L
    for code, _, _, fold in LANGS:
        L = code
        write(fold + "index.html", build_index())
        write(fold + "compare.html", build_compare())
        write(fold + "guide.html", build_guide())
        write(fold + "about.html", build_about())
        for dn in DRIVERS:
            write(f"{fold}drivers/{driver_slug(dn)}.html", build_driver(dn))
        for i, c in enumerate(CARS):
            write(f"{fold}cars/{c['slug']}.html", build_car(i, c))
    print(f"Built {len(CARS)} car pages + 4 main pages in {len(LANGS)} languages.")
    if MISSING:
        allm = sorted(set().union(*MISSING.values()))
        with open(os.path.join(TOOLS, "translations", "_missing.json"), "w", encoding="utf-8") as f:
            json.dump({k: sorted(v) for k, v in MISSING.items()}, f, ensure_ascii=False, indent=1)
        print(f"Still in English: {len(allm)} texts (listed in _tools/translations/_missing.json)")


if __name__ == "__main__":
    main()
