"""Convert IGN RGE ALTI BIL grids into compact, delta-encoded, gzipped base64 blobs."""
import base64, gzip, json, sys
import numpy as np
from scipy import ndimage

DL = sys.argv[1]
OUT = sys.argv[2]
LAT0, LON0 = 16.04498, -61.66389          # DEM summit (RGE ALTI max, 1465.9 m)
KLAT = 110.60
KLON = 111.32 * np.cos(np.radians(16.045))

def frame(lat_min, lat_max, lon_min, lon_max, w, h):
    """Pixel-centre extents in local km (x east, y north)."""
    dlon, dlat = (lon_max - lon_min) / w, (lat_max - lat_min) / h
    x0 = (lon_min + dlon / 2 - LON0) * KLON
    x1 = (lon_max - dlon / 2 - LON0) * KLON
    y_top = (lat_max - dlat / 2 - LAT0) * KLAT
    y_bot = (lat_min + dlat / 2 - LAT0) * KLAT
    return dict(x0=round(x0, 5), x1=round(x1, 5), yTop=round(y_top, 5), yBot=round(y_bot, 5))

def encode(a):
    q = np.round((a + 500.0) * 20.0).astype(np.int64)
    assert q.min() >= 0 and q.max() < 65536
    d = np.diff(q, axis=1, prepend=0).astype(np.int16)
    raw = d.astype('<i2').tobytes()
    return base64.b64encode(gzip.compress(raw, 9)).decode()

# Regional grid: lat 15.925–16.145, lon -61.81 – -61.52, 1024x800
r = np.fromfile(f'{DL}/region.bil', '<f4').reshape(800, 1024).astype(np.float64)
valid = r > 0.3                      # sea is either nodata (-99999) or 0 m depending on the tile
holes = ndimage.binary_fill_holes(valid) & ~valid
_, (ii, jj) = ndimage.distance_transform_edt(~valid, return_indices=True)
r = np.where(holes, r[ii, jj], r)    # fill inland nodata pockets with nearest valid elevation
land = valid | holes
land = ndimage.binary_opening(land, iterations=1) | (land & (r > 5))
dist = ndimage.distance_transform_edt(~land) * 0.0306   # px -> km (approx)
sea = np.maximum(-(2 + 70 * np.power(dist, 0.9)), -420)
r = np.where(land, r, sea)
# Downsample to 640x500 (~48 m) by area averaging via zoom
rs = ndimage.zoom(r, (500 / 800, 640 / 1024), order=1)
fr_r = frame(15.925, 16.145, -61.81, -61.52, 1024, 800)  # zoom keeps corner pixel centres

d = np.fromfile(f'{DL}/dome.bil', '<f4').reshape(512, 512).astype(np.float64)
assert (d > 0).all()
fr_d = frame(16.02698, 16.06298, -61.68259, -61.64519, 512, 512)

meta = dict(region=dict(w=640, h=500, **fr_r, b64=encode(rs)), dome=dict(w=512, h=512, **fr_d, b64=encode(d)),
            summit=dict(lat=LAT0, lon=LON0, klat=KLAT, klon=float(KLON)))
json.dump(meta, open(OUT, 'w'))
print('region', fr_r, 'chars', len(meta['region']['b64']))
print('dome', fr_d, 'chars', len(meta['dome']['b64']), 'max', d.max())
