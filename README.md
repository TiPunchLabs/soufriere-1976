# La Soufrière 1976

🇬🇧 **English** | 🇫🇷 [Français](README.fr.md) | 🇪🇸 [Español](README.es.md)

Documentary website and 3D reconstruction of the 1976–77 phreatic crisis of
La Soufrière, Guadeloupe: the eruption without lava that led to the evacuation of
72,000 people from southern Basse-Terre for three and a half months.

Every date, figure and place shown comes from a cited source; when sources
disagree, both values are displayed. Available in French, English and Spanish.

## Contents

| File | Role |
|------|------|
| `index.html`, `index.en.html`, `index.es.html` | Homepage (FR / EN / ES): engraved panorama, timeline with monthly seismicity, 1976 press, method and sources, further reading |
| `soufriere-1976.html` | Self-contained Three.js reconstruction (terrain, chronology, evacuation by commune, census data); language via `?lang=fr\|en\|es` |
| `gravure.svg` | Engraving of the massif computed from the IGN terrain, from the same viewpoint as the 3D camera |
| `vue-relief.jpg`, `vue-reconstitution.jpg` | Method figures: raw terrain vs reconstructed scene, same camera |
| `tipunchlabs-encre.png` | TiPunchLabs logo, ink version |
| `captures/` | Design-review screenshots (desktop and mobile) |

## Prerequisites

A modern browser with WebGL. No build step and no dependency to install:
Three.js 0.170.0 is loaded from a CDN; the fonts are served from `fonts/`.

## Usage

Serve the folder over HTTP (opening the files directly with `file://` blocks some
browser features):

```bash
python3 -m http.server 8770 --bind 127.0.0.1
# then open http://127.0.0.1:8770/
```

Deep links into the 3D page:

| Parameter | Effect |
|-----------|--------|
| `?view=home` | Opens on the homepage engraving viewpoint |
| `?d=1976-08-15` | Opens on the first event on or after that date |
| `?lang=en` | Interface language (`fr`, `en`, `es`) |

## Data sources

IGN (RGE ALTI, BD TOPO, ADMIN EXPRESS), EMODnet Bathymetry, INSEE census,
Météo-France observations, ERA5 reanalysis (Copernicus, through Open-Meteo),
OpenStreetMap, OVSG-IPGP chronology, Smithsonian SEAN bulletins, J. de Vanssay
(1979). The full list, with approximations and missing data, is in the
"Sources" dialog of the 3D page and in [`doc/architecture.md`](doc/architecture.md).

## Pre-commit

```bash
pre-commit install
pre-commit run --all-files
```

## Contributions

To report an error or suggest an improvement, open an issue:
<https://github.com/TiPunchLabs/soufriere-1976/issues/new> (a GitHub account is needed).

Please include:

- the URL of the page and the language you were reading it in;
- for a display bug: your device and browser, and a screenshot if useful;
- for a factual correction: the date, figure or place concerned, and a source that can be
  cited (every fact shown on the site is sourced).

Issues may be written in French, English or Spanish.

<!-- À CONFIRMER (Xavier) : faut-il proposer un autre moyen de contact aux personnes sans compte GitHub ? -->

## License

Code: MIT, see [LICENSE](LICENSE). Embedded third-party data keeps its own
licence (Etalab 2.0, ODbL, EMODnet terms), listed in the same file.

A TiPunchLabs creation — <https://xgueret.tipunchlabs.fr/>
