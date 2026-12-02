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

## Niveles de renderizado (página 3D)

Las pantallas táctiles del tamaño de un teléfono o de una tableta pequeña (`pointer: coarse`, lado
corto de la pantalla ≤ 900 px) reciben el nivel ligero: material de terreno Lambert con el ruido de
color integrado en los vértices, capa de ceniza integrada en una textura de 256² cuando cambia, texel
de evacuación de 50 m más cercano, sin sombras proyectadas, relación de píxeles 1, sin antialiasing,
una revelación más corta, y fotogramas dibujados solo cuando cambia la vista. Las demás pantallas
reciben el nivel completo (aspecto sin cambios; el mapa de sombras solo se vuelve a dibujar cuando se
mueve el sol). `?tier=lite|full` fuerza uno de ellos. Ambos niveles construyen el terreno en workers y
mantienen el reloj de reproducción en tiempo real.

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
