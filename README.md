# euroecars.com

A simple knowledge base of famous electric cars in Europe: one page per car with its key specs
(range, battery, power, 0–100, top speed, charging, price), a photo and a short story,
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
| `images/favicon.svg` | The small icon in the browser tab |
| `_tools/` | Helper used to add or change cars (not needed on the web server) |

It is a plain static website: no database, no build step. Every page is a ready-to-use HTML file.

## Putting it online (GateHills hosting)

Upload everything **except** the `_tools` folder, `README.md` and `.gitignore` into your hosting's
public web folder (often called `public_html` or `www`), keeping the folders as they are.
`index.html` must sit directly in that folder.

## Changing the logo

Replace `images/logo.svg` with your chosen logo (keep the same file name), and
`images/favicon.svg` with its square icon version. Nothing else needs to change.

## Adding or editing a car

1. Edit the car list in `_tools/cars.py` (copy an existing car block and change the values).
2. Run `python3 _tools/build.py`. It rewrites all the HTML pages.

## Photos

Car photos are loaded from Wikimedia Commons and used under Creative Commons licences
(CC BY / CC BY-SA). Each photo is credited under the image and on the About page.
