#!/usr/bin/env python3
"""Builds the HTML pages of euroecars.com from the car list in cars.py.

You only need this when you add or change a car. The finished site is the
plain HTML files in the main folder, which can be uploaded as they are.

    python3 _tools/build.py
"""
import html
import json
import re
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cars import CARS  # noqa: E402

# Photos of each car from several sides, cut out by _tools/cutout.py
with open(os.path.join(os.path.dirname(__file__), "turntable.json"), encoding="utf-8") as _f:
    TURNTABLE = json.load(_f)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "euroecars"
UPDATED = "December 2026"

e = html.escape


def hp(kw):
    return round(kw * 1.341)


def eur(n):
    if n >= 1000000:
        m = n / 1000000
        return f"€{m:.1f}".rstrip("0").rstrip(".") + " million"
    return "€" + f"{n:,}"


def num(v, unit):
    return f"{v:g} {unit}" if v is not None else "n/a"


def accel(c):
    return c.get("accel_text") or f'{c["accel"]:g}'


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
}


def page(title, desc, body, depth=0, active=""):
    up = "../" * depth
    nav = [("index.html", "All cars", "home"), ("compare.html", "Compare", "compare"),
           ("guide.html", "EV guide", "guide"), ("about.html", "About", "about")]
    links = "".join(
        f'<a href="{up}{h}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for h, t, k in nav)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="{up}favicon.ico" sizes="any">
<link rel="icon" href="{up}images/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="32x32" href="{up}favicon-32x32.png">
<link rel="apple-touch-icon" href="{up}apple-touch-icon.png">
<link rel="manifest" href="{up}site.webmanifest">
<meta name="theme-color" content="#123A44">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://euroecars.com/euroecars-share-image.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}css/style.css">
</head>
<body>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{up}index.html"><img src="{up}images/logo.svg" alt="{SITE}" width="722" height="200"></a>
    <nav class="main-nav">{links}</nav>
  </div>
</header>
<main>
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <img class="footer-logo" src="{up}images/logo-white.svg" alt="{SITE}" width="722" height="200">
    <p>A friendly guide to the world's most exotic electric cars.</p>
    <p class="small">Specs are the makers' published or claimed figures for the version named on each page. Prices are rough prices when new, converted to euros where needed, and many of these cars were made in tiny numbers or sold by invitation only. Photos from <a href="https://commons.wikimedia.org">Wikimedia Commons</a>, credited on each page and on the <a href="{up}about.html#credits">About</a> page. Last updated {UPDATED}.</p>
  </div>
</footer>
<script src="{up}js/site.js"></script>
</body>
</html>
"""


def credit(c):
    lic = c["img_license"]
    lic_url = LICENSES[lic]
    return (f'Photo: <a href="{e(c["img_page"])}">{e(c["make"])} {e(c["model"])}</a> by {e(c["img_author"])}, '
            f'<a href="{lic_url}">{lic}</a>, via Wikimedia Commons')


def cutouts(c):
    """The cut-out photos that exist for this car, in turning order."""
    out = []
    for n, p in enumerate(TURNTABLE.get(c["slug"], []), 1):
        rel = f"images/cars/{c['slug']}/{n}.webp"
        if not p.get("skip") and os.path.exists(os.path.join(ROOT, rel)):
            out.append((rel, p))
    return out


def turntable_credit(c, shots):
    parts = []
    for n, (_, p) in enumerate(shots, 1):
        parts.append(f'<a href="{e(p["page"])}">{n}</a> {e(p["author"])} '
                     f'(<a href="{LICENSES[p["license"]]}">{p["license"]}</a>)')
    return (f'Photos of the {e(c["make"])} {e(c["model"])} from Wikimedia Commons, car cut out from the background: '
            + "; ".join(parts))


def card_img(c, name):
    shots = cutouts(c)
    if shots:
        return f'<span class="studio"><img src="{shots[0][0]}" alt="{e(name)}" loading="lazy"></span>'
    return framed_img(c, c['img'].replace('/1920px-', '/960px-'), name, lazy=True)


def card(c):
    name = f'{c["make"]} {c["model"]}'
    return f"""<a class="car-card" href="cars/{c['slug']}.html" data-name="{e(name.lower())} {e(c['type'].lower())} {e(c['country'].lower())}"
   data-price="{c['price_eur']}" data-accel="{c['accel']}" data-power="{c['power_kw']}" data-top="{c['top_kmh'] or 0}">
  <div class="car-img">{card_img(c, name)}</div>
  <div class="car-body">
    <p class="car-make">{e(c['make'])} · {e(c['country'])}</p>
    <h3>{e(c['model'])}</h3>
    <p class="car-tag">{e(c['tagline'])}</p>
    <ul class="mini-specs">
      <li><span>{hp(c['power_kw']):,} hp</span>power</li>
      <li><span>{e(accel(c))} s</span>0–100</li>
      <li><span>{num(c['top_kmh'], 'km/h')}</span>top speed</li>
    </ul>
    <p class="car-price">about {eur(c['price_eur'])}</p>
  </div>
</a>"""


def build_index():
    cards = "\n".join(card(c) for c in CARS)
    priciest = max(CARS, key=lambda c: c["price_eur"])
    fastest = min(CARS, key=lambda c: c["accel"])
    strongest = max(CARS, key=lambda c: c["power_kw"])
    body = f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">The electric hypercar knowledge base</p>
    <h1>The world's most exotic electric cars, <span>explained simply.</span></h1>
    <p class="lead">{len(CARS)} of the rarest, fastest and most expensive electric cars ever made, from €200,000 grand tourers to €2.5 million hypercars. Real photos, key specs and the story behind each one.</p>
    <div class="hero-facts">
      <a href="cars/{priciest['slug']}.html"><span>{eur(priciest['price_eur'])}</span>Most expensive · {e(priciest['make'])} {e(priciest['model'])}</a>
      <a href="cars/{fastest['slug']}.html"><span>{e(accel(fastest))} s</span>Quickest 0–100 · {e(fastest['make'])} {e(fastest['model'])}</a>
      <a href="cars/{strongest['slug']}.html"><span>{hp(strongest['power_kw']):,} hp</span>Most powerful · {e(strongest['make'])} {e(strongest['model'])}</a>
    </div>
  </div>
</section>
<section class="wrap">
  <div class="toolbar">
    <input id="search" type="search" placeholder="Search a car, brand or country…" aria-label="Search cars">
    <label>Sort by
      <select id="sort">
        <option value="">Most expensive</option>
        <option value="accel">Quickest 0–100</option>
        <option value="power">Most powerful</option>
        <option value="top">Highest top speed</option>
        <option value="cheap">Lowest price</option>
      </select>
    </label>
  </div>
  <div class="car-grid" id="car-grid">
{cards}
  </div>
  <p id="no-results" class="muted" hidden>No cars match that search.</p>
</section>"""
    return page(f"{SITE} · The world's most exotic electric cars",
                "A simple knowledge base of the world's most exotic and expensive electric cars, with real photos, specs and stories.",
                body, 0, "home")


def spec(label, value, hint=""):
    h = f'<small>{e(hint)}</small>' if hint else ""
    return f'<div class="spec"><p class="spec-label">{e(label)}</p><p class="spec-value">{value}</p>{h}</div>'


def charge_value(c):
    m = re.match(r"about (\d+) min", c["charge_time"])
    return f'{m.group(1)} <span>min</span>' if m else e(c["charge_time"])


def charge_hint(c):
    m = re.search(r"\((.+)\)", c["charge_time"])
    if not m:
        return ""
    if m.group(1) == "full":
        return "Roughly, for a full charge at a fast charger"
    return f"Roughly, to charge from {m.group(1)} at a fast charger"


def build_car(i, c):
    name = f'{c["make"]} {c["model"]}'
    prev_c = CARS[i - 1]
    next_c = CARS[(i + 1) % len(CARS)]
    def v(x, unit):
        return f'{x:g} <span>{unit}</span>' if x is not None else '<span>not published</span>'
    rn = c["range_note"]
    rhint = {"WLTP": "European WLTP test", "EPA": "US EPA test", "CLTC": "Chinese CLTC test (usually optimistic)",
             "claimed": "Maker's claim"}[rn] + "; real-life range is usually lower"
    specs = "".join([
        spec("Price when new", eur(c["price_eur"]), c["price_note"].capitalize()),
        spec("Power", f'{hp(c["power_kw"]):,} <span>hp</span>', f'{c["power_kw"]:,} kW'),
        spec("0–100 km/h", f'{e(accel(c))} <span>s</span>', "How quickly it accelerates"),
        spec("Top speed", v(c["top_kmh"], "km/h")),
        spec("Range", v(c["range_km"], "km"), rhint),
        spec("Battery", v(c["battery_kwh"], "kWh"), "Like the size of the fuel tank"),
        spec("Fast charging", v(c["dc_kw"], "kW"), "Peak charging speed" if c["dc_kw"] else ""),
        spec("How many made", e(c["units"])),
    ] + ([spec("Fast charge time", charge_value(c), charge_hint(c))] if c["charge_time"] else []))
    about = "".join(f"<p>{e(p)}</p>" for p in c["about"])
    shots = cutouts(c)
    if len(shots) > 1:
        frames = "".join(
            f'<img src="../{rel}" alt="{e(name)}, view {n} of {len(shots)}"{" class=\"on\"" if n == 1 else ""} draggable="false">'
            for n, (rel, _) in enumerate(shots, 1))
        dots = "".join(f'<span{" class=\"on\"" if n == 1 else ""}></span>' for n in range(1, len(shots) + 1))
        hero = f"""<figure>
      <div class="turntable" tabindex="0" role="slider" aria-label="Turn the {e(name)}: drag, or use the arrow keys"
           aria-valuemin="1" aria-valuemax="{len(shots)}" aria-valuenow="1">
        <div class="studio tt-stage">{frames}</div>
        <button type="button" class="tt-btn tt-prev" aria-label="Turn left">‹</button>
        <button type="button" class="tt-btn tt-next" aria-label="Turn right">›</button>
        <p class="tt-hint"><span aria-hidden="true">⟲</span> Drag to turn the car</p>
        <div class="tt-dots" aria-hidden="true">{dots}</div>
      </div>
      <figcaption>{turntable_credit(c, shots)}</figcaption>
    </figure>"""
    elif shots:
        hero = f"""<figure>
      <div class="studio"><img src="../{shots[0][0]}" alt="{e(name)}"></div>
      <figcaption>{turntable_credit(c, shots)}</figcaption>
    </figure>"""
    else:
        hero = f"""<figure>
      <a href="{e(c['img_page'])}" title="See the original full-size photo">{framed_img(c, c['img'], name)}</a>
      <figcaption>{credit(c)}</figcaption>
    </figure>"""
    body = f"""<article class="wrap car-page">
  <p class="crumbs"><a href="../index.html">All cars</a> › {e(name)}</p>
  <div class="car-hero">
    {hero}
    <div class="car-intro">
      <p class="car-make">{e(c['make'])} · {e(c['country'])}</p>
      <h1>{e(c['model'])}</h1>
      <p class="lead">{e(c['tagline'])}</p>
      <dl class="facts">
        <dt>Body style</dt><dd>{e(c['type'])}</dd>
        <dt>Made</dt><dd>{e(c['years'])}</dd>
        <dt>Built in</dt><dd>{e(c['built'])}</dd>
        <dt>Specs shown for</dt><dd>{e(c['version'])}</dd>
      </dl>
    </div>
  </div>
  <h2>Key specs</h2>
  <div class="spec-grid">{specs}</div>
  <h2>About the {e(name)}</h2>
  <div class="prose">{about}</div>
  <nav class="pager">
    <a href="{prev_c['slug']}.html">‹ {e(prev_c['make'])} {e(prev_c['model'])}</a>
    <a href="../compare.html">Compare all cars</a>
    <a href="{next_c['slug']}.html">{e(next_c['make'])} {e(next_c['model'])} ›</a>
  </nav>
</article>"""
    return page(f"{name} · price, specs & story · {SITE}",
                f"{name}: price, power, 0-100, top speed, range and the story behind it, explained simply.",
                body, 1)


def build_compare():
    def td(x, text):
        return f'<td data-v="{x if x is not None else -1}">{text if x is not None else "n/a"}</td>'
    rows = "\n".join(
        f"""<tr><td><a href="cars/{c['slug']}.html">{e(c['make'])} {e(c['model'])}</a></td>"""
        + td(c["price_eur"], eur(c["price_eur"]))
        + td(c["power_kw"], f"{hp(c['power_kw']):,} hp")
        + td(c["accel"], f"{e(accel(c))} s")
        + td(c["top_kmh"], f"{c['top_kmh']} km/h")
        + td(c["range_km"], f"{c['range_km']} km")
        + td(c["battery_kwh"], f"{c['battery_kwh'] or 0:g} kWh")
        + f"<td>{e(c['units'])}</td></tr>"
        for c in CARS)
    body = f"""<section class="wrap">
  <h1>Compare exotic electric cars</h1>
  <p class="lead">Tap a column heading to sort. Tap a car to see its full page.</p>
  <div class="table-wrap">
  <table class="compare" id="compare">
    <thead><tr><th>Car</th><th data-sort>Price</th><th data-sort>Power</th><th data-sort data-asc>0–100</th><th data-sort>Top speed</th><th data-sort>Range</th><th data-sort>Battery</th><th>How many made</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
</section>"""
    return page(f"Compare exotic electric cars · {SITE}", "Compare price, power, 0-100, top speed and range of the world's most exotic electric cars.",
                body, 0, "compare")


def build_guide():
    body = """<article class="wrap prose-page">
  <h1>EV guide: what the numbers mean</h1>
  <p class="lead">New to electric cars? Here is every spec on this site in plain words.</p>
  <div class="guide-grid">
    <section><h2>Range (km)</h2><p>How far the car can go on a full battery. Each page says which test the number comes from: <strong>WLTP</strong> (Europe), <strong>EPA</strong> (USA, usually the most realistic), <strong>CLTC</strong> (China, usually optimistic) or the maker's own claim. Driven hard, a hypercar goes much less far.</p></section>
    <section><h2>Battery (kWh)</h2><p>The size of the "fuel tank". A kilowatt-hour (kWh) is a unit of energy. Bigger battery usually means more range, but also a heavier and more expensive car.</p></section>
    <section><h2>Power (hp / kW)</h2><p>How strong the motor is. We show horsepower (hp) because most people know it, with kilowatts (kW) underneath. 1 kW is about 1.34 hp.</p></section>
    <section><h2>0–100 km/h (seconds)</h2><p>How many seconds the car takes to go from standing still to 100 km/h. Lower is quicker. Electric cars feel fast because all their pulling power is there instantly.</p></section>
    <section><h2>Fast charging (kW)</h2><p>The highest speed the car can charge at a public fast charger (the big ones at motorway stops, called DC chargers). Higher is faster. At home you'll usually charge much slower, overnight, which is cheaper and kinder to the battery.</p></section>
    <section><h2>Fast charge time</h2><p>Roughly how long a fast charge takes, usually from 10% to 80%. Charging slows down near full, so most people stop around 80% on trips.</p></section>
    <section><h2>Price when new</h2><p>A rough price for the car when new, in euros. Where a car was sold in dollars, pounds or yuan we converted it. Many of these cars were sold out before they were built, and resale prices can be much higher.</p></section>
    <section><h2>How many made</h2><p>Hypercars are often built in tiny, numbered series. Fewer cars usually means a higher price and a car that keeps its value better.</p></section>
    <section><h2>Specs shown for</h2><p>Most cars come in several versions (battery sizes, one or two motors). Each car page says which version the numbers are for.</p></section>
  </div>
</article>"""
    return page(f"EV guide: what the numbers mean · {SITE}", "A simple explanation of electric car specs: range, kWh, kW, charging.",
                body, 0, "guide")


def build_about():
    credits = "\n".join(
        f"<li>{turntable_credit(c, cutouts(c)) if cutouts(c) else credit(c)}.</li>" for c in CARS)
    body = f"""<article class="wrap prose-page">
  <h1>About {SITE}</h1>
  <div class="prose">
    <p>{SITE} is a simple, friendly knowledge base of the world's most exotic and expensive electric cars. Every car gets one page with its key specs, a real photo and a short story, written so anyone can understand it.</p>
    <p>The numbers come from the makers' published or claimed figures for the version named on each page. Prices are rough prices when new, converted to euros where needed. Some of these cars were made in tiny numbers, so details can differ from car to car.</p>
  </div>
  <h2 id="credits">Photo credits</h2>
  <p class="muted">All photos are from Wikimedia Commons and are shared under Creative Commons licences, which allow reuse with credit. Click a link to see the original photo and its licence.</p>
  <ul class="credits">
{credits}
  </ul>
  <p class="muted small">Logo: designed for {SITE}.</p>
</article>"""
    return page(f"About · {SITE}", f"About {SITE} and photo credits.", body, 0, "about")


def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    write("index.html", build_index())
    write("compare.html", build_compare())
    write("guide.html", build_guide())
    write("about.html", build_about())
    for i, c in enumerate(CARS):
        write(f"cars/{c['slug']}.html", build_car(i, c))
    print(f"Built {len(CARS)} car pages + 4 main pages.")


if __name__ == "__main__":
    main()
