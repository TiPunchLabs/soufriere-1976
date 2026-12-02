# Développement

🇬🇧 [English](development.md) | 🇫🇷 **Français** | 🇪🇸 [Español](development.es.md)

## Prérequis

- Python 3 (uniquement pour servir le dossier en local)
- Un navigateur avec WebGL
- `pre-commit` (facultatif, pour les hooks de base)

## Lancer en local

```bash
python3 -m http.server 8770 --bind 127.0.0.1
```

Ouvrir <http://127.0.0.1:8770/>. Utiliser `?view=home`, `?d=YYYY-MM-DD` et `?lang=fr|en|es` sur
`soufriere-1976.html` pour tester les points d'entrée.

## Modifier

| Modification | Où |
|--------|-------|
| Textes de la page d'accueil (FR) | `index.html`, puis régénérer `index.en.html` / `index.es.html` |
| Légendes 3D, événements | Tableau `EVENTS` dans `soufriere-1976.html` (en français), puis le bloc `i18n` |
| Sources et approximations | `<dialog id="info">` dans `soufriere-1976.html` |
| Jetons de design | Variables `:root` de chaque page |

## Traductions

Les chaînes françaises servent de clés. La page 3D traduit à l'exécution à partir de son bloc JSON
`i18n` ; les fichiers EN/ES de la page d'accueil sont générés. Une chaîne absente d'un dictionnaire
retombe sur le français.

## Scripts de régénération

Les générateurs de données et de pages sont dans [`tools/`](../tools/README.fr.md) : préparation du
terrain et de la bathymétrie, rasters des communes et du bâti, gravure, constructeur de la page
d'accueil, i18n, passes sur les pages. Ce sont des passes ponctuelles, pas un build : les patchs de
pages ne sont pas idempotents et les téléchargements bruts ne sont pas versionnés. Modifier
directement le HTML pour les petits changements.

## Tests

Manuels : largeurs ordinateur (1440 × 900, 1024 × 722) et téléphone (390 × 844), mouvement réduit
activé et désactivé, les trois langues, la transition page d'accueil → 3D.

## Dépannage

| Symptôme | Cause |
|---------|-------|
| Page 3D blanche depuis `file://` | Servir en HTTP |
| La Grande-Terre disparaît en dézoomant loin | Précision de profondeur ; le plan proche de la caméra est à 0.5 |
| Texte affiché en français en EN/ES | Clé absente du dictionnaire |
