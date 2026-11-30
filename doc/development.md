# Development

## Prerequisites

- Python 3 (only to serve the folder locally)
- A browser with WebGL
- `pre-commit` (optional, for the base hooks)

## Run locally

```bash
python3 -m http.server 8770 --bind 127.0.0.1
```

Open <http://127.0.0.1:8770/>. Use `?view=home`, `?d=YYYY-MM-DD` and `?lang=fr|en|es` on
`soufriere-1976.html` to test entry points.

## Editing

| Change | Where |
|--------|-------|
| Homepage copy (FR) | `index.html`, then regenerate `index.en.html` / `index.es.html` |
| 3D captions, events | `EVENTS` array in `soufriere-1976.html` (French), then the `i18n` block |
| Sources and approximations | `<dialog id="info">` in `soufriere-1976.html` |
| Design tokens | `:root` variables in each page |

## Translations

French strings are the keys. The 3D page translates at runtime from its `i18n` JSON block; the
homepage EN/ES files are generated. A string missing from a dictionary falls back to French.

## Regeneration scripts — to bring into the repository

The data and page generators were written during the design sessions and are **not yet in this
repository**: terrain and bathymetry preparation, commune and built-up rasters, engraving
(`gravure.py`), homepage builder, i18n collection/apply, page patches. Until they are copied
under `tools/`, regenerating the engraving, the EN/ES homepages or the embedded data is not
reproducible. Edit the HTML directly for small changes.

## Testing

Manual: desktop (1440 × 900, 1024 × 722) and phone (390 × 844) widths, reduced motion on and
off, the three languages, the homepage → 3D transition.

## Troubleshooting

| Symptom | Cause |
|---------|-------|
| Blank 3D page from `file://` | Serve over HTTP |
| Grande-Terre disappears when zoomed far out | Depth precision; camera near plane is 0.5 |
| Text shows in French on EN/ES | Key missing from the dictionary |
