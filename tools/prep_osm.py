"""Extract river and fracture polylines from Overpass JSON, converted to local km."""
import json, math, sys
LAT0, LON0, KLAT = 16.04498, -61.66389, 110.60
KLON = 111.32 * math.cos(math.radians(16.045))
j = json.load(open(sys.argv[1]))
ll = lambda p: [round((p['lon'] - LON0) * KLON, 4), round((p['lat'] - LAT0) * KLAT, 4)]

def chain(ways):
    """Join way segments sharing endpoints into the longest polyline."""
    segs = [[ll(p) for p in w['geometry']] for w in ways]
    line = segs.pop(0)
    changed = True
    while segs and changed:
        changed = False
        for s in list(segs):
            if s[0] == line[-1]: line += s[1:]
            elif s[-1] == line[0]: line = s[:-1] + line
            elif s[-1] == line[-1]: line += s[::-1][1:]
            elif s[0] == line[0]: line = s[::-1][:-1] + line
            else: continue
            segs.remove(s); changed = True
    return line

def decimate(pts, tol=0.012):
    out = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, out[-1]) >= tol: out.append(p)
    out.append(pts[-1])
    return out

by = {}
for e in j['elements']:
    n = e['tags'].get('name', '')
    by.setdefault(n, []).append(e)
names = sorted(by)
print('names:', [n for n in names if 'Carbet' in n or 'Galion' in n or 'Matylis' in n or e['tags'].get('natural') == 'cliff'])
res = {}
for key, pat in [('galion', 'Le Galion'), ('matylis', 'La Matylis Ravine'), ('carbet', None)]:
    cands = [n for n in names if (pat and n == pat) or (not pat and n == 'Rivière du Grand Carbet')]
    if not cands: continue
    ws = [w for n in cands for w in by[n]]
    line = chain(ws)
    # orient downstream: start nearest to summit
    if math.hypot(*line[-1]) < math.hypot(*line[0]): line = line[::-1]
    res[key] = decimate(line); print(key, cands, len(res[key]), res[key][0], res[key][-1])
for n in names:
    ws = by[n]
    if ws[0]['tags'].get('natural') == 'cliff':
        res['cliff:' + n] = decimate([ll(p) for p in ws[0]['geometry']], 0.004)
        print('cliff', n, res['cliff:' + n])
json.dump(res, open(sys.argv[2], 'w'))
