"""« À propos » section: EN/ES strings, keyed on the French section of index.html.

run: python3 tools/about_i18n.py   (from the repository root)
  - reads <section id="a-propos"> in index.html (the French copy is the reference, edit it there);
  - pairs its translation keys with the EN/ES copies below, in document order;
  - adds them and the nav label to tools/i18n/en.json and es.json;
  - regenerates index.en.html and index.es.html with i18n_home.py apply.
Idempotent: safe to rerun after editing the copy or rebasing (the dictionaries are rewritten, not merged by hand).
"""
import json
import re
import subprocess
import sys

sys.path.insert(0, "tools")
from glossary import keys_of  # noqa: E402

NAV = {"en": "About", "es": "Acerca de"}

GH = "https://github.com/TiPunchLabs/soufriere-1976"
LIC = GH + "/blob/main/LICENSE"
EXT = 'rel="noopener" target="_blank"'
PROJ = "https://xgueret.tipunchlabs.fr/projects/"

COPY = {
    "en": [
        "About",
        "Why this site exists, how it is built and how to contribute.",
        "Why",
        "For the fiftieth anniversary of the crisis (1976–2026), I wanted to build this site by putting AI-assisted "
        "development to work for a project that gathers information about Guadeloupe. "
        f'It may be the first of a series of <a href="{PROJ}" {EXT}>TiPunchLabs projects</a>.',
        "Every date, figure and place shown comes from a cited source. When sources disagree, both values are given.",
        "How",
        "This documentary page, and a 3D reconstruction of the massif on the IGN terrain, computed in the browser "
        "with Three.js. In French, English and Spanish.",
        "A static site, with no account, no cookie and no audience measurement. "
        "Only the language chosen for the 3D view is kept in your browser.",
        "Reconstruction and sources",
        "Contribute",
        "The whole site is public on GitHub, along with the scripts that prepared the data. "
        "A wrong date, a missing or more precise source: open an issue with the reference. Pull requests are welcome.",
        f'Code under the <a href="{LIC}" {EXT}>MIT licence</a>; third-party data and the logo keep their own terms.',
        "The repository on GitHub",
        "Contact: TiPunchLabs",
    ],
    "es": [
        "Acerca de",
        "Por qué existe este sitio, cómo está hecho y cómo contribuir.",
        "Por qué",
        "Para los cincuenta años de la crisis (1976–2026), quise crear este sitio poniendo el desarrollo asistido "
        "por IA al servicio de un proyecto que reúne información sobre Guadalupe. "
        f'Quizá sea el primero de una serie de <a href="{PROJ}" {EXT}>proyectos de TiPunchLabs</a>.',
        "Cada fecha, cifra y lugar mostrados proceden de una fuente citada. "
        "Cuando las fuentes difieren, se dan ambos valores.",
        "Cómo",
        "Esta página documental y una reconstrucción 3D del macizo sobre el relieve del IGN, calculada en el navegador "
        "con Three.js. En francés, inglés y español.",
        "Un sitio estático, sin cuenta, sin cookies ni medición de audiencia. "
        "Solo el idioma elegido para la vista 3D se guarda en tu navegador.",
        "Reconstrucción y fuentes",
        "Participar",
        "Todo el sitio es público en GitHub, con los scripts que prepararon los datos. "
        "Una fecha errónea, una fuente que falta o más precisa: abre una issue con la referencia. "
        "Las pull requests son bienvenidas.",
        f'Código bajo <a href="{LIC}" {EXT}>licencia MIT</a>; los datos de terceros y el logotipo conservan sus propias condiciones.',
        "El repositorio en GitHub",
        "Contacto: TiPunchLabs",
    ],
}


def section_keys() -> list[str]:
    """Translation keys of the French « À propos » section, as i18n_home.py computes them."""
    html = open("index.html", encoding="utf-8").read()
    m = re.search(r'<section id="a-propos">.*?</section>', html, re.S)
    assert m, "no <section id=\"a-propos\"> in index.html"
    return keys_of(m.group(0))


def main() -> None:
    """Write the EN/ES strings into the dictionaries and regenerate the translated homepages."""
    fr = section_keys()
    for lang, tr in COPY.items():
        assert len(fr) == len(tr), (lang, len(fr), len(tr), fr)
        p = f"tools/i18n/{lang}.json"
        D = json.load(open(p, encoding="utf-8"))
        D["À propos"] = NAV[lang]
        for k, v in zip(fr, tr):
            if D.get(k, v) != v:
                print(f"  {lang}: key reused with another value, kept the new one: {k[:60]}")
            D[k] = v
        open(p, "w", encoding="utf-8").write(json.dumps(D, ensure_ascii=False) + "\n")
        subprocess.run([sys.executable, "tools/i18n_home.py", "apply", "index.html", p, lang, f"index.{lang}.html"],
                       check=True)


if __name__ == "__main__":
    main()
