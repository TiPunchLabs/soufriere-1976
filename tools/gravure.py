"""Engraving of the Soufrière massif seen from the sea off Basse-Terre, computed from the project's terrain grids
with the same pinhole projection as the 3D camera (level camera, no vertical exaggeration).

Output SVG units: 1000 x tangent of the view angle; origin = principal point (straight ahead, on the horizon).
argv: dem.json wide_out.json communes_out.json out.svg out_meta.json
"""
import base64, gzip, json, math, sys
import numpy as np
from scipy import ndimage

DEM, WIDE, COMM, OUT, META = sys.argv[1:6]
rng = np.random.default_rng(1976)

# ---------------------------------------------------------------- viewpoint (local km, metres)
EYE = (-11.0, -7.6, 120.0)            # on the sea, 3.6 km off the Basse-Terre waterfront
SUMMIT = (0.04, -0.12)
LOOK = math.atan2(SUMMIT[0] - EYE[0], SUMMIT[1] - EYE[1])   # bearing of the optical axis: straight at the dome
HALF = math.radians(24)               # half-width of the drawn panorama


def grid(g):
    sc = g.get("s", 20)
    d = np.frombuffer(gzip.decompress(base64.b64decode(g["b64"])), "<u2").reshape(g["h"], g["w"]).astype(np.int64)
    return np.maximum((np.cumsum(d, axis=1) & 0xffff) / sc - 500.0, 0.0), g


dem = json.load(open(DEM))
REG, gr = grid(dem["region"])
DOM, gd = grid(dem["dome"])
WID, gw = grid(json.load(open(WIDE))["dem"])


def samp(A, g, x, y):
    c = (x - g["x0"]) / (g["x1"] - g["x0"]) * (g["w"] - 1)
    r = (g["yTop"] - y) / (g["yTop"] - g["yBot"]) * (g["h"] - 1)
    return ndimage.map_coordinates(A, [r, c], order=1, mode="nearest")


def height(x, y):
    """Same blend as the 3D page: 8 m grid on the dome, 48 m in the south, 150 m beyond."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    mr = np.minimum(np.minimum(x - gr["x0"], gr["x1"] - x), np.minimum(y - gr["yBot"], gr["yTop"] - y))
    h = np.where(mr > 0, samp(REG, gr, x, y), samp(WID, gw, x, y))
    md = np.minimum(np.minimum(x - gd["x0"], gd["x1"] - x), np.minimum(y - gd["yBot"], gd["yTop"] - y))
    t = np.clip(md / 0.25, 0, 1); t = t * t * (3 - 2 * t)
    return np.where(md > 0, h * (1 - t) + samp(DOM, gd, x, y) * t, h)


# ---------------------------------------------------------------- visibility: running max of the elevation angle per bearing
NA = 2400
AZ = LOOK + np.linspace(-HALF, HALF, NA)
RS = np.concatenate([np.arange(0.25, 4, 0.012), np.arange(4, 12, 0.02), np.arange(12, 34, 0.04)])
X = EYE[0] + np.outer(np.sin(AZ), RS); Y = EYE[1] + np.outer(np.cos(AZ), RS)
Hh = height(X, Y)
T = (Hh - EYE[2]) / (RS * 1000.0)                 # tangent of the elevation angle
M = np.maximum.accumulate(T, axis=1)              # horizon so far, including the sample
Mprev = np.concatenate([np.full((NA, 1), -9.0), M[:, :-1]], axis=1)
VIS = T >= Mprev - 1e-9


def project(x, y, h):
    """Screen coordinates (x right, y down), in 1000 x tangent units."""
    dx, dy = x - EYE[0], y - EYE[1]
    r = np.hypot(dx, dy)
    da = np.arctan2(dx, dy) - LOOK
    z = r * np.cos(da)
    return 1000 * np.tan(da), -1000 * (h - EYE[2]) / (z * 1000.0), r, da


def visible(x, y, h, tol=0.0012):
    dx, dy = x - EYE[0], y - EYE[1]
    r = np.hypot(dx, dy); da = np.arctan2(dx, dy) - LOOK
    ia = np.clip(np.round((da + HALF) / (2 * HALF) * (NA - 1)).astype(int), 0, NA - 1)
    ir = np.clip(np.searchsorted(RS, r) - 1, 0, len(RS) - 1)
    t = (h - EYE[2]) / (r * 1000.0)
    return (np.abs(da) < HALF) & (r > RS[0]) & (r < RS[-1]) & (t >= Mprev[ia, ir] - tol)


def path(pts, nd=1):
    return "M" + " L".join(f"{x:.{nd}f},{y:.{nd}f}" for x, y in pts)


# ---------------------------------------------------------------- silhouettes: where the terrain hides what lies behind it
occl = VIS[:, :-1] & ~VIS[:, 1:] & (Hh[:, :-1] > 3)
ridge_pts = [[] for _ in range(NA)]
for ia in range(NA):
    idx = np.nonzero(occl[ia])[0]
    for i in idx:
        nxt = np.nonzero(VIS[ia, i + 1:])[0]
        gap = (RS[i + 1 + nxt[0]] - RS[i]) if len(nxt) else 99
        if gap > 0.18:      # a real fold, not a ripple
            ridge_pts[ia].append((i, gap))
lines = []
open_ = []   # (last_ir, pts, gap)
for ia in range(NA):
    used = set()
    nxt_open = []
    for last, pts, gp in open_:
        best = None
        for k, (i, gap) in enumerate(ridge_pts[ia]):
            if k in used:
                continue
            dr = abs(RS[i] - RS[last])
            if dr < 0.05 + 0.03 * RS[last] and (best is None or dr < best[1]):
                best = (k, dr)
        if best:
            k = best[0]; i, gap = ridge_pts[ia][k]; used.add(k)
            pts.append((ia, i)); nxt_open.append((i, pts, max(gp, gap)))
        elif len(pts) > 6:
            lines.append((pts, gp))
    for k, (i, gap) in enumerate(ridge_pts[ia]):
        if k not in used:
            nxt_open.append((i, [(ia, i)], gap))
    open_ = nxt_open
lines += [(p, g) for _, p, g in open_ if len(p) > 6]
ridge_svg = []
for pts, gap in lines:
    ia = np.array([p[0] for p in pts]); ir = np.array([p[1] for p in pts])
    sx, sy, r, _ = project(X[ia, ir], Y[ia, ir], Hh[ia, ir])
    sy = ndimage.gaussian_filter1d(sy, 1.0)
    w = float(np.clip(2.5 - np.median(r) * 0.1, 1.1, 2.2)) * (1.25 if gap > 1.5 else 1.0)
    ridge_svg.append(f'<path d="{path(list(zip(sx[::2], sy[::2])))}" stroke-width="{w:.2f}"/>')
print("silhouette lines", len(ridge_svg))

# ---------------------------------------------------------------- hatching: strokes run down the slope, denser on steep and shaded ground
xs = np.linspace(gr["x0"], gr["x1"], gr["w"]); ys = np.linspace(gr["yTop"], gr["yBot"], gr["h"])
SM = ndimage.gaussian_filter(REG, 1.6)
gy_, gx_ = np.gradient(SM, (ys[0] - ys[1]) * 1000, (xs[1] - xs[0]) * 1000)
GX = gx_; GY = -gy_                       # d h / d east, d h / d north


def grad(x, y):
    return samp(GX, gr, x, y), samp(GY, gr, x, y)


LIGHT = np.array([-0.55, 0.35, 0.75]); LIGHT /= np.linalg.norm(LIGHT)   # from the upper left of the picture
hatch = []
N_SEED = 150000
sx_ = rng.uniform(EYE[0] + 0.5, gr["x1"] - 0.4, N_SEED); sy_ = rng.uniform(gr["yBot"] + 0.4, gr["yTop"] - 0.4, N_SEED)
h0 = height(sx_, sy_)
gx0, gy0 = grad(sx_, sy_)
slope = np.hypot(gx0, gy0)
nrm = np.stack([-gx0, -gy0, np.ones_like(gx0)]); nrm /= np.linalg.norm(nrm, axis=0)
shade = 1 - np.clip(nrm.T @ LIGHT, 0, 1)
dist = np.hypot(sx_ - EYE[0], sy_ - EYE[1])
# three registers: summit (dense, fine), inhabited foothills (open), foreground coast (sparse, bold)
alt = np.clip((h0 - 250) / 900, 0, 1)
keep = (h0 > 4) & visible(sx_, sy_, h0) & (rng.random(N_SEED) < np.clip(0.03 + 2.6 * shade ** 1.5 * (0.22 + 1.1 * alt ** 1.3) * np.clip(slope * 3.0, 0.1, 1), 0, 1))
for x0, y0, a, d0 in zip(sx_[keep], sy_[keep], alt[keep], dist[keep]):
    n = int(5 + 9 * a + rng.integers(0, 4)); step = 0.022 + 0.016 * (1 - a)
    px, py = [x0], [y0]
    for _ in range(n):
        gx, gy = grad(np.array([px[-1]]), np.array([py[-1]]))
        g = math.hypot(gx[0], gy[0])
        if g < 0.02:
            break
        px.append(px[-1] - gx[0] / g * step); py.append(py[-1] - gy[0] / g * step)
    if len(px) < 3:
        continue
    px, py = np.array(px), np.array(py); ph = height(px, py)
    vis = visible(px, py, ph) & (ph > 2)
    u, v, _, _ = project(px, py, ph)
    run = []
    for k in range(len(px)):
        if vis[k]:
            run.append((u[k], v[k]))
        else:
            if len(run) > 2:
                hatch.append((run, a, d0))
            run = []
    if len(run) > 2:
        hatch.append((run, a, d0))
hatch_svg = "".join(f'<path d="{path(run[::2] if len(run) > 5 else run)}" stroke-width="{0.6 + 0.5 * (1 - a) * (1 if d < 7 else 0.6):.2f}"/>' for run, a, d in hatch)
print("hatch strokes", len(hatch))

# ---------------------------------------------------------------- built-up ground c. 1976 (the page's own estimate): small roof marks
cd = json.load(open(COMM))["dens"]
D = np.frombuffer(gzip.decompress(base64.b64decode(cd["b64"])), np.uint8).reshape(cd["h"], cd["w"], 2)[:, :, 0].astype(float)
jj, ii = np.nonzero(D > 26)
p = D[jj, ii] / D[jj, ii].sum()
pick = rng.choice(len(jj), size=min(520, len(jj)), replace=False, p=p)
bx = cd["x0"] + (ii[pick] + rng.random(len(pick))) * cd["cell"]; by = cd["y0"] + (jj[pick] + rng.random(len(pick))) * cd["cell"]
bh = height(bx, by)
ok = visible(bx, by, bh, 0.0006) & (bh > 2)
u, v, r, _ = project(bx[ok], by[ok], bh[ok])
roofs = ""
for uu, vv, rr in zip(u, v, r):
    s = float(np.clip(6.0 / rr, 0.6, 2.2))      # apparent size shrinks with distance
    roofs += f'<path d="M{uu - s:.1f},{vv:.1f} v{-s * 0.8:.1f} l{s:.1f},{-s * 0.7:.1f} l{s:.1f},{s * 0.7:.1f} v{s * 0.8:.1f}"/>'
print("roof marks", int(ok.sum()))

# ---------------------------------------------------------------- coast and sea
coast = []
for ia in range(0, NA, 1):
    land = np.nonzero(Hh[ia] > 1.5)[0]
    if len(land):
        i = land[0]
        u, v, _, _ = project(X[ia, i], Y[ia, i], 0.0)
        coast.append((float(u), float(v), RS[i]))
runs, cur = [], []
for k, c in enumerate(coast):
    if cur and (abs(c[2] - cur[-1][2]) > 0.25):
        runs.append(cur); cur = []
    cur.append(c)
runs.append(cur)
coast_svg = "".join(f'<path d="{path([(a, b) for a, b, _ in r_[::2]])}"/>' for r_ in runs if len(r_) > 8)
sea = ""
yv = 3.0
while yv < 460:
    n = int(7 - min(yv, 300) / 60)
    for _ in range(n):
        x0 = rng.uniform(-450, 450); L = rng.uniform(8, 22) * (1 + yv / 160)
        sea += f'<path d="M{x0:.1f},{yv:.1f} h{L:.1f}" stroke-width="{0.8 + yv / 500:.2f}"/>'
    yv += 3.6 + yv * 0.085

sxm, sym, rsum, _ = project(np.array([SUMMIT[0]]), np.array([SUMMIT[1]]), height(np.array([SUMMIT[0]]), np.array([SUMMIT[1]])))
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-450 -170 900 640" fill="none" stroke="#14110f" stroke-linecap="round" stroke-linejoin="round">
<style>path{{vector-effect:non-scaling-stroke}}</style>
<g stroke-width=".6" opacity=".9">{hatch_svg}</g>
<g stroke-width="1">{roofs}</g>
<g>{''.join(ridge_svg)}</g>
<g stroke-width="1.6">{coast_svg}</g>
<g>{sea}</g>
</svg>"""
open(OUT, "w").write(svg)
json.dump({"eye": EYE, "look_deg": math.degrees(LOOK), "summit_screen": [float(sxm[0]), float(sym[0])], "summit_km": float(rsum[0]),
           "viewBox": [-450, -170, 900, 640]}, open(META, "w"))
print("svg KB", len(svg) // 1024, "summit screen", sxm[0], sym[0], "bearing", math.degrees(LOOK))
