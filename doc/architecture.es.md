# Arquitectura

🇬🇧 [English](architecture.md) | 🇫🇷 [Français](architecture.fr.md) | 🇪🇸 **Español**

## Visión general

```
index(.en|.es).html ──"Explorer le relief en 3D"──► soufriere-1976.html?view=home&lang=xx
        │                                                   │
        │  gravure.svg placed with homeGeom()               │  camera at HOME.eye, same homeGeom()
        └──────────── same viewpoint, same framing ─────────┘  → the engraving dissolves into the 3D
```

Dos páginas estáticas, sin lógica de servidor. La página 3D carga sus datos geográficos desde dos
archivos con huella en `data/` (precargados, en caché como inmutables); las traducciones y el glosario
permanecen en el HTML.

## Páginas

| Página | Contenido |
|------|---------|
| `index.html` (+ EN/ES) | Cartel de apertura (grabado), cronología con sismicidad mensual, prensa de 1976, método (bruto frente a reconstruido), para saber más |
| `soufriere-1976.html` | Escena Three.js 0.170, cronología documentada (nov. 1975 – jun. 1977), regímenes de evacuación por municipio, panel censal, cuadro de diálogo de fuentes |

## Datos de la página 3D

`data/geo.<hash>.json` contiene los bloques siguientes (los antiguos bloques JSON incluidos); sus
cuadrículas gzip son rangos de bytes de `data/geo.<hash>.bin` (`tools/split_data.py`). `i18n` sigue
incluido en la página.

| Bloque | Contenido | Fuente |
|----------|---------|--------|
| `dem` | Cuadrículas de terreno: sur de Basse-Terre ~48 m, domo ~8 m; fondo marino según EMODnet | IGN RGE ALTI, EMODnet Bathymetry |
| `wide` | Terreno del archipiélago ~150 m, ráster de municipios, cuadrículas de edificación, límites | IGN RGE ALTI, ADMIN EXPRESS, BD TOPO |
| `communes` | Ráster de los municipios del sur (50 m), estimación de la edificación hacia 1976 | IGN ADMIN EXPRESS, BD TOPO |
| `osm`, `roads` | Lugares, bocas, ríos, carreteras | OpenStreetMap |
| `i18n` (en la página) | Diccionarios EN / ES indexados por las cadenas en francés | — |

El archivo meteorológico `data/meteo.<hash>.json` es independiente y opcional: si no se carga, la escena
conserva un tiempo neutro y oculta el botón «Tiempo». Contiene columnas cada 3 horas (`h`, un byte por valor,
base64, 255 = ausente) y valores diarios (`d`), leídos por `meteoAt`, función pura de la fecha.
`updateWeather` lleva suavemente el estado mostrado `WX` hacia ese valor y alimenta los uniforms del cielo,
las nubes, el mar, el suelo y la lluvia. `WXOBS` enumera las observaciones de la época, que prevalecen sobre
los datos; `plumeDir` solo usa el viento ERA5 para los penachos cuya dirección no da ninguna fuente
(`ASH_WITNESS` enumera los que una fuente dice empujados hacia el oeste). La vista de llegada y `?bare`
conservan el aspecto neutro (`WX.on` = 0).

## Niveles de renderizado (página 3D)

Las pantallas táctiles del tamaño de un teléfono o de una tableta pequeña (`pointer: coarse`, lado
corto ≤ 900 px) reciben el nivel ligero: terreno Lambert sombreado desde los vértices, sin casas, menos
volutas por penacho y por nube, sin sombras proyectadas, relación de píxeles 1, sin antialiasing, una
revelación más corta, y fotogramas dibujados solo cuando cambia la vista. Las demás pantallas reciben el
nivel completo. `?tier=lite|full` fuerza uno de ellos.

| Técnica | Nivel | Dónde |
|---------|-------|-------|
| Mapas de relieve (normal, cielo visible, huecos) a la resolución completa de las cuadrículas IGN, sobre una malla más amplia | completo | `reliefMap`, `TERRAIN_COLOR` |
| Capa de ceniza y estado de evacuación precalculados en texturas, redibujados solo cuando cambian | ambos | `addBake`, `updateBakes` |
| Cielo, mar y terreno comparten un mismo color de bruma, calculado por píxel y antes del tone mapping | ambos | `AIR_GLSL` |
| Penachos, vapor y nubes hechos de volutas iluminadas, de un atlas dibujado al inicio | ambos | `buildPuffAtlas`, `PUFF_FRAG` |
| Casas esquemáticas instanciadas, desde la cuadrícula construida de 50 m | completo | `buildHouses` |
| Relación de píxeles reducida por pasos (0,75 como mínimo) cuando un fotograma tarda más de 1/28 s | completo | `keepPace` |

El mapa de sombras solo se vuelve a dibujar cuando se mueve el sol. Ambos niveles construyen el terreno en
workers y mantienen el reloj de reproducción en tiempo real.

## Punto de vista compartido

| Parámetro | Valor |
|-----------|-------|
| Ojo | x = −11.0 km, y = −7.6 km (marco local, origen en la cumbre 16.04498 N, −61.66389 W), 120 m sobre el nivel del mar |
| Rumbo | 55.9°, cámara horizontal apuntando al domo (13.4 km) |
| Encuadre | `homeGeom(W, H)`: 1 unidad de dibujo = 1/1000 de la tangente; cumbre al 64 % del ancho (pantallas anchas) |

El grabado se calcula con la misma proyección estenopeica y la misma mezcla de terreno que la página
3D, de modo que ambas imágenes se superponen.

## Límites conocidos

- El terreno es el actual; la edificación de 1976 es una estimación (dos de cada tres edificios no están fechados).
- No hay recuento oficial por municipio de los evacuados acogidos; los municipios de acogida proceden de la encuesta de de Vanssay.
- Las marcas de tejados y los trazos del mar en el grabado son ilustrativos.
- Las traducciones se hicieron con ayuda automática y se revisaron parcialmente.
