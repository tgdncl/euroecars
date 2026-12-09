# euroecars.com

A simple knowledge base of the world's most exotic and expensive electric cars: one page per car with
its key specs (price, power, 0–100, top speed, range, battery, how many were made), a real photo and a short story,
plus a sortable comparison table and a plain-language "EV guide".

## What's in here

| Folder / file | What it is |
| --- | --- |
| `index.html` | Home page with all the cars (search + sort) |
| `cars/` | One page per car |
| `compare.html` | Side-by-side table of every car |
| `guide.html` | What each spec means, in plain words |
| `about.html` | About the site + photo credits |
| `css/style.css` | Colours, fonts and layout |
| `js/site.js` | Search, sort and the sortable table |
| `images/logo.svg` | The logo shown at the top of every page |
| `images/logo-white.svg` | White logo for the dark footer |
| `images/favicon.svg`, `favicon*`, `apple-touch-icon.png` | The small icon in the browser tab and on phones |
| `euroecars-share-image.png` | Preview picture when someone shares the site |
| `_tools/` | Helper used to add or change cars (not needed on the web server) |

It is a plain static website: no database, no build step. Every page is a ready-to-use HTML file.

## Putting it online (GateHills hosting)

Upload everything **except** the `_tools` folder, `README.md` and `.gitignore` into your hosting's
public web folder (often called `public_html` or `www`), keeping the folders as they are.
`index.html` must sit directly in that folder.

## Changing the logo

The logo files come from the euroecars logo kit: `images/logo.svg` (header),
`images/logo-white.svg` (footer), `images/favicon.svg` plus the `favicon*`, `apple-touch-icon.png`,
`android-chrome-*` and `site.webmanifest` files in the main folder (browser tab and phone icons),
and `euroecars-share-image.png` (picture shown when the site is shared on social media).
To change the logo, replace those files and keep the same names.

## Adding or editing a car

1. Edit the car list in `_tools/cars.py` (copy an existing car block and change the values).
2. Run `python3 _tools/build.py`. It rewrites all the HTML pages.

## Photos

Car photos are loaded from Wikimedia Commons and used under Creative Commons licences
(CC BY / CC BY-SA). Each photo is credited under the image and on the About page.
