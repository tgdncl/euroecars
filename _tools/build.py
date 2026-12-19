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
    <p class="small">{T("Specs are the makers' published or claimed figures. Prices are rough prices when new or, for rare and classic cars, rough estimates of what they are worth today, converted to euros where needed.")} {T("Prices in other currencies use exchange rates from {date}.", date=T(UPDATED))} {T('Photos from <a href="https://commons.wikimedia.org">Wikimedia Commons</a>, credited on each page and on the <a href="{about}">About</a> page.', about=here + "about.html#credits")} {T("Last updated {date}.", date=T(UPDATED))}</p>
  </div>
</footer>
<script src="{up}js/site.js"></script>
</body>
</html>
"""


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
                 page=e(p["page"]), name=name, author=e(p["author"]), lic_url=LICENSES[p["license"]], lic=p["license"])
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
    label = "Value today" if c["price_label"] == "Estimated value" else "Price new"
    return f'<span class="pl">{T(label)}</span><span class="pv">{eur(c["price_eur"])}</span>'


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
    <p class="car-tag">{e(T(c['tagline']))}</p>
    <ul class="mini-specs">
      {minis}
    </ul>
    <p class="car-price">{price_line(c)}</p>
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
    <div class="cat-head"><h2>{T(n)}</h2><p>{T(d)} <span class="cat-count">{T("{n} cars", n=sum(c['cat'] == k for c in CARS))}</span></p></div>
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
            spec(T("Price"), e(T("Not for sale")), T("Teams don't sell their current cars")),
        ])
    pv = (eur(c["price_eur"]) if c["price_eur"] is not None else f'<span>{e(T(c["price_note"].capitalize()))}</span>')
    hint = T(c["price_note"].capitalize()) if c["price_eur"] is not None else ""
    if c["price_label"] == "Estimated value":
        hint = (hint + ". " if hint else "") + T("What one is worth today, roughly")

    def v(x, unit):
        return f'{nf(x)} <span>{T(unit)}</span>' if x is not None else f'<span>{T("not published")}</span>'
    return "".join([
        spec(T(c["price_label"]), pv, hint),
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
            spec(T("Price when new"), eur(c["price_eur"]), pn),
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
      <p class="lead">{e(T(c['tagline']))}</p>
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
  <h2>{T("About the {name}", name=e(name))}</h2>
  <div class="prose">{about}</div>
  <nav class="pager">
    <a href="{prev_c['slug']}.html"><span class="sep">‹</span> {e(prev_c['make'])} {e(prev_c['model'])}</a>
    <a href="../compare.html">{T("Compare all cars")}</a>
    <a href="{next_c['slug']}.html">{e(next_c['make'])} {e(next_c['model'])} <span class="sep">›</span></a>
  </nav>
</article>"""
    return page(T("{name} · price, specs & story · {site}", name=name, site=SITE),
                T("{name}: price, power, 0-100, top speed and the story behind it.", name=name),
                body, f"cars/{c['slug']}.html")


def build_compare():
    def td(x, text):
        return f'<td data-v="{x if x is not None else -1}">{text if x is not None else T("n/a")}</td>'
    rows = "\n".join(
        f"""<tr><td><a href="cars/{c['slug']}.html">{e(c['make'])} {e(c['model'])}</a></td>"""
        + f'<td data-v="{CAT_ORDER[c["cat"]]}">{e(T(CAT_NAME[c["cat"]]))}</td>'
        + td(c["price_eur"], eur(c["price_eur"]))
        + td(c["power_kw"], hp_text(c))
        + td(c["accel"], f"{e(accel(c))} {T('s')}")
        + td(c["top_kmh"], num(c["top_kmh"], "km/h"))
        + f"<td>{e(T(c['engine']))}</td>"
        + f"<td>{e(T(c['units']))}</td></tr>"
        for c in CARS if c["cat"] != "f1")
    body = f"""<section class="wrap">
  <h1>{T("Compare exotic cars")}</h1>
  <p class="lead">{T("Tap a column heading to sort. Tap a car to see its full page.")}</p>
  <div class="table-wrap">
  <table class="compare" id="compare">
    <thead><tr><th>{T("Car")}</th><th data-sort data-asc>{T("Section")}</th><th data-sort>{T("Price / value")}</th><th data-sort>{T("Power")}</th><th data-sort data-asc>0–100</th><th data-sort>{T("Top speed")}</th><th>{T("Engine")}</th><th>{T("How many made")}</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
</section>"""
    return page(T("Compare exotic cars · {site}", site=SITE),
                T("Compare price, power, 0-100 and top speed of the world's most exotic cars."),
                body, "compare.html", "compare")


GUIDE = [
    ("Range (km)", "How far the car can go on a full battery. Each page says which test the number comes from: <strong>WLTP</strong> (Europe), <strong>EPA</strong> (USA, usually the most realistic), <strong>CLTC</strong> (China, usually optimistic) or the maker's own claim. Driven hard, a hypercar goes much less far."),
    ("Battery (kWh)", "The size of the \"fuel tank\". A kilowatt-hour (kWh) is a unit of energy. Bigger battery usually means more range, but also a heavier and more expensive car."),
    ("Power (hp / kW)", "How strong the motor is. We show horsepower (hp) because most people know it, with kilowatts (kW) underneath. 1 kW is about 1.34 hp."),
    ("0–100 km/h (seconds)", "How many seconds the car takes to go from standing still to 100 km/h. Lower is quicker. Electric cars feel fast because all their pulling power is there instantly."),
    ("Fast charging (kW)", "The highest speed the car can charge at a public fast charger (the big ones at motorway stops, called DC chargers). Higher is faster. At home you'll usually charge much slower, overnight, which is cheaper and kinder to the battery."),
    ("Fast charge time", "Roughly how long a fast charge takes, usually from 10% to 80%. Charging slows down near full, so most people stop around 80% on trips."),
    ("Price when new", "A rough price for the car when new, in euros. Where a car was sold in dollars, pounds or yuan we converted it. Many of these cars were sold out before they were built, and resale prices can be much higher. Use the currency menu at the top to see prices in pesos, dirhams or dollars."),
    ("How many made", "Hypercars are often built in tiny, numbered series. Fewer cars usually means a higher price and a car that keeps its value better."),
    ("Specs shown for", "Most cars come in several versions (battery sizes, one or two motors). Each car page says which version the numbers are for."),
]


GUIDE_TAGS = ["km", "kWh", "hp · kW", "0–100", "kW", "min", "€", "№", "i"]


def build_guide():
    cards = "\n".join(
        f'    <section id="g{n}"><span class="g-num">{n:02d}</span><span class="g-tag">{t}</span>'
        f'<h2>{T(h)}</h2><p>{T(p)}</p></section>'
        for n, ((h, p), t) in enumerate(zip(GUIDE, GUIDE_TAGS), 1))
    chips = "".join(f'<a href="#g{n}">{T(h)}</a>' for n, (h, _) in enumerate(GUIDE, 1))
    body = f"""<div class="hero guide-hero">
  <div class="wrap">
    <p class="eyebrow">{T("EV guide")}</p>
    <h1>{T("EV guide: what the numbers mean")}</h1>
    <p class="lead">{T("New to electric cars? Here is every spec on this site in plain words.")}</p>
    <nav class="g-chips" aria-label="{T("EV guide")}">{chips}</nav>
  </div>
</div>
<article class="wrap prose-page guide-page">
  <div class="guide-grid">
{cards}
  </div>
  <p class="g-cta"><a class="btn" href="compare.html">{T("Compare all cars")}</a></p>
</article>"""
    return page(T("EV guide: what the numbers mean · {site}", site=SITE),
                T("A simple explanation of electric car specs: range, kWh, kW, charging."), body, "guide.html", "guide")


def build_about():
    credits = "\n".join(
        f"<li>{turntable_credit(c, main_shot(c)) if main_shot(c) else credit(c)}.</li>" for c in CARS
        if main_shot(c) or c.get("img"))
    body = f"""<article class="wrap prose-page">
  <h1>{T("About {site}", site=SITE)}</h1>
  <div class="prose">
    <p>{T("{site} is a simple, friendly knowledge base of the world's most exotic and expensive cars: electric hypercars, ultra-rare one-offs, legendary classics, today's supercars and the 2026 Formula 1 cars. Every car gets one page with its key specs, a real photo and a short story, written so anyone can understand it.", site=SITE)}</p>
    <p>{T("The numbers come from the makers' published or claimed figures. Prices are rough prices when new; for rare and classic cars we show a rough estimate of what one is worth today, based on recent sales. Values given in US dollars are converted to euros. Some of these cars were made in tiny numbers, so details can differ from car to car.")}</p>
    <p>{T("Prices in pesos, dirhams and US dollars are converted from euros using exchange rates from {date}, so they are a rough guide only.", date=T(UPDATED))}</p>
  </div>
  <h2 id="credits">{T("Photo credits")}</h2>
  <p class="muted">{T("All photos are from Wikimedia Commons and are shared under Creative Commons licences, which allow reuse with credit. Click a link to see the original photo and its licence.")}</p>
  <ul class="credits">
{credits}
  </ul>
  <p class="muted small">{T("Logo: designed for {site}.", site=SITE)}</p>
</article>"""
    return page(T("About · {site}", site=SITE), T("About {site} and photo credits.", site=SITE), body, "about.html", "about")


def write(path, text):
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
