# Impact Business Solutions website

The Impact Business Solutions site: every service and bundle with starter prices, a quote builder
("My list"), and service details. It is one self-contained page, `index.html`.

## Layout

- `index.html`: the built site, ready to host as is (GitHub Pages, Netlify, any static host).
- `src/`: what the page is built from.
  - `data.py`: services, bundles, prices and wording. Edit this to change content.
  - `bring.py`, `supplies_raw.json`: what each client needs to send.
  - `shell.html`, `hero.js`: page layout, styles and the hero animation.
  - `build.py`: builds the page.
  - `check.js`, `shot.js`: test and screenshot helpers (need Playwright).

## Rebuild after editing

```
python3 -I src/build.py .
```

That rewrites `index.html` here. Python 3.9 or newer, no packages needed.

## Publish free with GitHub Pages

Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
The site appears at `https://<user>.github.io/impact-business-solutions/`.
Note: GitHub Pages on a private repo needs a paid GitHub plan; make the repo public or use another host otherwise.
