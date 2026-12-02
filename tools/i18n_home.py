"""Homepage in three languages. French strings are the keys.
collect: i18n_home.py collect fr.html keys.json
apply:   i18n_home.py apply fr.html dict.json lang out.html
"""
import json, re, sys
from bs4 import BeautifulSoup, NavigableString

mode, SRC = sys.argv[1:3]
soup = BeautifulSoup(open(SRC, encoding="utf-8").read(), "html.parser")
has = lambda s: bool(re.search(r"[A-Za-zÀ-ÿ]{2}", s or ""))
norm = lambda s: re.sub(r"\s+", " ", s).strip()
keys = []
D, lang = ({}, "fr") if mode == "collect" else (json.load(open(sys.argv[3])), sys.argv[4])


def t(s):
    keys.append(s)
    return D.get(s, s)


def walk(el):
    if el.name in ("script", "style") or el.has_attr("data-notr"):
        return
    for a in ("title", "aria-label", "alt", "data-l"):
        if el.has_attr(a) and has(el[a]):
            el[a] = t(el[a])
    own = [c for c in el.children if isinstance(c, NavigableString) and has(str(c))]
    if own:
        k = norm(el.decode_contents())
        v = t(k)
        if v != k:
            el.clear(); el.append(BeautifulSoup(v, "html.parser"))
        return
    for c in [c for c in el.children if getattr(c, "name", None)]:
        walk(c)


walk(soup.body)
soup.title.string = t(soup.title.string)
md = soup.find("meta", attrs={"name": "description"}); md["content"] = t(md["content"])
st = soup.find(id="str"); S = json.loads(st.string); st.string = json.dumps({k: t(v) for k, v in S.items()}, ensure_ascii=False)
if mode == "collect":
    json.dump(list(dict.fromkeys(keys)), open(sys.argv[3], "w"), ensure_ascii=False, indent=0)
    print("keys", len(set(keys)), sum(len(k) for k in set(keys)))
else:
    soup.html["lang"] = lang
    for a in soup.select(".langs a"):
        a["aria-current"] = "true" if a["data-lang"] == lang else "false"
    for a in soup.select('a[href^="soufriere-1976.html"]'):   # idempotent: an existing lang= is replaced
        h = re.sub(r"([?&])lang=[^&]*&?", r"\1", a["href"]).rstrip("?&")
        a["href"] = h + ("&" if "?" in h else "?") + "lang=" + lang
    sep = {"fr": None, "en": ",", "es": "."}[lang]
    if sep:   # thousands separator of the chart values
        for g in soup.select("[data-v]"):
            g["data-v"] = re.sub(r"[\s  ]", sep, g["data-v"])
    head = soup.head
    for l, f in (("fr", "index.html"), ("en", "index.en.html"), ("es", "index.es.html")):
        if not head.find("link", attrs={"rel": "alternate", "hreflang": l}):   # idempotent
            head.append(soup.new_tag("link", rel="alternate", hreflang=l, href=f))
    open(sys.argv[5], "w", encoding="utf-8").write(str(soup))
    missing = [k for k in dict.fromkeys(keys) if k not in D] if lang != "fr" else []
    print(lang, "written; untranslated keys:", len(missing))
    for k in missing[:8]:
        print("  ", k[:90])
