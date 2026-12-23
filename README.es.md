# La Soufrière 1976

🇬🇧 [English](README.md) | 🇫🇷 [Français](README.fr.md) | 🇪🇸 **Español**

Sitio documental y reconstrucción 3D de la crisis freática de 1976–77 de
La Soufrière, en Guadalupe: la erupción sin lava que llevó a la evacuación de
72 000 personas del sur de Basse-Terre durante tres meses y medio.

Cada fecha, cifra y lugar mostrado procede de una fuente citada; cuando las fuentes
discrepan, se muestran ambos valores. Disponible en francés, inglés y español.

## Contenido

| Archivo | Función |
|------|------|
| `index.html`, `index.en.html`, `index.es.html` | Página de inicio (FR / EN / ES): panorama grabado, cronología con sismicidad mensual, prensa de 1976, método y fuentes, para saber más |
| `soufriere-1976.html` | Reconstrucción Three.js autónoma (terreno, cronología, evacuación por municipio, datos censales); idioma mediante `?lang=fr\|en\|es` |
| `gravure.svg` | Grabado del macizo calculado a partir del terreno del IGN, desde el mismo punto de vista que la cámara 3D |
| `vue-relief.jpg`, `vue-reconstitution.jpg` | Figuras del método: terreno bruto frente a escena reconstruida, misma cámara |
| `tipunchlabs-encre.png` | Logotipo de TiPunchLabs, versión en tinta |
| `captures/` | Capturas de pantalla de revisión de diseño (escritorio y móvil) |

## Requisitos previos

Un navegador moderno con WebGL. Sin paso de compilación ni dependencias que instalar:
Three.js 0.170.0 se carga desde un CDN; las tipografías se sirven desde `fonts/`.

## Uso

Servir la carpeta por HTTP (abrir los archivos directamente con `file://` bloquea algunas
funciones del navegador):

```bash
python3 -m http.server 8770 --bind 127.0.0.1
# después abrir http://127.0.0.1:8770/
```

Enlaces directos a la página 3D:

| Parámetro | Efecto |
|-----------|--------|
| `?view=home` | Abre en el punto de vista del grabado de la página de inicio |
| `?d=1976-08-15` | Abre en el primer acontecimiento en esa fecha o después |
| `?lang=en` | Idioma de la interfaz (`fr`, `en`, `es`) |

## Fuentes de datos

IGN (RGE ALTI, BD TOPO, ADMIN EXPRESS), EMODnet Bathymetry, censo del INSEE,
OpenStreetMap, cronología del OVSG-IPGP, boletines SEAN del Smithsonian, J. de Vanssay
(1979). La lista completa, con las aproximaciones y los datos que faltan, está en el
cuadro de diálogo «Fuentes» de la página 3D y en [`doc/architecture.es.md`](doc/architecture.es.md).

## Pre-commit

```bash
pre-commit install
pre-commit run --all-files
```

## Contribuciones

Para señalar un error o proponer una mejora, abra una issue:
<https://github.com/TiPunchLabs/soufriere-1976/issues/new> (se necesita una cuenta de GitHub).

Indique por favor:

- la URL de la página y el idioma en que la estaba leyendo;
- para un error de visualización: su dispositivo y su navegador, y una captura de pantalla si es útil;
- para una corrección factual: la fecha, la cifra o el lugar en cuestión, y una fuente que se
  pueda citar (cada dato que muestra el sitio tiene su fuente).

Las issues pueden redactarse en francés, inglés o español.

<!-- À CONFIRMER (Xavier) : faut-il proposer un autre moyen de contact aux personnes sans compte GitHub ? -->

## Licencia

Código: MIT, véase [LICENSE](LICENSE). Los datos de terceros incluidos conservan su propia
licencia (Etalab 2.0, ODbL, condiciones de EMODnet), indicadas en el mismo archivo.

Una creación de TiPunchLabs — <https://xgueret.tipunchlabs.fr/>
