"""Download BD TOPO buildings (centroid, area, date) for the model frame."""
import json, sys, urllib.request, time
out = sys.argv[1]
base = ("https://data.geopf.fr/wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetFeature"
        "&TYPENAMES=BDTOPO_V3:batiment&SRSNAME=EPSG:4326"
        "&BBOX=15.9275,-61.805,16.145,-61.523,urn:ogc:def:crs:EPSG::4326"
        "&PROPERTYNAME=geometrie,date_d_apparition,usage_1,construction_legere"
        "&SORTBY=cleabs&COUNT=5000&OUTPUTFORMAT=application/json&STARTINDEX=")
rows = []
start = 0
while True:
    for attempt in range(4):
        try:
            d = json.load(urllib.request.urlopen(base + str(start), timeout=180))
            break
        except Exception as e:
            print("retry", start, e, flush=True); time.sleep(5)
    else:
        sys.exit("failed")
    f = d["features"]
    for x in f:
        g = x["geometry"]; p = x["properties"]
        ring = g["coordinates"][0][0]
        n = len(ring) - 1 or 1
        lon = sum(c[0] for c in ring[:n]) / n; lat = sum(c[1] for c in ring[:n]) / n
        # shoelace area in m^2 (local equirectangular)
        import math
        kx = 111320 * math.cos(math.radians(lat)); ky = 110600
        a = 0.0
        for i in range(len(ring) - 1):
            a += (ring[i][0] * kx) * (ring[i+1][1] * ky) - (ring[i+1][0] * kx) * (ring[i][1] * ky)
        da = p.get("date_d_apparition")
        rows.append([round(lon, 6), round(lat, 6), round(abs(a) / 2, 1),
                     int(da[:4]) if da else None, p.get("usage_1"), p.get("construction_legere")])
    print(start, len(f), flush=True)
    if len(f) < 5000: break
    start += 5000
json.dump(rows, open(out, "w"))
print("total", len(rows))
