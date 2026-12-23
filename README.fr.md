# La Soufrière 1976

🇬🇧 [English](README.md) | 🇫🇷 **Français** | 🇪🇸 [Español](README.es.md)

Site documentaire et reconstitution 3D de la crise phréatique de 1976–77 de
La Soufrière, en Guadeloupe : l'éruption sans lave qui a conduit à l'évacuation de
72 000 personnes du sud de la Basse-Terre pendant trois mois et demi.

Chaque date, chiffre et lieu affiché provient d'une source citée ; quand les sources
divergent, les deux valeurs sont affichées. Disponible en français, en anglais et en espagnol.

## Contenu

| Fichier | Rôle |
|------|------|
| `index.html`, `index.en.html`, `index.es.html` | Page d'accueil (FR / EN / ES) : panorama gravé, chronologie avec sismicité mensuelle, presse de 1976, méthode et sources, pour aller plus loin |
| `soufriere-1976.html` | Reconstitution Three.js autonome (terrain, chronologie, évacuation par commune, données de recensement) ; langue via `?lang=fr\|en\|es` |
| `gravure.svg` | Gravure du massif calculée à partir du terrain IGN, depuis le même point de vue que la caméra 3D |
| `vue-relief.jpg`, `vue-reconstitution.jpg` | Figures de méthode : terrain brut et scène reconstituée, même caméra |
| `tipunchlabs-encre.png` | Logo TiPunchLabs, version encre |
| `captures/` | Captures d'écran de revue de design (ordinateur et mobile) |

## Prérequis

Un navigateur récent avec WebGL. Aucune étape de build et aucune dépendance à installer :
Three.js 0.170.0 est chargé depuis un CDN ; les polices sont servies depuis `fonts/`.

## Utilisation

Servir le dossier en HTTP (ouvrir les fichiers directement en `file://` bloque certaines
fonctionnalités du navigateur) :

```bash
python3 -m http.server 8770 --bind 127.0.0.1
# puis ouvrir http://127.0.0.1:8770/
```

Liens profonds vers la page 3D :

| Paramètre | Effet |
|-----------|--------|
| `?view=home` | Ouvre sur le point de vue de la gravure de la page d'accueil |
| `?d=1976-08-15` | Ouvre sur le premier événement à cette date ou après |
| `?lang=en` | Langue de l'interface (`fr`, `en`, `es`) |

## Sources des données

IGN (RGE ALTI, BD TOPO, ADMIN EXPRESS), EMODnet Bathymetry, recensement INSEE,
OpenStreetMap, chronologie OVSG-IPGP, bulletins SEAN de la Smithsonian, J. de Vanssay
(1979). La liste complète, avec les approximations et les données manquantes, figure dans la
boîte de dialogue « Sources » de la page 3D et dans [`doc/architecture.fr.md`](doc/architecture.fr.md).

## Pre-commit

```bash
pre-commit install
pre-commit run --all-files
```

## Contributions

Pour signaler une erreur ou proposer une amélioration, ouvrez une issue :
<https://github.com/TiPunchLabs/soufriere-1976/issues/new> (un compte GitHub est nécessaire).

Merci d'indiquer :

- l'URL de la page et la langue dans laquelle vous la lisiez ;
- pour un bug d'affichage : votre appareil et votre navigateur, et une capture d'écran si utile ;
- pour une correction factuelle : la date, le chiffre ou le lieu concerné, et une source
  citable (chaque fait affiché sur le site est sourcé).

Les issues peuvent être rédigées en français, en anglais ou en espagnol.

<!-- À CONFIRMER (Xavier) : faut-il proposer un autre moyen de contact aux personnes sans compte GitHub ? -->

## Licence

Code : MIT, voir [LICENSE](LICENSE). Les données tierces embarquées conservent leur propre
licence (Etalab 2.0, ODbL, conditions EMODnet), listées dans le même fichier.

Une création TiPunchLabs — <https://xgueret.tipunchlabs.fr/>
