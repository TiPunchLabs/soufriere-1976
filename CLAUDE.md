# La Soufrière 1976

Documentary site and Three.js reconstruction of the 1976–77 phreatic crisis of La Soufrière
(Guadeloupe), in French, English and Spanish. Static HTML / CSS / vanilla ES modules: no build step,
no package manager. Live at https://soufriere76.tipunchlabs.fr (Netlify).

Rendering techniques, data blocks and the shared viewpoint: `doc/architecture.md`.
Generator scripts: `tools/README.md`. Mission workflow and roles: `AGENTS.md`.

## Commands

```bash
python3 -m http.server 8770 --bind 127.0.0.1   # serve; file:// does not work
python3 tools/seo.py build                     # after editing index.html or an EVENTS caption: regenerates EN/ES
python3 tools/glossary.py build                # after editing tools/glossary.json or tools/lexique.js
python3 tools/seo.py check && python3 tools/glossary.py check   # must print "stale: none" and "OK"
pre-commit run --all-files
```

Run the `tools/` scripts from the repository root: they read and write relative paths.

## What to edit

| To change | Edit | Never edit |
|---|---|---|
| Homepage | `index.html` (FR) | `index.en.html`, `index.es.html` (generated) |
| 3D scene, captions, sources | `soufriere-1976.html` | its `glossary` and `lexique-js` blocks (embedded copies) |
| Glossary | `tools/glossary.json`, `tools/lexique.js` | |
| Geographic data | nothing by hand | `data/geo.<hash>.*` (fingerprinted, cached as immutable) |
| Weather data | `tools/prep_meteo.py` | `data/meteo.<hash>.json` (generated) |

The `tools/patch_*.py` and `split_data.py` passes are history, not a build: do not rerun them.

## Editorial rules

- Every date, figure and place has a source. When sources disagree, show both values. Never invent
  data, archives or headlines. Press headlines stay in French in every language.
- It was a phreatic crisis: no lava, no glow. Heights are 1:1 (`VS`), plume heights are documented.
- Anything illustrative is declared in the « Sources » dialog (`<dialog id="info">`). A new visual
  approximation needs its line there, in the three languages.

## Traps

- 3D page translations are keyed on the exact French text, inline markup included. Changing a French
  string without moving its key in the `i18n` block silently shows French in EN/ES. Check with
  `__i18nKeys()` in the console on `?lang=en`; only the `<noscript>` block is expected to be missing.
- The engraving and the 3D home view must superimpose. `homeGeom`, `HOME` and the terrain heights are
  shared with `gravure.svg`: do not change one without the other.
- Terrain workers receive functions by their source text: a helper used by `terrainData` or `reliefMap`
  must be added to `TERRAIN_WORKER_SRC`. A failure falls back to the main thread with a console warning.
- `?bare=raw` finds the terrain by `material.vertexColors`.
- Shader patches replace chunks of Three.js r170. Recheck every `.replace('#include …')` on an upgrade.
- On large planes compute fog per pixel, never per vertex (it once hid the whole sea).
- Keep costly effects out of the light tier (`LITE`), and check both with `?tier=lite|full`.

## Style

- English for code, comments and commits; French is the reference for user-facing copy.
- Charter: ivory `#f3ecdc`, ink `#14110f`, sulfur `#efc530`; square corners; Barlow Condensed 800
  (display), Spectral (reading), Barlow (UI), self-hosted in `fonts/`.
- Respect `prefers-reduced-motion`; everything stays usable at 390 px wide.

## Before delivering

Check 1440×900, 1024×722 and 390×844, the three languages, reduced motion, `?tier=lite`, a night event
(`?d=1976-08-21`), and the homepage → 3D transition, with no console error. If the look of the scene
changes, recapture `vue-relief.jpg` and `vue-reconstitution.jpg` (also the social image): crop 1150×520 at
(270, 60) of a 1440×900 view with `?view=home&bare=raw`, and `?view=home&bare=scene&d=1976-08-30&o=5`.
