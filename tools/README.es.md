# Scripts de generación

🇬🇧 [English](README.md) | 🇫🇷 [Français](README.fr.md) | 🇪🇸 **Español**

Scripts que produjeron los datos incluidos, el grabado y las páginas generadas. Se escribieron
como pasadas puntuales durante las sesiones de diseño y se conservan aquí por trazabilidad. La
mayoría lee y escribe rutas relativas a su directorio de trabajo; comprobar los argumentos al
principio de cada script antes de volver a ejecutarlo. Dependencias: Python 3 con `numpy`, `scipy`, `Pillow`; `beautifulsoup4` para `i18n_home.py`; `websockets` para `cdp_test.py`.

## Preparación de datos

| Script | Función |
|--------|------|
| `prep_dem.py` | Cuadrículas BIL IGN RGE ALTI → blobs base64 compactos |
| `prep_wide.py` | Relieve del archipiélago, ráster de municipios, cuadrículas de edificación, límites |
| `prep_communes.py` | Límites de los municipios y densidad de edificación (estimación hacia 1976 y actual) |
| `prep_osm.py`, `prep_roads.py` | Ríos, fracturas y carreteras de OpenStreetMap, en km locales |
| `dl_bat.py`, `dl_bat_bbox.py` | Descargan los edificios de BD TOPO (WFS del IGN) |
| `gravure.py`, `ridges.py` | Grabado `gravure.svg` y siluetas de las crestas a partir de las cuadrículas de terreno |

## Pasadas sobre las páginas

Aplicadas en este orden a `soufriere-1976.html`: `patch_geo.py`, `patch_wide.py`,
`patch_communes.py`, `patch_ux.py`, `patch_ux2.py`, `patch_sea.py`, `patch_ink3d.py`,
`patch_i18n3d.py`, `patch_charte.py`. Ninguna pasada es idempotente: volver a ejecutar una sobre una
página ya parcheada falla o duplica código.

| Script | Función |
|--------|------|
| `build_ink.py` | Página de inicio `index.html` (entradas en `data/`) |
| `i18n_home.py` | `index.en.html`, `index.es.html` a partir de `index.html` y de `i18n/` |
| `about_i18n.py` | Cadenas EN / ES de la sección « À propos » de la página de inicio, indexadas por su texto en francés en `index.html`; las reescribe en `i18n/` y regenera las páginas de inicio EN/ES (idempotente, volver a ejecutar tras un rebase) |
| `i18n/` | Diccionarios EN / ES (`en.json`, `es.json`, `tr.json`) y sus generadores |
| `cdp_test.py` | Capturas de pantalla con Chrome headless e informe de errores de página mediante CDP |

## Archivos de datos de la página 3D

`soufriere-1976.html` ya no incluye sus datos geográficos. `split_data.py` (pasada puntual, no
idempotente) trasladó los bloques JSON `dem`, `osm`, `roads`, `communes` y `wide` a
`data/geo.<hash>.json` (mismo JSON; cada blob gzip en base64 sustituido por `{"bin": [offset, length]}`)
y `data/geo.<hash>.bin` (los blobs gzip, byte a byte). La página precarga ambos desde `<head>` y
`_headers` sirve `/data/*` como inmutable. Las pasadas sobre las páginas indicadas más arriba leen los bloques
incluidos: son anteriores a esta separación. Para cambiar los datos, regenerar ambos archivos y
después actualizar los dos nombres en la página (`DATA_URL` y los dos enlaces `preload`).

`data/meteo.<hash>.json` contiene la meteorología de la crisis (noviembre de 1975 a junio de 1977), escrita por
`python3 tools/prep_meteo.py <carpeta-de-entrada>`: observaciones y pluviómetros de Météo-France, viento,
lluvia, nubes y olas de ERA5 (a través de Open-Meteo), todo en hora local. La cabecera del script enumera los
archivos de entrada. Tras una nueva ejecución, actualizar el nombre del archivo en la página (enlace `preload`
y línea `METEO`).

## Glosario (« Lexique »)

`glossary.json` es la fuente única del glosario (referencia FR, EN/ES, formas de coincidencia,
fuentes). `lexique.js` marca en tiempo de ejecución la primera aparición de cada término por celda de
lectura y abre su definición. `python3 tools/glossary.py build` incluye ambos, idénticos byte a byte,
en `soufriere-1976.html` y en las tres páginas de inicio, genera la sección « Lexique » de la página
de inicio, añade sus cadenas a `i18n/en.json` y `i18n/es.json`, y regenera las páginas de inicio
EN/ES; es idempotente. `python3 tools/glossary.py check` verifica las copias. Editar los archivos
fuente, nunca las copias incluidas.

## Metadatos para buscadores y rastreadores de IA

- Los metadatos de cabecera de las páginas en francés se escriben en `index.html` y `soufriere-1976.html`: título, descripción, canonical, Open Graph y JSON-LD.
- `i18n_home.py apply` localiza la cabecera de las páginas de inicio EN/ES: canonical, `og:url`, `og:title`, `og:description`, `og:locale`, y hreflang absolutos más `x-default`. Las URL usan la forma sin extensión en `https://soufriere76.tipunchlabs.fr`.
- `robots.txt` y `sitemap.xml` están en la raíz. Actualizar el `lastmod` del sitemap cuando cambie una página.
- Los favicons (`favicon.ico`, `favicon-96.png`, `apple-touch-icon.png`) se generan con `python3 tools/favicon.py [logo.png]`, a partir del logotipo maestro lima de TiPunchLabs `data/tipunchlabs-lime-512.png`. `404.html` es la página que Netlify sirve para las rutas desconocidas.
- `python3 tools/seo.py build`, que es idempotente, hace cuatro cosas:
  - añade los aria-labels fechados de los enlaces « Voir ce moment en 3D » de la página de inicio;
  - añade las cadenas de título EN/ES a los diccionarios;
  - escribe la cronología `<noscript>` de `soufriere-1976.html` a partir de las leyendas de `EVENTS`;
  - regenera las páginas de inicio EN/ES.
- Volver a ejecutar `seo.py build` después de editar una leyenda de acontecimiento o la cronología de la página de inicio. `python3 tools/seo.py check` verifica que todo esté al día. Necesita `node`.

## No incluido

Las descargas brutas (cuadrículas del IGN, batimetría de EMODnet, extractos de BD TOPO, ~50 MB) no
están versionadas. Las fuentes y los parámetros de consulta se indican en el cuadro de diálogo
«Fuentes» de la página 3D.
