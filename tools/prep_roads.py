"""Decimate main roads to local-km polylines and sample DEM around Savane à Mulets."""
import json, math, sys
import numpy as np
LAT0, LON0, KLAT = 16.04498, -61.66389, 110.60
KLON = 111.32 * math.cos(math.radians(16.045))
ll = lambda lat, lon: [round((lon - LON0) * KLON, 3), round((lat - LAT0) * KLAT, 3)]
j = json.load(open(sys.argv[1]))
out = []
for w in j['elements']:
    pts = [ll(p['lat'], p['lon']) for p in w['geometry']]
    dec = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, dec[-1]) >= 0.06: dec.append(p)
    dec.append(pts[-1])
    if len(dec) >= 2: out.append(dec)
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':'))
print('roads', len(out), 'points', sum(map(len, out)), 'bytes', len(json.dumps(out, separators=(',', ':'))))
d = np.fromfile(sys.argv[3], '<f4').reshape(512, 512)
def h(lat, lon):
    r = int((16.06298 - lat) / 0.036 * 512); c = int((lon + 61.68259) / 0.0374 * 512)
    return d[r, c]
for name, lat, lon in [('cand SAM', 16.0400, -61.6665), ('cand2', 16.0395, -61.6660), ('Piton Tarade', 16.03873, -61.66791), ('Col Echelle', 16.0425, -61.6595), ('Tarissan', 16.04383, -61.66352), ('Bains Jaunes', 16.03481, -61.66981)]:
    print(name, ll(lat, lon), round(float(h(lat, lon)), 1))
towns = {'Basse-Terre': (16.00008, -61.73334), 'Saint-Claude': (16.02548, -61.69815), 'Matouba': (16.04134, -61.69555),
  'Gourbeyre': (15.99504, -61.69194), 'Vieux-Fort': (15.95028, -61.69583), 'Trois-Rivières': (15.97674, -61.64416),
  'Baillif': (16.02251, -61.74540), 'Vieux-Habitants': (16.05933, -61.76370), 'Capesterre-Belle-Eau': (16.04233, -61.56973),
  'Papaye': (16.04520, -61.68642), "L'Échelle": (16.03999, -61.65719), 'La Citerne': (16.03380, -61.65582),
  'Carmichaël': (16.05467, -61.66306), 'Col de l’Échelle': (16.04250, -61.65950), 'Gouffre 56': (16.04340, -61.66228),
  'Éboulement Faujas': (16.04571, -61.66528), 'Nez Cassé': (16.04853, -61.67182), 'Piton Tarade': (16.03873, -61.66791)}
for k, v in towns.items(): print(k, ll(*v))
