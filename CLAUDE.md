# La Soufrière 1976

Documentary site + Three.js reconstruction of the 1976–77 Soufrière crisis (Guadeloupe).

## Project Type

Static website (HTML / CSS / vanilla JS ES modules). No build step, no package manager.

## Commands

```bash
python3 -m http.server 8770 --bind 127.0.0.1   # serve locally
pre-commit run --all-files                      # base hooks
```

## Structure

```
index.html              homepage FR (source of truth for the EN/ES copies)
index.en.html           homepage EN (generated from index.html + translations)
index.es.html           homepage ES
soufriere-1976.html     3D page; embeds the i18n and glossary JSON blocks
data/                   3D page geographic data: geo.<hash>.json + geo.<hash>.bin (tools/split_data.py)
_headers                Netlify headers: /data/* immutable
gravure.svg             engraving computed from the terrain (homepage viewpoint)
vue-*.jpg               method figures
doc/                    architecture and development notes
captures/               design-review screenshots
tools/                  generator scripts (data prep, engraving, i18n, page passes)
docs/missions/          Agent Mission Workflow missions
```

## Editorial rules

- French UI copy is the reference; English and Spanish are translations keyed on the French text.
- Every figure must be sourced. When sources disagree, show both values. Never invent data,
  archives or headlines. Press headlines stay in French in every language (quotations).
- Approximations are listed in the 3D page "Sources" dialog; update it when adding data.

## Code style

- English for code, identifiers and comments; French for user-facing copy.
- Design charter: ivory `#f3ecdc`, basalt ink `#14110f`, sulfur `#efc530`; square corners;
  Barlow Condensed ExtraBold (display), Spectral (reading), Barlow Medium (UI).
- Respect `prefers-reduced-motion`; keep pages usable at 390 px width.

## Important

Generator scripts in `tools/` are one-off passes, not a build: page patches are not idempotent
and raw downloads are not versioned. See `tools/README.md` before regenerating anything.
