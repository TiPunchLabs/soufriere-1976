"""Glossary (« Lexique ») pass: one source, tools/glossary.json, embedded identically in every page.

build: python3 tools/glossary.py build   (run from the repository root)
  - embeds <script id="glossary"> (data) and <script id="lexique-js"> (tools/lexique.js) in
    soufriere-1976.html and index.html, replacing earlier copies;
  - renders the French « Lexique » section of index.html and its nav link;
  - adds the section's strings to tools/i18n/en.json and es.json, keyed as i18n_home.py keys them;
  - regenerates index.en.html and index.es.html with i18n_home.py apply.
check: python3 tools/glossary.py check   (exit 1 if a copy differs from the source)
Idempotent: running build twice gives the same files.
"""
import json, re, subprocess, sys
from html import escape
from bs4 import BeautifulSoup, NavigableString

PAGES = ["soufriere-1976.html", "index.html", "index.en.html", "index.es.html"]
SEC_RX = re.compile(r'<section id="lexique">.*?</section>', re.S)
has = lambda s: bool(re.search(r"[A-Za-zÀ-ÿ]{2}", s or ""))
norm = lambda s: re.sub(r"\s+", " ", s).strip()


def read(p):
    return open(p, encoding="utf-8").read()


def write(p, s):
    open(p, "w", encoding="utf-8").write(s)


def data_block():
    """The embedded data: compact JSON, with '</' escaped so it cannot close the script element."""
    d = json.loads(read("tools/glossary.json"))
    s = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f'<script id="glossary" type="application/json">{s}</script>'


def js_block():
    return f'<script id="lexique-js">\n{read("tools/lexique.js").rstrip()}\n</script>'


BLOCK_RX = {"glossary": re.compile(r'<script id="glossary" type="application/json">.*?</script>', re.S),
            "lexique-js": re.compile(r'<script id="lexique-js">.*?</script>', re.S)}


def embed(html, anchor):
    """Replace both blocks, or insert them just before `anchor` (first occurrence)."""
    for key, block in (("glossary", data_block()), ("lexique-js", js_block())):
        if BLOCK_RX[key].search(html):
            html = BLOCK_RX[key].sub(lambda m: block, html, count=1)
        else:
            i = html.index(anchor)
            html = html[:i] + block + "\n" + html[i:]
    return html


def section(lang):
    """Static « Lexique » section of the homepage in one language (French goes into index.html)."""
    d = json.loads(read("tools/glossary.json"))
    ui = d["ui"][lang]
    L = ['<section id="lexique">', '<div class="wrap">',
         f'<h2 class="sec-h disp"><span>{escape(ui["title"], False)}</span></h2>',
         f'<p class="intro">{escape(ui["intro"], False)}</p>', '<div class="lex">']
    for g, names in d["groups"].items():
        items = [e for e in d["entries"] if e["group"] == g]
        if not items:
            continue
        L += ['<div class="lex-g">', f"<h3>{escape(names[lang], False)}</h3>", "<dl>"]
        for e in items:
            src = " ; ".join(f'<cite data-notr="">{escape(s["t"], False)}</cite>'
                             + (f' <span>{escape(ui["comp"], False)}</span>' if s.get("c") else "") for s in e["src"])
            L += [f'<div class="lx-e" id="lx-{e["id"]}" tabindex="-1">',
                  f"<dt>{escape(e[lang]['term'], False)}</dt>",
                  f"<dd><p>{escape(e[lang]['def'], False)}</p>",
                  f'<p class="lx-src"><span>{escape(ui["src"], False)}</span> {src}</p></dd>', "</div>"]
        L += ["</dl>", "</div>"]
    L += ["</div>", "</div>", "</section>"]
    return "\n".join(L)


def keys_of(fragment):
    """Translation keys of a fragment, computed exactly as tools/i18n_home.py walk() does."""
    out = []

    def walk(el):
        if el.name in ("script", "style") or el.has_attr("data-notr"):
            return
        for a in ("title", "aria-label", "alt", "data-l"):
            if el.has_attr(a) and has(el[a]):
                out.append(el[a])
        own = [c for c in el.children if isinstance(c, NavigableString) and has(str(c))]
        if own:
            out.append(norm(el.decode_contents()))
            return
        for c in [c for c in el.children if getattr(c, "name", None)]:
            walk(c)

    walk(BeautifulSoup(fragment, "html.parser").find("section"))
    return out


def home_fr(html):
    """Insert or refresh the French section (before </main>) and the nav link."""
    sec = section("fr")
    if SEC_RX.search(html):
        html = SEC_RX.sub(lambda m: sec, html, count=1)
    else:
        html = html.replace("</main>", sec + "\n</main>", 1)
    link = '<a href="#lexique">Lexique</a>'
    if link not in html:
        html = html.replace('<a href="#plus-loin">Aller plus loin</a>\n', '<a href="#plus-loin">Aller plus loin</a>\n' + link + "\n", 1)
    return html


def dictionaries():
    """Add the section strings to the EN/ES dictionaries (FR key → translation), keeping existing entries."""
    fr = keys_of(section("fr"))
    for lang in ("en", "es"):
        tr = keys_of(section(lang))
        assert len(fr) == len(tr), (lang, len(fr), len(tr))
        p = f"tools/i18n/{lang}.json"
        D = json.loads(read(p))
        D.update({"Lexique": json.loads(read("tools/glossary.json"))["ui"][lang]["title"]})
        for k, v in zip(fr, tr):
            if D.get(k, v) != v:
                print(f"  {lang}: key reused with another value, kept the new one: {k[:60]}")
            D[k] = v
        write(p, json.dumps(D, ensure_ascii=False) + "\n")   # same layout as the existing files


def build():
    write("soufriere-1976.html", embed(read("soufriere-1976.html"), '<script type="application/json" id="i18n">'))
    write("index.html", embed(home_fr(read("index.html")), '<script id="str" type="application/json">'))
    dictionaries()
    for lang in ("en", "es"):
        subprocess.run([sys.executable, "tools/i18n_home.py", "apply", "index.html", f"tools/i18n/{lang}.json", lang,
                        f"index.{lang}.html"], check=True)
    return check()


def check():
    """Every page carries byte-identical copies of the source blocks; the FR section matches the source."""
    ok = True
    want = {"glossary": data_block(), "lexique-js": js_block()}
    for p in PAGES:
        html = read(p)
        for key, block in want.items():
            found = BLOCK_RX[key].findall(html)
            same = len(found) == 1 and found[0] == block
            ok &= same
            print(f"{p:22} {key:11} copies={len(found)} identical={same}")
    sec = SEC_RX.search(read("index.html"))
    same = bool(sec) and sec.group(0) == section("fr")
    ok &= same
    print(f"index.html             section     up to date={same}")
    for p in ("index.en.html", "index.es.html"):
        html = read(p)
        n_href = html.count('hreflang="en"')
        n_lang = len(re.findall(r"lang=\w+&amp;lang=|lang=\w+&lang=", html))
        ok &= n_href == 1 and n_lang == 0
        print(f"{p:22} hreflang(en)={n_href} doubled lang params={n_lang}")
    print("OK" if ok else "MISMATCH")
    return ok


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    sys.exit(0 if {"build": build, "check": check}[cmd]() else 1)
