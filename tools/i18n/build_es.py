"""Build es.json from keys.json and es_lines.txt, then validate."""
import json
import re

keys: list[str] = json.load(open("keys.json", encoding="utf-8"))
lines = open("es_lines.txt", encoding="utf-8").read().split("\n")
if lines[-1] == "":
    lines.pop()
assert len(lines) == len(keys) == 402, (len(lines), len(keys))
out: dict[str, str] = {}
for i, (k, line) in enumerate(zip(keys, lines)):
    idx, val = line.split("|", 1)
    assert int(idx) == i, (idx, i)
    if val == "=":
        val = k
    if k.endswith(" ") and not val.endswith(" "):
        val += " "
    out[k] = val
json.dump(out, open("es.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

es = json.load(open("es.json", encoding="utf-8"))
assert set(es) == set(keys) and len(es) == 402
bad = 0
strip_title = lambda t: re.sub(r'title="[^"]*"', "", t)
for i, k in enumerate(keys):
    v = es[k]
    probs = []
    if set(re.findall(r"\{\w+\}", k)) != set(re.findall(r"\{\w+\}", v)):
        probs.append("placeholder")
    if k.count("<") != v.count("<"):
        probs.append("lt-count")
    if [strip_title(t) for t in re.findall(r"<[^>]+>", k)] != [strip_title(t) for t in re.findall(r"<[^>]+>", v)]:
        probs.append("tags")
    if re.findall(r"&\w+;", k) != re.findall(r"&\w+;", v):
        probs.append("entities")
    if (k[:1] == " ") != (v[:1] == " ") or (k[-1:] == " ") != (v[-1:] == " "):
        probs.append("edge-space")
    nk = sorted(re.findall(r"\d+", re.sub(r"(\d) (?=\d{3}\b)", r"\1", k)))
    nv = sorted(re.findall(r"\d+", re.sub(r"(\d) (?=\d{3}\b)", r"\1", v)))
    if nk != nv:
        probs.append(f"numbers {sorted(set(nk) ^ set(nv))}")
    if re.search(r" [:;?!]", re.sub(r"<[^>]+>|«[^»]*»", "", v)):
        probs.append("fr-punct")
    if not v.strip():
        probs.append("empty")
    if probs:
        bad += 1
        print(i, probs, "\n  ", k[:110], "\n  ", v[:110])
print("keys:", len(es), "issues:", bad, "identical:", sum(es[k] == k for k in keys))
