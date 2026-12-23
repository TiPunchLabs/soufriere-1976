# Scripts de génération

🇬🇧 [English](README.md) | 🇫🇷 **Français** | 🇪🇸 [Español](README.es.md)

Scripts qui ont produit les données embarquées, la gravure et les pages générées. Ils ont été
écrits comme des passes ponctuelles pendant les sessions de design et sont conservés ici pour la
traçabilité. La plupart lisent et écrivent des chemins relatifs à leur répertoire de travail ;
vérifier les arguments en tête de chaque script avant de le relancer. Dépendances : Python 3 avec `numpy`, `scipy`, `Pillow` ; `beautifulsoup4` pour `i18n_home.py` ; `websockets` pour `cdp_test.py`.

## Préparation des données

| Script | Rôle |
|--------|------|
| `prep_dem.py` | Grilles BIL IGN RGE ALTI → blobs base64 compacts |
| `prep_wide.py` | Relief de l'archipel, raster des communes, grilles du bâti, limites |
| `prep_communes.py` | Limites des communes et densité du bâti (estimation vers 1976 et aujourd'hui) |
| `prep_osm.py`, `prep_roads.py` | Rivières, fractures et routes depuis OpenStreetMap, en km locaux |
| `dl_bat.py`, `dl_bat_bbox.py` | Téléchargent les bâtiments BD TOPO (WFS IGN) |
| `gravure.py`, `ridges.py` | Gravure `gravure.svg` et silhouettes des crêtes à partir des grilles de terrain |

## Passes sur les pages

Appliquées dans cet ordre à `soufriere-1976.html` : `patch_geo.py`, `patch_wide.py`,
`patch_communes.py`, `patch_ux.py`, `patch_ux2.py`, `patch_sea.py`, `patch_ink3d.py`,
`patch_i18n3d.py`, `patch_charte.py`. Aucune passe n'est idempotente : relancer l'une d'elles sur
une page déjà patchée échoue ou duplique du code.

| Script | Rôle |
|--------|------|
| `build_ink.py` | Page d'accueil `index.html` (entrées dans `data/`) |
| `i18n_home.py` | `index.en.html`, `index.es.html` à partir de `index.html` et de `i18n/` |
| `about_i18n.py` | Chaînes EN / ES de la section « À propos » de la page d'accueil, indexées sur son texte français dans `index.html` ; les réécrit dans `i18n/` et régénère les pages d'accueil EN/ES (idempotent, à relancer après un rebase) |
| `i18n/` | Dictionnaires EN / ES (`en.json`, `es.json`, `tr.json`) et leurs constructeurs |
| `cdp_test.py` | Captures d'écran Chrome headless et rapport d'erreurs de page via CDP |

## Fichiers de données de la page 3D

`soufriere-1976.html` n'embarque plus ses données géographiques. `split_data.py` (passe ponctuelle,
non idempotente) a déplacé les blocs JSON `dem`, `osm`, `roads`, `communes` et `wide` dans
`data/geo.<hash>.json` (même JSON ; chaque blob gzip en base64 remplacé par `{"bin": [offset, length]}`)
et `data/geo.<hash>.bin` (les blobs gzip, octet pour octet). La page précharge les deux depuis
`<head>` et `_headers` sert `/data/*` comme immuable. Les passes sur les pages ci-dessus lisent les
blocs embarqués : elles sont antérieures à cette séparation. Pour modifier les données, régénérer
les deux fichiers, puis mettre à jour les deux noms dans la page (`DATA_URL` et les deux liens
`preload`).

`data/meteo.<hash>.json` contient la météo de la crise (novembre 1975 à juin 1977), écrite par
`python3 tools/prep_meteo.py <dossier-entrées>` : observations et pluviomètres de Météo-France, vent, pluie,
nuages et vagues d'ERA5 (via Open-Meteo), le tout en heure locale. L'en-tête du script liste les fichiers
d'entrée. Après une nouvelle exécution, mettre à jour le nom du fichier dans la page (lien `preload` et
ligne `METEO`).

## Glossaire (« Lexique »)

`glossary.json` est la source unique du glossaire (référence FR, EN/ES, formes de correspondance,
sources). `lexique.js` marque à l'exécution la première occurrence de chaque terme par cellule de
lecture et ouvre sa définition. `python3 tools/glossary.py build` embarque les deux, à l'identique
octet pour octet, dans `soufriere-1976.html` et les trois pages d'accueil, produit la section
« Lexique » de la page d'accueil, ajoute ses chaînes à `i18n/en.json` et `i18n/es.json`, et régénère
les pages d'accueil EN/ES ; il est idempotent. `python3 tools/glossary.py check` vérifie les copies.
Modifier les fichiers sources, jamais les copies embarquées.

## Métadonnées pour la recherche et les robots d'IA

- Les métadonnées d'en-tête des pages françaises sont écrites dans `index.html` et `soufriere-1976.html` : titre, description, canonical, Open Graph et JSON-LD.
- `i18n_home.py apply` localise l'en-tête des pages d'accueil EN/ES : canonical, `og:url`, `og:title`, `og:description`, `og:locale`, et hreflang absolus plus `x-default`. Les URL utilisent la forme sans extension sur `https://soufriere76.tipunchlabs.fr`.
- `robots.txt` et `sitemap.xml` se trouvent à la racine. Mettre à jour le `lastmod` du sitemap quand une page change.
- Les favicons (`favicon.ico`, `favicon-96.png`, `apple-touch-icon.png`) viennent de `python3 tools/favicon.py [logo.png]`, à partir du logo maître lime TiPunchLabs `data/tipunchlabs-lime-512.png`. `404.html` est la page que Netlify sert pour les chemins inconnus.
- `python3 tools/seo.py build`, qui est idempotent, fait quatre choses :
  - ajoute les aria-labels datés des liens « Voir ce moment en 3D » de la page d'accueil ;
  - ajoute les chaînes de titre EN/ES aux dictionnaires ;
  - écrit la chronologie `<noscript>` de `soufriere-1976.html` à partir des légendes de `EVENTS` ;
  - régénère les pages d'accueil EN/ES.
- Relancer `seo.py build` après avoir modifié une légende d'événement ou la chronologie de la page d'accueil. `python3 tools/seo.py check` vérifie que tout est à jour. Il nécessite `node`.

## Non inclus

Les téléchargements bruts (grilles IGN, bathymétrie EMODnet, extraits BD TOPO, ~50 Mo) ne sont pas
versionnés. Les sources et les paramètres de requête sont listés dans la boîte de dialogue
« Sources » de la page 3D.
