# Generator scripts

🇬🇧 **English** | 🇫🇷 [Français](README.fr.md) | 🇪🇸 [Español](README.es.md)

Scripts that produced the embedded data, the engraving and the generated pages. They were
written as one-off passes during design sessions and are kept here for traceability. Most read
and write paths relative to their working directory; check the arguments at the top of each
script before running it again. Dependencies: Python 3 with `numpy`, `scipy`, `Pillow`; `beautifulsoup4` for `i18n_home.py`; `websockets` for `cdp_test.py`.

## Data preparation

| Script | Role |
|--------|------|
| `prep_dem.py` | IGN RGE ALTI BIL grids → compact base64 blobs |
| `prep_wide.py` | Archipelago relief, commune raster, built-up grids, boundaries |
| `prep_communes.py` | Commune boundaries and built-up density (c. 1976 estimate and today) |
| `prep_osm.py`, `prep_roads.py` | Rivers, fractures and roads from OpenStreetMap, in local km |
| `dl_bat.py`, `dl_bat_bbox.py` | Download BD TOPO buildings (IGN WFS) |
| `gravure.py`, `ridges.py` | Engraving `gravure.svg` and ridge silhouettes from the terrain grids |

## Page passes

Applied in this order to `soufriere-1976.html`: `patch_geo.py`, `patch_wide.py`,
`patch_communes.py`, `patch_ux.py`, `patch_ux2.py`, `patch_sea.py`, `patch_ink3d.py`,
`patch_i18n3d.py`, `patch_charte.py`. Each pass is not idempotent: rerunning one on an already
patched page fails or duplicates code.

| Script | Role |
|--------|------|
| `build_ink.py` | Homepage `index.html` (inputs in `data/`) |
| `i18n_home.py` | `index.en.html`, `index.es.html` from `index.html` and `i18n/` |
| `about_i18n.py` | EN / ES strings of the homepage « À propos » section, keyed on its French copy in `index.html`; rewrites them into `i18n/` and regenerates the EN/ES homepages (idempotent, rerun after a rebase) |
| `i18n/` | EN / ES dictionaries (`en.json`, `es.json`, `tr.json`) and their builders |
| `cdp_test.py` | Headless Chrome screenshots and page-error report over CDP |

## Data files of the 3D page

`soufriere-1976.html` no longer embeds its geographic data. `split_data.py` (one-off pass, not
idempotent) moved the `dem`, `osm`, `roads`, `communes` and `wide` JSON blocks into
`data/geo.<hash>.json` (same JSON; each base64 gzip blob replaced by `{"bin": [offset, length]}`)
and `data/geo.<hash>.bin` (the gzip blobs, byte for byte). The page preloads both from `<head>`
and `_headers` serves `/data/*` as immutable. The page passes above read the embedded blocks:
they predate this split. To change the data, regenerate both files, then update the two names
in the page (`DATA_URL` and the two `preload` links).

`data/meteo.<hash>.json` holds the weather of the crisis (November 1975 to June 1977), written by
`python3 tools/prep_meteo.py <input-dir>`: Météo-France observations and rain gauges, ERA5 wind, rain,
cloud and waves (through Open-Meteo), all on local time. Its header lists the input files. After a
new run, update the file name in the page (the `preload` link and the `METEO` line).

## Glossary (« Lexique »)

`glossary.json` is the single source of the glossary (FR reference, EN/ES, match forms, sources).
`lexique.js` marks the first occurrence of each term per reading cell at runtime and opens its
definition. `python3 tools/glossary.py build` embeds both, byte-identical, in `soufriere-1976.html`
and the three homepages, renders the homepage « Lexique » section, adds its strings to
`i18n/en.json` and `i18n/es.json`, and regenerates the EN/ES homepages; it is idempotent.
`python3 tools/glossary.py check` verifies the copies. Edit the source files, never the embedded copies.

## Search and AI-crawler metadata

- Head metadata of the French pages is written in `index.html` and `soufriere-1976.html`: title, description, canonical, Open Graph and JSON-LD.
- `i18n_home.py apply` localizes the head of the EN/ES homepages: canonical, `og:url`, `og:title`, `og:description`, `og:locale`, and absolute hreflang plus `x-default`. URLs use the extensionless form on `https://soufriere76.tipunchlabs.fr`.
- `robots.txt` and `sitemap.xml` sit at the root. Update the sitemap's `lastmod` when a page changes.
- Favicons (`favicon.ico`, `favicon-96.png`, `apple-touch-icon.png`) come from `python3 tools/favicon.py [logo.png]`, starting from the TiPunchLabs lime logo master `data/tipunchlabs-lime-512.png`. `404.html` is the page Netlify serves for unknown paths.
- `python3 tools/seo.py build`, which is idempotent, does four things:
  - adds the dated aria-labels of the homepage « Voir ce moment en 3D » links;
  - adds the EN/ES title strings to the dictionaries;
  - writes the `<noscript>` chronology of `soufriere-1976.html` from its `EVENTS` captions;
  - regenerates the EN/ES homepages.
- Rerun `seo.py build` after editing an event caption or the homepage chronology. `python3 tools/seo.py check` verifies that everything is up to date. It needs `node`.

## Not included

Raw downloads (IGN grids, EMODnet bathymetry, BD TOPO extracts, ~50 MB) are not versioned.
Sources and query parameters are listed in the 3D page "Sources" dialog.
