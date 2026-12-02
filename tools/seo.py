"""Search and AI-crawler readability passes (mission seo-geo). Idempotent.

build: python3 tools/seo.py build   (run from the repository root)
  - homepage « Voir ce moment en 3D » links get an aria-label carrying their date (FR in index.html,
    EN/ES strings composed from the existing translations of the link text and of the date);
  - EN/ES translations of the page titles go into tools/i18n/en.json, es.json (homepage) and into
    tools/i18n/tr.json plus the embedded i18n block of soufriere-1976.html (3D page);
  - soufriere-1976.html gets a <noscript> chronology: the caption of every major event (title, time,
    text, sources) exactly as EVENTS holds it, grouped by year. Days are not printed: several events
    sit on a placeholder day (mid-month), and the titles already carry the documented dates;
  - regenerates index.en.html and index.es.html with i18n_home.py apply.
check: python3 tools/seo.py check   verifies that all of the above is up to date.
Needs node (to evaluate the EVENTS literal) and beautifulsoup4 (i18n_home.py).
"""
import html, json, os, re, subprocess, sys, tempfile

HOME_TITLE = {"La Soufrière 1976 : éruption phréatique et évacuation en Guadeloupe": {
    "en": "La Soufrière 1976: phreatic eruption and evacuation in Guadeloupe",
    "es": "La Soufrière 1976: erupción freática y evacuación en Guadalupe"}}
TITLE_3D = {"La Soufrière 1976–1977 : reconstitution 3D de la crise phréatique en Guadeloupe": {
    "en": "La Soufrière 1976–1977: 3D reconstruction of the phreatic crisis in Guadeloupe",
    "es": "La Soufrière 1976–1977: reconstrucción 3D de la crisis freática en Guadalupe"}}
LINK = "Voir ce moment en 3D"
LINK_RX = re.compile(r'<a(?: aria-label="[^"]*")? class="quiet" href="soufriere-1976\.html\?d=([0-9-]+)&amp;lang=fr">' + LINK + "</a>")
I18N_RX = re.compile(r'(<script type="application/json" id="i18n">)(.*?)(</script>)', re.S)
NOSCRIPT_RX = re.compile(r'<noscript id="chronologie-texte">.*?</noscript>\n', re.S)
NOSCRIPT_STYLE = ("position:fixed;inset:0;z-index:20;overflow:auto;box-sizing:border-box;padding:24px max(16px,calc(50vw - 380px));"
                  "background:#f3ecdc;color:#14110f;font:400 16px/1.5 Spectral,Georgia,serif")


def read(p: str) -> str:
    """Read a UTF-8 file."""
    return open(p, encoding="utf-8").read()


def write(p: str, s: str) -> None:
    """Write a UTF-8 file."""
    open(p, "w", encoding="utf-8").write(s)


def home_dates(page: str) -> dict[str, str]:
    """Map each chronology <time datetime> of the homepage to its French text."""
    return dict(re.findall(r'<time datetime="([0-9-]+)">([^<]+)</time>', page))


def label(date_text: str) -> str:
    """French aria-label of a « Voir ce moment en 3D » link."""
    return f"{LINK}, {date_text}"


def with_labels(page: str) -> str:
    """index.html with the dated aria-labels on the 3D deep links."""
    dates = home_dates(page)
    return LINK_RX.sub(lambda m: f'<a aria-label="{label(dates[m.group(1)])}" class="quiet" href="soufriere-1976.html?d={m.group(1)}&amp;lang=fr">{LINK}</a>', page)


def home_dicts(page: str) -> dict[str, dict[str, str]]:
    """en.json / es.json with the title and link-label entries added."""
    out = {}
    for lang in ("en", "es"):
        D = json.loads(read(f"tools/i18n/{lang}.json"))
        for fr, tr in HOME_TITLE.items():
            D[fr] = tr[lang]
        for d in sorted(set(LINK_RX.findall(page))):
            fr_date = home_dates(page)[d]
            D[label(fr_date)] = f"{D[LINK]}, {D[fr_date]}"
        out[lang] = D
    return out


def majors(page: str) -> list[dict]:
    """Major events (those with a caption) of the 3D page, evaluated from the EVENTS and SRC literals."""
    src = re.search(r"\nconst SRC = \{.*?\};\n", page, re.S).group(0)
    ev = re.search(r"\nconst EVENTS = \[.*?\n\];\n", page, re.S).group(0)
    js = ("const stub = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 0 : stub, apply: () => stub });\n"
          "const scope = new Proxy({}, { has: (t, k) => typeof k === 'string' && !(k in globalThis) && k !== 'SRC' && k !== 'EVENTS',"
          " get: (t, k) => k === Symbol.unscopables ? undefined : stub });\n"
          "with (scope) {" + src + ev +
          "process.stdout.write(JSON.stringify(EVENTS.filter(e => e.dwell).map(e => ({ d: e.d, tl: e.tl || null, title: e.title, text: e.text, src: e.src }))));}")
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)


def noscript(events: list[dict]) -> str:
    """The <noscript> chronology block of the 3D page."""
    e = lambda s: html.escape(s, quote=False)
    out = [f'<noscript id="chronologie-texte"><section lang="fr" style="{NOSCRIPT_STYLE}">',
           '<h2><a href="index.html#chronologie">Chronologie</a></h2>']
    for year in sorted({ev["d"][:4] for ev in events}):
        out.append(f"<h3>{year}</h3>\n<ol>")
        for ev in (ev for ev in events if ev["d"][:4] == year):
            tl = f"<p>{e(ev['tl'])}</p>" if ev["tl"] else ""
            out.append(f"<li><h4>{e(ev['title'])}</h4>{tl}<p>{e(ev['text'])}</p><p>Sources : {e(ev['src'])}</p></li>")
        out.append("</ol>")
    out.append("</section></noscript>\n")
    return "\n".join(out)


def page_3d(page: str) -> str:
    """soufriere-1976.html with the noscript chronology and the 3D title translations."""
    block = noscript(majors(page))
    page = NOSCRIPT_RX.sub(lambda m: block, page) if NOSCRIPT_RX.search(page) else page.replace("</header>\n", "</header>\n" + block, 1)
    m = I18N_RX.search(page)
    T = json.loads(m.group(2))
    for fr, tr in TITLE_3D.items():
        for lang in ("en", "es"):
            T[lang][fr] = tr[lang]
    body = json.dumps(T, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return page[:m.start(2)] + body + page[m.end(2):]


def tr_json() -> dict:
    """tools/i18n/tr.json (source of the 3D page dictionary) with the 3D title entries."""
    T = json.loads(read("tools/i18n/tr.json"))
    for fr, tr in TITLE_3D.items():
        for lang in ("en", "es"):
            T[lang][fr] = tr[lang]
    return T


def generated(lang: str) -> str:
    """The EN or ES homepage as i18n_home.py apply produces it from the current sources."""
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, f"index.{lang}.html")
        subprocess.run([sys.executable, "tools/i18n_home.py", "apply", "index.html", f"tools/i18n/{lang}.json", lang, out],
                       check=True, capture_output=True)
        return read(out)


def targets() -> dict[str, str]:
    """Expected content of every file this pass owns, computed from the current sources."""
    home = with_labels(read("index.html"))
    want = {"index.html": home, "soufriere-1976.html": page_3d(read("soufriere-1976.html")),
            "tools/i18n/tr.json": json.dumps(tr_json(), ensure_ascii=False) + "\n"}
    for lang, D in home_dicts(home).items():
        want[f"tools/i18n/{lang}.json"] = json.dumps(D, ensure_ascii=False) + "\n"
    return want


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        for p, s in targets().items():
            if read(p) != s:
                write(p, s); print("updated", p)
        for lang in ("en", "es"):
            write(f"index.{lang}.html", generated(lang)); print("regenerated", f"index.{lang}.html")
    elif cmd == "check":
        stale = [p for p, s in targets().items() if read(p) != s]
        stale += [f"index.{lang}.html" for lang in ("en", "es") if read(f"index.{lang}.html") != generated(lang)]
        print("stale:", ", ".join(stale) if stale else "none")
        sys.exit(1 if stale else 0)
    else:
        sys.exit(__doc__)
