"""Build commune boundaries and built-up density grids (c. 1976 estimate and today).

Inputs (argv): communes.json (ADMIN EXPRESS), bat.json (BD TOPO buildings: lon, lat, area, year, usage, light),
               dem.json (for the region frame), output path.
"""
import base64, collections, gzip, json, math, sys
import numpy as np
from scipy import ndimage

COMMUNES, BAT, DEM, OUT = sys.argv[1:5]
LAT0, LON0 = 16.04498, -61.66389
KLAT = 110.60
KLON = 111.32 * math.cos(math.radians(16.045))
YEAR = 1976
CELL = 0.05  # km


def loc(lon, lat):
    return (lon - LON0) * KLON, (lat - LAT0) * KLAT


def dp(pts, eps):
    """Douglas-Peucker simplification (km)."""
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0]), np.array(pts[-1])
    ab = b - a
    L = np.hypot(*ab) or 1e-12
    P = np.array(pts[1:-1])
    d = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L
    i = int(np.argmax(d))
    if d[i] > eps:
        return dp(pts[:i + 2], eps)[:-1] + dp(pts[i + 1:], eps)
    return [pts[0], pts[-1]]


frame = json.load(open(DEM))["region"]
x0, x1, yb, yt = frame["x0"], frame["x1"], frame["yBot"], frame["yTop"]

# ---- Inter-commune boundaries: keep only segments shared by two polygons, chain them
d = json.load(open(COMMUNES))
seg = collections.Counter()
for f in d["features"]:
    for poly in f["geometry"]["coordinates"]:
        for ring in poly:
            for a, b in zip(ring, ring[1:]):
                seg[tuple(sorted([tuple(a[:2]), tuple(b[:2])]))] += 1
shared = [k for k, v in seg.items() if v == 2]
adj = collections.defaultdict(list)
for a, b in shared:
    adj[a].append(b)
    adj[b].append(a)
used = set()
lines = []
for a, b in shared:
    if (a, b) in used:
        continue
    used.add((a, b)); used.add((b, a))
    line = [a, b]
    for end in (0, 1):  # extend both ways through degree-2 nodes
        while True:
            tip = line[-1] if end else line[0]
            prev = line[-2] if end else line[1]
            nxt = [n for n in adj[tip] if n != prev and (tip, n) not in used]
            if len(adj[tip]) != 2 or not nxt:
                break
            n = nxt[0]
            used.add((tip, n)); used.add((n, tip))
            if end:
                line.append(n)
            else:
                line.insert(0, n)
    lines.append(line)
bounds = []
for line in lines:
    P = [loc(*p) for p in line]
    P = [p for p in P if x0 - 1 <= p[0] <= x1 + 1 and yb - 1 <= p[1] <= yt + 1]
    if len(P) < 2:
        continue
    S = dp(P, 0.012)
    bounds.append([[round(x, 3), round(y, 3)] for x, y in S])
print("boundary lines", len(bounds), "pts", sum(len(b) for b in bounds))

# ---- Built-up coverage grids
W = int(round((x1 - x0) / CELL)); H = int(round((yt - yb) / CELL))
old = np.zeros((H, W)); new = np.zeros((H, W)); und = np.zeros((H, W))
stats = collections.Counter()
for lon, lat, area, year, usage, light in json.load(open(BAT)):
    x, y = loc(lon, lat)
    i = int((x - x0) / CELL); j = int((y - yb) / CELL)
    if not (0 <= i < W and 0 <= j < H):
        continue
    a = area * 1e-6  # km2
    if year is None:
        und[j, i] += a; stats["undated"] += 1
    elif year <= YEAR:
        old[j, i] += a; stats["dated_le_1976"] += 1
    else:
        new[j, i] += a; stats["dated_gt_1976"] += 1
print(dict(stats))
# Local share of pre-1976 floor area among dated buildings, at two neighbourhood scales
g = lambda a, s: ndimage.gaussian_filter(a, s / CELL, mode="constant")
glob = old.sum() / (old.sum() + new.sum())
r_fine, w_fine = g(old, 0.4), g(old + new, 0.4)
r_wide, w_wide = g(old, 1.5), g(old + new, 1.5)
ratio_wide = np.where(w_wide > 1e-9, r_wide / np.maximum(w_wide, 1e-12), glob)
conf = np.clip(w_wide / (np.percentile(w_wide[w_wide > 0], 50)), 0, 1)
ratio_wide = conf * ratio_wide + (1 - conf) * glob
conf_f = np.clip(w_fine / (np.percentile(w_fine[w_fine > 0], 50)), 0, 1)
ratio = conf_f * np.where(w_fine > 1e-12, r_fine / np.maximum(w_fine, 1e-12), 0) + (1 - conf_f) * ratio_wide
est76 = old + und * ratio
now = old + new + und
print("global dated share <=1976: %.3f" % glob)
print("built area km2: est1976 %.2f (dated-only %.2f) today %.2f" % (est76.sum(), old.sum(), now.sum()))

cell_km2 = CELL * CELL
def enc(a):
    cov = ndimage.gaussian_filter(a / cell_km2, 0.8)
    q = np.clip(np.round(cov / 0.6 * 255), 0, 255).astype(np.uint8)
    return q
q76, qnow = enc(est76), enc(now)
inter = np.stack([q76, qnow], axis=-1).tobytes()  # row 0 = southern edge (yBot)
b64 = base64.b64encode(gzip.compress(inter, 9)).decode()
print("density b64 KB", len(b64) // 1024)

# ---- Commune index raster (0 = none / sea), same grid, row 0 = yBot
from PIL import Image, ImageDraw
img = Image.new("L", (W, H), 0)
dr = ImageDraw.Draw(img)
codes = []
for k, f in enumerate(d["features"], start=1):
    codes.append(f["properties"]["code_insee"])
    for poly in f["geometry"]["coordinates"]:
        ring = [((loc(*p[:2])[0] - x0) / CELL, (loc(*p[:2])[1] - yb) / CELL) for p in poly[0]]
        dr.polygon(ring, fill=k)
idx = np.array(img, dtype=np.uint8)
area_by = {c: float(est76[idx == k + 1].sum()) for k, c in enumerate(codes)}
now_by = {c: float(now[idx == k + 1].sum()) for k, c in enumerate(codes)}
for c in codes:
    print(c, "est76 %.3f km2  now %.3f km2" % (area_by[c], now_by[c]))
cb64 = base64.b64encode(gzip.compress(idx.tobytes(), 9)).decode()
print("commune idx b64 KB", len(cb64) // 1024)
json.dump({"bounds": bounds, "codes": codes,
           "dens": {"w": W, "h": H, "x0": x0, "y0": yb, "cell": CELL, "maxCov": 0.6, "b64": b64, "idx": cb64}},
          open(OUT, "w"), separators=(",", ":"))
np.save(OUT + ".est76.npy", est76); np.save(OUT + ".now.npy", now); np.save(OUT + ".old.npy", old)
