# Architecture

🇬🇧 **English** | 🇫🇷 [Français](architecture.fr.md) | 🇪🇸 [Español](architecture.es.md)

## Overview

```
index(.en|.es).html ──"Explorer le relief en 3D"──► soufriere-1976.html?view=home&lang=xx
        │                                                   │
        │  gravure.svg placed with homeGeom()               │  camera at HOME.eye, same homeGeom()
        └──────────── same viewpoint, same framing ─────────┘  → the engraving dissolves into the 3D
```

Two static pages, no server logic. The 3D page loads its geographic data from two fingerprinted
files in `data/` (preloaded, cached as immutable); translations and the glossary stay in the HTML.

## Pages

| Page | Content |
|------|---------|
| `index.html` (+ EN/ES) | Opening poster (engraving), timeline with monthly seismicity, press 1976, method (raw vs reconstructed), further reading |
| `soufriere-1976.html` | Three.js 0.170 scene, documented chronology (Nov 1975 – Jun 1977), evacuation regimes per commune, census panel, sources dialog |

## Data of the 3D page

`data/geo.<hash>.json` holds the blocks below (the former embedded JSON blocks); their gzip grids are
byte ranges of `data/geo.<hash>.bin` (`tools/split_data.py`). `i18n` stays embedded in the page.

| Block | Content | Source |
|----------|---------|--------|
| `dem` | Terrain grids: southern Basse-Terre ~48 m, dome ~8 m; sea floor from EMODnet | IGN RGE ALTI, EMODnet Bathymetry |
| `wide` | Archipelago terrain ~150 m, commune raster, built-up grids, boundaries | IGN RGE ALTI, ADMIN EXPRESS, BD TOPO |
| `communes` | Southern commune raster (50 m), c. 1976 built-up estimate | IGN ADMIN EXPRESS, BD TOPO |
| `osm`, `roads` | Places, vents, rivers, roads | OpenStreetMap |
| `i18n` (in the page) | EN / ES dictionaries keyed on French strings | — |

The weather file `data/meteo.<hash>.json` is separate and optional: if it fails to load, the scene keeps
a neutral weather and hides the "Weather" button. It holds 3-hourly columns (`h`, one byte per value,
base64, 255 = missing) and daily values (`d`), read by `meteoAt`, a pure function of the date.
`updateWeather` eases the displayed state `WX` towards it and feeds the uniforms of sky, clouds, sea,
ground and rain. `WXOBS` lists the observations of the time, which win over the data; `plumeDir` uses the
ERA5 wind only for plumes whose direction no source gives (`ASH_WITNESS` lists those blown west by a source).
The arrival view and `?bare` keep the neutral look (`WX.on` = 0).

## Rendering tiers (3D page)

Touch screens of phone or small-tablet size (`pointer: coarse`, shorter screen side ≤ 900 px) get the
light tier: Lambert terrain shaded from the vertices, no houses, fewer puffs per plume and cloud, no cast
shadows, pixel ratio 1, no antialiasing, a shorter reveal, and frames drawn only when the view changes.
Other screens get the full tier. `?tier=lite|full` forces one.

| Technique | Tier | Where |
|-----------|------|-------|
| Relief maps (normal, visible sky, hollows) at the full resolution of the IGN grids, over a coarser mesh | full | `reliefMap`, `TERRAIN_COLOR` |
| Ash cover and evacuation state baked into textures, redrawn only when they change | both | `addBake`, `updateBakes` |
| Sky, sea and terrain share one haze colour, computed per pixel and before tone mapping | both | `AIR_GLSL` |
| Plumes, steam and clouds made of lit puffs from one atlas drawn at start-up | both | `buildPuffAtlas`, `PUFF_FRAG` |
| Instanced schematic houses, from the 50 m built-up grid | full | `buildHouses` |
| Pixel ratio lowered step by step (0.75 at least) when frames take more than 1/28 s | full | `keepPace` |

The shadow map is redrawn only when the sun moves. Both tiers build the terrain in workers and keep the
playback clock on real time.

## Shared viewpoint

| Parameter | Value |
|-----------|-------|
| Eye | x = −11.0 km, y = −7.6 km (local frame, origin at the summit 16.04498 N, −61.66389 W), 120 m above sea |
| Bearing | 55.9°, level camera aimed at the dome (13.4 km) |
| Framing | `homeGeom(W, H)`: 1 drawing unit = 1/1000 of the tangent; summit at 64 % of the width (wide screens) |

The engraving is computed with the same pinhole projection and the same terrain blend as the 3D
page, so both images superimpose.

## Known limits

- Terrain is today's; built-up area in 1976 is an estimate (two buildings in three are undated).
- No official per-commune count of hosted evacuees; host communes come from de Vanssay's survey.
- Roof marks and sea strokes in the engraving are illustrative.
- Translations were machine-assisted and partially reviewed.
