# Generator scripts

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

## Glossary (« Lexique »)

`glossary.json` is the single source of the glossary (FR reference, EN/ES, match forms, sources).
`lexique.js` marks the first occurrence of each term per reading cell at runtime and opens its
definition. `python3 tools/glossary.py build` embeds both, byte-identical, in `soufriere-1976.html`
and the three homepages, renders the homepage « Lexique » section, adds its strings to
`i18n/en.json` and `i18n/es.json`, and regenerates the EN/ES homepages; it is idempotent.
`python3 tools/glossary.py check` verifies the copies. Edit the source files, never the embedded copies.

## Not included

Raw downloads (IGN grids, EMODnet bathymetry, BD TOPO extracts, ~50 MB) are not versioned.
Sources and query parameters are listed in the 3D page "Sources" dialog.
