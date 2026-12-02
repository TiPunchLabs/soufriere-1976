"""Move the geographic data blocks out of soufriere-1976.html into two fingerprinted files.

One-off page pass (perf mission, 2026-12): the five `<script type="application/json">` blocks
dem, osm, roads, communes and wide become
  data/geo.<hash>.json  the same JSON, each base64 gzip blob replaced by {"bin": [offset, length]}
  data/geo.<hash>.bin   the gzip blobs, decoded from base64 and concatenated (bytes unchanged)
so they download in parallel with the page, cache as immutable files and skip the base64 decode.
The i18n and glossary blocks stay in the page. Prints the two file names; the page code that
references them is edited by hand. Not idempotent: it needs a page that still embeds the blocks.

usage: python3 tools/split_data.py PAGE.html OUT_DIR
"""
import base64
import hashlib
import json
import os
import re
import sys

BLOCKS = ["dem", "osm", "roads", "communes", "wide"]


def main() -> None:
    """Extract the blocks, write the two data files, print their names."""
    page, out = sys.argv[1], sys.argv[2]
    html = open(page, encoding="utf-8").read()
    geo, blob = {}, bytearray()

    def split(o: object) -> object:
        """Replace base64 gzip strings (magic H4sI) by offsets into the binary file."""
        if isinstance(o, dict):
            return {k: split(v) for k, v in o.items()}
        if isinstance(o, list):
            return [split(v) for v in o]
        if isinstance(o, str) and len(o) > 1000 and o.startswith("H4sI"):
            raw = base64.b64decode(o, validate=True)
            ref = {"bin": [len(blob), len(raw)]}
            blob.extend(raw)
            return ref
        return o

    for bid in BLOCKS:
        m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % bid, html, re.S)
        if not m:
            raise SystemExit(f"block {bid} not found: page already split?")
        geo[bid] = split(json.loads(m.group(1)))
    text = json.dumps(geo, ensure_ascii=False, separators=(",", ":")).encode()
    os.makedirs(out, exist_ok=True)
    names = []
    for ext, data in (("json", text), ("bin", bytes(blob))):
        name = f"geo.{hashlib.sha256(data).hexdigest()[:10]}.{ext}"
        open(os.path.join(out, name), "wb").write(data)
        names.append(name)
    print(*names)


if __name__ == "__main__":
    main()
