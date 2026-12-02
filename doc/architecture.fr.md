# Architecture

🇬🇧 [English](architecture.md) | 🇫🇷 **Français** | 🇪🇸 [Español](architecture.es.md)

## Vue d'ensemble

```
index(.en|.es).html ──"Explorer le relief en 3D"──► soufriere-1976.html?view=home&lang=xx
        │                                                   │
        │  gravure.svg placed with homeGeom()               │  camera at HOME.eye, same homeGeom()
        └──────────── same viewpoint, same framing ─────────┘  → the engraving dissolves into the 3D
```

Deux pages statiques, aucune logique serveur. La page 3D charge ses données géographiques depuis deux
fichiers à empreinte dans `data/` (préchargés, mis en cache comme immuables) ; les traductions et le
glossaire restent dans le HTML.

## Pages

| Page | Contenu |
|------|---------|
| `index.html` (+ EN/ES) | Affiche d'ouverture (gravure), chronologie avec sismicité mensuelle, presse de 1976, méthode (brut et reconstitué), pour aller plus loin |
| `soufriere-1976.html` | Scène Three.js 0.170, chronologie documentée (nov. 1975 – juin 1977), régimes d'évacuation par commune, panneau de recensement, boîte de dialogue des sources |

## Données de la page 3D

`data/geo.<hash>.json` contient les blocs ci-dessous (les anciens blocs JSON embarqués) ; leurs grilles
gzip sont des plages d'octets de `data/geo.<hash>.bin` (`tools/split_data.py`). `i18n` reste embarqué
dans la page.

| Bloc | Contenu | Source |
|----------|---------|--------|
| `dem` | Grilles de terrain : sud de la Basse-Terre ~48 m, dôme ~8 m ; fond marin d'après EMODnet | IGN RGE ALTI, EMODnet Bathymetry |
| `wide` | Terrain de l'archipel ~150 m, raster des communes, grilles du bâti, limites | IGN RGE ALTI, ADMIN EXPRESS, BD TOPO |
| `communes` | Raster des communes du sud (50 m), estimation du bâti vers 1976 | IGN ADMIN EXPRESS, BD TOPO |
| `osm`, `roads` | Lieux, bouches, rivières, routes | OpenStreetMap |
| `i18n` (dans la page) | Dictionnaires EN / ES indexés sur les chaînes françaises | — |

## Niveaux de rendu (page 3D)

Les écrans tactiles de la taille d'un téléphone ou d'une petite tablette (`pointer: coarse`, petit côté
de l'écran ≤ 900 px) reçoivent le niveau léger : matériau de terrain Lambert avec le bruit de couleur
intégré aux sommets, couverture de cendres intégrée dans une texture 256² quand elle change, texel
d'évacuation de 50 m le plus proche, pas d'ombres portées, ratio de pixels 1, pas d'anticrénelage, une
révélation plus courte, et des images dessinées seulement quand la vue change. Les autres écrans
reçoivent le niveau complet (aspect inchangé ; la carte d'ombres n'est redessinée que quand le soleil
bouge). `?tier=lite|full` en impose un. Les deux niveaux construisent le terrain dans des workers et
gardent l'horloge de lecture en temps réel.

## Point de vue partagé

| Paramètre | Valeur |
|-----------|-------|
| Œil | x = −11.0 km, y = −7.6 km (repère local, origine au sommet 16.04498 N, −61.66389 W), 120 m au-dessus de la mer |
| Cap | 55.9°, caméra horizontale visant le dôme (13.4 km) |
| Cadrage | `homeGeom(W, H)` : 1 unité de dessin = 1/1000 de la tangente ; sommet à 64 % de la largeur (écrans larges) |

La gravure est calculée avec la même projection sténopé et le même mélange de terrain que la page
3D, si bien que les deux images se superposent.

## Limites connues

- Le terrain est celui d'aujourd'hui ; le bâti de 1976 est une estimation (deux bâtiments sur trois ne sont pas datés).
- Aucun décompte officiel par commune des évacués hébergés ; les communes d'accueil viennent de l'enquête de de Vanssay.
- Les marques de toits et les traits de mer de la gravure sont illustratifs.
- Les traductions ont été faites avec l'aide d'une machine et partiellement relues.
