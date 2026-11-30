"""Layered ridge silhouettes of the Soufrière massif seen from the sea off Basse-Terre (IGN RGE ALTI grid)."""
import base64, gzip, json, math, sys
import numpy as np
from scipy import ndimage

DEM, OUT = sys.argv[1:3]
g = json.load(open(DEM))["region"]
d = np.frombuffer(gzip.decompress(base64.b64decode(g["b64"])), "<u2").reshape(g["h"], g["w"]).astype(np.int64)
H = np.maximum((np.cumsum(d, axis=1) & 0xffff) / 20 - 500.0, 0.0)
EYE = (-10.5, -7.2, 8.0)          # km, km, metres above sea: off the Basse-Terre waterfront
FOV = math.radians(74)
look = math.atan2(0 - EYE[0], 0.8 - EYE[1])   # bearing (from north, clockwise) towards the dome
BANDS = [(0.6, 3.2), (3.2, 5.6), (5.6, 8.2), (8.2, 10.8), (10.8, 22.0)]
N, W, VEX = 520, 1600, 1.6        # vertical exaggeration of the silhouettes
az = look + np.linspace(-FOV / 2, FOV / 2, N)
out = []
for lo, hi in BANDS:
    r = np.arange(lo, hi, 0.04)
    X = EYE[0] + np.outer(np.sin(az), r); Y = EYE[1] + np.outer(np.cos(az), r)
    C = (X - g["x0"]) / (g["x1"] - g["x0"]) * (g["w"] - 1); R = (g["yTop"] - Y) / (g["yTop"] - g["yBot"]) * (g["h"] - 1)
    h = ndimage.map_coordinates(H, [R, C], order=1, mode="constant", cval=0.0)
    t = ((h - EYE[2]) / (r * 1000.0)).max(axis=1)
    t = ndimage.gaussian_filter1d(np.maximum(t, 0), 1.2)
    out.append(t)
f = W / (2 * math.tan(FOV / 2))
sc = f * VEX
polys = [[[round(i * W / (N - 1), 1), round(float(-t[i] * sc), 1)] for i in range(N)] for t in out]
# screen x of the summit, for the plume and the zoom transition
sx = W / 2 + f * math.tan(math.atan2(0.04 - EYE[0], -0.12 - EYE[1]) - look)
top = min(p[1] for p in polys[-1])
json.dump({"w": W, "layers": polys, "summit": [round(sx, 1), round(top, 1)], "eye": EYE, "vex": VEX}, open(OUT, "w"))
print("summit x", round(sx), "top", round(top), [round(min(p[1] for p in l)) for l in polys])
