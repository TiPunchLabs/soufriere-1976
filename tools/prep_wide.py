"""Archipelago-wide layer: coarse IGN RGE ALTI relief, commune raster, built-up grids and boundaries.

argv: wide.bil, communes.json (all Guadeloupe), bat_all.json, output path.
The detailed southern Basse-Terre layer (prep_dem.py / prep_communes.py) stays in place; this one
covers Grande-Terre, northern Basse-Terre, Les Saintes, Marie-Galante and La Désirade.
"""
import base64, collections, gzip, json, math, sys
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw

BIL, COMMUNES, BAT, OUT = sys.argv[1:5]
LAT0, LON0 = 16.04498, -61.66389
KLAT = 110.60
KLON = 111.32 * math.cos(math.radians(16.045))
LAT_MIN, LAT_MAX, LON_MIN, LON_MAX = 15.82, 16.53, -61.83, -60.98
BW, BH = 1700, 1420
DETAIL = (-15.0, 15.0, -13.0, 11.0)  # x0, x1, yBot, yTop of the detailed mesh (km)
YEAR = 1976


def loc(lon, lat):
    return (lon - LON0) * KLON, (lat - LAT0) * KLAT


def frame(w, h):
    dlon, dlat = (LON_MAX - LON_MIN) / w, (LAT_MAX - LAT_MIN) / h
    return dict(x0=round((LON_MIN + dlon / 2 - LON0) * KLON, 5), x1=round((LON_MAX - dlon / 2 - LON0) * KLON, 5),
                yTop=round((LAT_MAX - dlat / 2 - LAT0) * KLAT, 5), yBot=round((LAT_MIN + dlat / 2 - LAT0) * KLAT, 5))


def encode(a, scale):
    q = np.round((a + 500.0) * scale).astype(np.int64)
    assert q.min() >= 0 and q.max() < 65536
    d = np.diff(q, axis=1, prepend=0).astype(np.int16)
    return base64.b64encode(gzip.compress(d.astype('<i2').tobytes(), 9)).decode()


# ---- Relief
r = np.fromfile(BIL, '<f4').reshape(BH, BW).astype(np.float64)
valid = r > 0.3
holes = ndimage.binary_fill_holes(valid) & ~valid
_, (ii, jj) = ndimage.distance_transform_edt(~valid, return_indices=True)
r = np.where(holes, r[ii, jj], r)
land = valid | holes
land = ndimage.binary_opening(land, iterations=1) | (land & (r > 5))
px_km = (LAT_MAX - LAT_MIN) * KLAT / BH
dist = ndimage.distance_transform_edt(~land) * px_km
r = np.where(land, r, np.maximum(-(2 + 70 * np.power(dist, 0.9)), -420))
DW, DH = 606, 524
rs = ndimage.zoom(r, (DH / BH, DW / BW), order=1)
dem = dict(w=DW, h=DH, s=2, **frame(BW, BH), b64=encode(rs, 2))
print("dem", {k: v for k, v in dem.items() if k != "b64"}, "chars", len(dem["b64"]))

# ---- Grid shared by commune index and built-up coverage (100 m)
CELL = 0.1
gx0, gx1 = (LON_MIN - LON0) * KLON, (LON_MAX - LON0) * KLON
gy0, gy1 = (LAT_MIN - LAT0) * KLAT, (LAT_MAX - LAT0) * KLAT
W, H = int(round((gx1 - gx0) / CELL)), int(round((gy1 - gy0) / CELL))

d = json.load(open(COMMUNES))
img = Image.new("L", (W, H), 0)
dr = ImageDraw.Draw(img)
codes = []
for k, f in enumerate(d["features"], start=1):
    codes.append(f["properties"]["code_insee"])
    for poly in f["geometry"]["coordinates"]:
        dr.polygon([((loc(*p[:2])[0] - gx0) / CELL, (loc(*p[:2])[1] - gy0) / CELL) for p in poly[0]], fill=k)
idx = np.array(img, dtype=np.uint8)  # row 0 = southern edge

old = np.zeros((H, W)); new = np.zeros((H, W)); und = np.zeros((H, W))
for lon, lat, area, year, usage, light in json.load(open(BAT)):
    x, y = loc(lon, lat)
    i, j = int((x - gx0) / CELL), int((y - gy0) / CELL)
    if not (0 <= i < W and 0 <= j < H):
        continue
    a = area * 1e-6
    if year is None:
        und[j, i] += a
    elif year <= YEAR:
        old[j, i] += a
    else:
        new[j, i] += a
g = lambda a, s: ndimage.gaussian_filter(a, s / CELL, mode="constant")
glob = old.sum() / (old.sum() + new.sum())
rf, wf = g(old, 0.4), g(old + new, 0.4)
rw, ww = g(old, 1.5), g(old + new, 1.5)
ratio_w = np.where(ww > 1e-9, rw / np.maximum(ww, 1e-12), glob)
cw = np.clip(ww / np.percentile(ww[ww > 0], 50), 0, 1)
ratio_w = cw * ratio_w + (1 - cw) * glob
cf = np.clip(wf / np.percentile(wf[wf > 0], 50), 0, 1)
ratio = cf * np.where(wf > 1e-12, rf / np.maximum(wf, 1e-12), 0) + (1 - cf) * ratio_w
est76, now = old + und * ratio, old + new + und
print("global dated share <=1976: %.3f; built km2 est1976 %.2f today %.2f; undated %.0f%%"
      % (glob, est76.sum(), now.sum(), 100 * und.sum() / now.sum()))
per = {c: (float(est76[idx == k + 1].sum()), float(now[idx == k + 1].sum())) for k, c in enumerate(codes)}


def enc(a):
    cov = ndimage.gaussian_filter(a / (CELL * CELL), 0.7)
    return np.clip(np.round(cov / 0.6 * 255), 0, 255).astype(np.uint8)


dens = base64.b64encode(gzip.compress(np.stack([enc(est76), enc(now)], axis=-1).tobytes(), 9)).decode()
cidx = base64.b64encode(gzip.compress(idx.tobytes(), 9)).decode()

# ---- Shared commune boundaries outside the detailed frame
seg = collections.Counter()
for f in d["features"]:
    for poly in f["geometry"]["coordinates"]:
        for ring in poly:
            for a, b in zip(ring, ring[1:]):
                seg[tuple(sorted([tuple(a[:2]), tuple(b[:2])]))] += 1
adj = collections.defaultdict(list)
shared = [k for k, v in seg.items() if v == 2]
for a, b in shared:
    adj[a].append(b); adj[b].append(a)
used, lines = set(), []
for a, b in shared:
    if (a, b) in used:
        continue
    used.update({(a, b), (b, a)})
    line = [a, b]
    for end in (0, 1):
        while True:
            tip, prev = (line[-1], line[-2]) if end else (line[0], line[1])
            nxt = [n for n in adj[tip] if n != prev and (tip, n) not in used]
            if len(adj[tip]) != 2 or not nxt:
                break
            used.update({(tip, nxt[0]), (nxt[0], tip)})
            line.append(nxt[0]) if end else line.insert(0, nxt[0])
    lines.append(line)


def dp(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0]), np.array(pts[-1])
    ab = b - a
    L = np.hypot(*ab) or 1e-12
    P = np.array(pts[1:-1])
    dd = np.abs(ab[0] * (P[:, 1] - a[1]) - ab[1] * (P[:, 0] - a[0])) / L
    i = int(np.argmax(dd))
    return dp(pts[:i + 2], eps)[:-1] + dp(pts[i + 1:], eps) if dd[i] > eps else [pts[0], pts[-1]]


inside = lambda p: DETAIL[0] + 0.5 < p[0] < DETAIL[1] - 0.5 and DETAIL[2] + 0.5 < p[1] < DETAIL[3] - 0.5
bounds = []
for line in lines:
    run = []
    for p in [loc(*q) for q in line] + [None]:
        if p is not None and not inside(p):
            run.append(p)
            continue
        if len(run) >= 2:
            bounds.append([[round(x, 3), round(y, 3)] for x, y in dp(run, 0.03)])
        run = []
print("wide boundary lines", len(bounds), "pts", sum(len(b) for b in bounds))

# ---- Commune seats (for labels)
json.dump({"dem": dem, "codes": codes, "bounds": bounds, "built": per,
           "grid": {"w": W, "h": H, "x0": round(gx0, 5), "y0": round(gy0, 5), "cell": CELL, "b64": dens, "idx": cidx}},
          open(OUT, "w"), separators=(",", ":"))
print("dens KB", len(dens) // 1024, "idx KB", len(cidx) // 1024)
