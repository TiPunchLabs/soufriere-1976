# Architecture

## Overview

```
index(.en|.es).html ──"Explorer le relief en 3D"──► soufriere-1976.html?view=home&lang=xx
        │                                                   │
        │  gravure.svg placed with homeGeom()               │  camera at HOME.eye, same homeGeom()
        └──────────── same viewpoint, same framing ─────────┘  → the engraving dissolves into the 3D
```

Two static pages, no server logic. All data is embedded in the HTML as JSON blocks.

## Pages

| Page | Content |
|------|---------|
| `index.html` (+ EN/ES) | Opening poster (engraving), timeline with monthly seismicity, press 1976, method (raw vs reconstructed), further reading |
| `soufriere-1976.html` | Three.js 0.170 scene, documented chronology (Nov 1975 – Jun 1977), evacuation regimes per commune, census panel, sources dialog |

## Embedded data blocks (3D page)

| Block id | Content | Source |
|----------|---------|--------|
| `dem` | Terrain grids: southern Basse-Terre ~48 m, dome ~8 m; sea floor from EMODnet | IGN RGE ALTI, EMODnet Bathymetry |
| `wide` | Archipelago terrain ~150 m, commune raster, built-up grids, boundaries | IGN RGE ALTI, ADMIN EXPRESS, BD TOPO |
| `communes` | Southern commune raster (50 m), c. 1976 built-up estimate | IGN ADMIN EXPRESS, BD TOPO |
| `osm`, `roads` | Places, vents, rivers, roads | OpenStreetMap |
| `i18n` | EN / ES dictionaries keyed on French strings | — |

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
