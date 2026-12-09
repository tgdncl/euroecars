#!/usr/bin/env python3
"""Builds the HTML pages of euroecars.com from the car list in cars.py.

You only need this when you add or change a car. The finished site is the
plain HTML files in the main folder, which can be uploaded as they are.

    python3 _tools/build.py
"""
import html
import re
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cars import CARS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "euroecars"
UPDATED = "December 2026"

e = html.escape


def hp(kw):
    return round(kw * 1.341)


def eur(n):
    return "€" + f"{n:,}".replace(",", " ")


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
    <p>A friendly guide to famous electric cars in Europe.</p>
    <p class="small">Specs are for the version named on each page and come from manufacturer figures (WLTP range). Prices are rough starting prices when new and change often. Always check with a dealer before buying. Photos from <a href="https://commons.wikimedia.org">Wikimedia Commons</a>, credited on each page and on the <a href="{up}about.html#credits">About</a> page. Last updated {UPDATED}.</p>
  </div>
</footer>
<script src="{up}js/site.js"></script>
</body>
</html>
"""


def credit(c):
    lic = c["img_license"]
    lic_url = {"CC BY-SA 4.0": "https://creativecommons.org/licenses/by-sa/4.0/",
               "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/"}[lic]
    return (f'Photo: <a href="{e(c["img_page"])}">{e(c["make"])} {e(c["model"])}</a> by {e(c["img_author"])}, '
            f'<a href="{lic_url}">{lic}</a>, via Wikimedia Commons')


def card(c):
    name = f'{c["make"]} {c["model"]}'
    return f"""<a class="car-card" href="cars/{c['slug']}.html" data-name="{e(name.lower())} {e(c['type'].lower())} {e(c['country'].lower())}"
   data-range="{c['range_km']}" data-price="{c['price_eur']}" data-accel="{c['accel']}" data-power="{c['power_kw']}">
  <div class="car-img"><img src="{e(c['img'])}" alt="{e(name)}" loading="lazy"></div>
  <div class="car-body">
    <p class="car-make">{e(c['make'])} · {e(c['country'])}</p>
    <h3>{e(c['model'])}</h3>
    <p class="car-tag">{e(c['tagline'])}</p>
    <ul class="mini-specs">
      <li><span>{c['range_km']} km</span>range</li>
      <li><span>{c['accel']} s</span>0–100</li>
      <li><span>{hp(c['power_kw'])} hp</span>power</li>
    </ul>
    <p class="car-price">from about {eur(c['price_eur'])}</p>
  </div>
</a>"""


def build_index():
    cards = "\n".join(card(c) for c in CARS)
    longest = max(CARS, key=lambda c: c["range_km"])
    fastest = min(CARS, key=lambda c: c["accel"])
    cheapest = min(CARS, key=lambda c: c["price_eur"])
    body = f"""<section class="hero">
  <div class="wrap">
    <p class="eyebrow">The electric car knowledge base</p>
    <h1>Famous electric cars of Europe, <span>explained simply.</span></h1>
    <p class="lead">Range, battery, power, charging speed and price for {len(CARS)} of the most popular and iconic EVs on European roads, side by side.</p>
    <div class="hero-facts">
      <a href="cars/{longest['slug']}.html"><span>{longest['range_km']} km</span>Longest range · {e(longest['make'])} {e(longest['model'])}</a>
      <a href="cars/{fastest['slug']}.html"><span>{fastest['accel']} s</span>Quickest 0–100 · {e(fastest['make'])} {e(fastest['model'])}</a>
      <a href="cars/{cheapest['slug']}.html"><span>{eur(cheapest['price_eur'])}</span>Lowest price · {e(cheapest['make'])} {e(cheapest['model'])}</a>
    </div>
  </div>
</section>
<section class="wrap">
  <div class="toolbar">
    <input id="search" type="search" placeholder="Search a car, brand or country…" aria-label="Search cars">
    <label>Sort by
      <select id="sort">
        <option value="">Our pick</option>
        <option value="range">Longest range</option>
        <option value="price">Lowest price</option>
        <option value="accel">Fastest 0–100</option>
        <option value="power">Most power</option>
      </select>
    </label>
  </div>
  <div class="car-grid" id="car-grid">
{cards}
  </div>
  <p id="no-results" class="muted" hidden>No cars match that search.</p>
</section>"""
    return page(f"{SITE} · Famous electric cars of Europe",
                "A simple knowledge base of famous electric cars in Europe with specs, photos and comparisons.",
                body, 0, "home")


def spec(label, value, hint=""):
    h = f'<small>{e(hint)}</small>' if hint else ""
    return f'<div class="spec"><p class="spec-label">{e(label)}</p><p class="spec-value">{value}</p>{h}</div>'


def charge_value(c):
    m = re.match(r"about (\d+) min", c["charge_time"])
    return f'{m.group(1)} <span>min</span>' if m else e(c["charge_time"])


def charge_hint(c):
    m = re.search(r"\((.+)\)", c["charge_time"])
    return f"Roughly, to charge from {m.group(1)} at a fast charger" if m else ""


def build_car(i, c):
    name = f'{c["make"]} {c["model"]}'
    prev_c = CARS[i - 1]
    next_c = CARS[(i + 1) % len(CARS)]
    specs = "".join([
        spec("Range (WLTP)", f'{c["range_km"]} <span>km</span>', "Official test figure; real-life range is usually a bit lower"),
        spec("Battery", f'{c["battery_kwh"]} <span>kWh</span>', "Usable capacity; like the size of the fuel tank"),
        spec("Power", f'{hp(c["power_kw"])} <span>hp</span>', f'{c["power_kw"]} kW'),
        spec("0–100 km/h", f'{c["accel"]} <span>s</span>', "How quickly it accelerates"),
        spec("Top speed", f'{c["top_kmh"]} <span>km/h</span>'),
        spec("Fast charging", f'{c["dc_kw"]} <span>kW</span>', "Peak speed at a public DC fast charger"),
        spec("Fast charge time", charge_value(c), charge_hint(c)),
        spec("Price from", f'{eur(c["price_eur"])}', "Rough starting price when new"),
    ])
    about = "".join(f"<p>{e(p)}</p>" for p in c["about"])
    body = f"""<article class="wrap car-page">
  <p class="crumbs"><a href="../index.html">All cars</a> › {e(name)}</p>
  <div class="car-hero">
    <figure>
      <img src="{e(c['img'])}" alt="{e(name)}">
      <figcaption>{credit(c)}</figcaption>
    </figure>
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
    return page(f"{name} · specs, range & price · {SITE}",
                f"{name}: range, battery, power, 0-100, charging and price, explained simply.",
                body, 1)


def build_compare():
    rows = "\n".join(
        f"""<tr><td><a href="cars/{c['slug']}.html">{e(c['make'])} {e(c['model'])}</a></td>
<td data-v="{c['range_km']}">{c['range_km']} km</td><td data-v="{c['battery_kwh']}">{c['battery_kwh']} kWh</td>
<td data-v="{c['power_kw']}">{hp(c['power_kw'])} hp</td><td data-v="{c['accel']}">{c['accel']} s</td>
<td data-v="{c['dc_kw']}">{c['dc_kw']} kW</td><td data-v="{c['price_eur']}">{eur(c['price_eur'])}</td></tr>"""
        for c in CARS)
    body = f"""<section class="wrap">
  <h1>Compare electric cars</h1>
  <p class="lead">Tap a column heading to sort. Tap a car to see its full page.</p>
  <div class="table-wrap">
  <table class="compare" id="compare">
    <thead><tr><th>Car</th><th data-sort>Range</th><th data-sort>Battery</th><th data-sort>Power</th><th data-sort data-asc>0–100</th><th data-sort>Fast charging</th><th data-sort data-asc>Price from</th></tr></thead>
    <tbody>
{rows}
    </tbody>
  </table>
  </div>
</section>"""
    return page(f"Compare electric cars · {SITE}", "Compare range, battery, power, charging and price of famous European EVs.",
                body, 0, "compare")


def build_guide():
    body = """<article class="wrap prose-page">
  <h1>EV guide: what the numbers mean</h1>
  <p class="lead">New to electric cars? Here is every spec on this site in plain words.</p>
  <div class="guide-grid">
    <section><h2>Range (km)</h2><p>How far the car can go on a full battery. We show the official <strong>WLTP</strong> figure, the standard test used in Europe. In real life, expect about 10–20% less, and a bit less again on cold winter days or fast motorways.</p></section>
    <section><h2>Battery (kWh)</h2><p>The size of the "fuel tank". A kilowatt-hour (kWh) is a unit of energy. Bigger battery usually means more range, but also a heavier and more expensive car.</p></section>
    <section><h2>Power (hp / kW)</h2><p>How strong the motor is. We show horsepower (hp) because most people know it, with kilowatts (kW) underneath. 1 kW is about 1.34 hp.</p></section>
    <section><h2>0–100 km/h (seconds)</h2><p>How many seconds the car takes to go from standing still to 100 km/h. Lower is quicker. Electric cars feel fast because all their pulling power is there instantly.</p></section>
    <section><h2>Fast charging (kW)</h2><p>The highest speed the car can charge at a public fast charger (the big ones at motorway stops, called DC chargers). Higher is faster. At home you'll usually charge much slower, overnight, which is cheaper and kinder to the battery.</p></section>
    <section><h2>Fast charge time</h2><p>Roughly how long a fast charge takes, usually from 10% to 80%. Charging slows down near full, so most people stop around 80% on trips.</p></section>
    <section><h2>Price from</h2><p>A rough starting price for the car when new, for the cheapest version, in euros. Prices vary by country, change often, and government incentives can lower them.</p></section>
    <section><h2>Specs shown for</h2><p>Most cars come in several versions (battery sizes, one or two motors). Each car page says which version the numbers are for.</p></section>
  </div>
</article>"""
    return page(f"EV guide: what the numbers mean · {SITE}", "A simple explanation of electric car specs: range, kWh, kW, charging.",
                body, 0, "guide")


def build_about():
    credits = "\n".join(f"<li>{credit(c)}.</li>" for c in CARS)
    body = f"""<article class="wrap prose-page">
  <h1>About {SITE}</h1>
  <div class="prose">
    <p>{SITE} is a simple, friendly knowledge base of famous electric cars in Europe. Every car gets one page with its key specs, a photo and a short story, written so anyone can understand it.</p>
    <p>The numbers come from manufacturers' published figures for the version named on each page. Range is the official WLTP figure. Prices are rough starting prices and change often, so please check with a dealer before you buy.</p>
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
