# Desarrollo

🇬🇧 [English](development.md) | 🇫🇷 [Français](development.fr.md) | 🇪🇸 **Español**

## Requisitos previos

- Python 3 (solo para servir la carpeta en local)
- Un navegador con WebGL
- `pre-commit` (opcional, para los hooks básicos)

## Ejecutar en local

```bash
python3 -m http.server 8770 --bind 127.0.0.1
```

Abrir <http://127.0.0.1:8770/>. Usar `?view=home`, `?d=YYYY-MM-DD` y `?lang=fr|en|es` en
`soufriere-1976.html` para probar los puntos de entrada.

## Edición

| Cambio | Dónde |
|--------|-------|
| Textos de la página de inicio (FR) | `index.html`, después regenerar `index.en.html` / `index.es.html` |
| Leyendas 3D, acontecimientos | Matriz `EVENTS` en `soufriere-1976.html` (en francés), después el bloque `i18n` |
| Fuentes y aproximaciones | `<dialog id="info">` en `soufriere-1976.html` |
| Tokens de diseño | Variables `:root` de cada página |

## Traducciones

Las cadenas en francés son las claves. La página 3D traduce en tiempo de ejecución a partir de su
bloque JSON `i18n`; los archivos EN/ES de la página de inicio se generan. Una cadena que falta en un
diccionario recurre al francés.

## Scripts de regeneración

Los generadores de datos y de páginas están en [`tools/`](../tools/README.es.md): preparación del
terreno y de la batimetría, rásteres de municipios y de edificación, grabado, constructor de la página
de inicio, i18n, pasadas sobre las páginas. Son pasadas puntuales, no una compilación: los parches de
páginas no son idempotentes y las descargas brutas no están versionadas. Editar el HTML directamente
para cambios pequeños.

## Pruebas

Manuales: anchos de escritorio (1440 × 900, 1024 × 722) y de teléfono (390 × 844), movimiento
reducido activado y desactivado, los tres idiomas, la transición página de inicio → 3D.

## Solución de problemas

| Síntoma | Causa |
|---------|-------|
| Página 3D en blanco desde `file://` | Servir por HTTP |
| Grande-Terre desaparece al alejar mucho el zoom | Precisión de profundidad; el plano cercano de la cámara es 0.5 |
| El texto aparece en francés en EN/ES | Falta la clave en el diccionario |
