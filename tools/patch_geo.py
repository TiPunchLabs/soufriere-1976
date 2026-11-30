"""Patch the HTML: embed IGN DEM + OSM geometry, replace procedural relief with real data."""
import json, sys
html_p, dem_p, lines_p, roads_p = sys.argv[1:5]
s = open(html_p, encoding='utf-8').read()
dem = open(dem_p).read()
lines = json.load(open(lines_p))
roads = open(roads_p).read()

def rep(a, b, count=1):
    global s
    assert s.count(a) == count, (s.count(a), a[:80])
    s = s.replace(a, b)

# 1. Embed data blocks before the module script
geo = {'galion': lines['galion'], 'matylis': lines['matylis'], 'carbet': lines['carbet'],
       'craters': {k[6:]: v for k, v in lines.items() if k.startswith('cliff:')}}
rep('<script type="module">',
    '<script type="application/json" id="dem">' + dem + '</script>\n'
    '<script type="application/json" id="osm">' + json.dumps(geo, separators=(',', ':'), ensure_ascii=False) + '</script>\n'
    '<script type="application/json" id="roads">' + roads + '</script>\n'
    '<script type="module">')

# 2. Replace the geography block (procedural relief) with DEM-based geography
a = s.index('/* =========================================================================\n   Geography')
b = s.index('/* =========================================================================\n   Documented chronology')
new_geo = r'''/* =========================================================================
   Geography — local frame in km, origin at the DEM summit "La Découverte"
   (16.04498°N, 61.66389°W, 1465.9 m in IGN RGE ALTI), x = east, y = north.
   World: X = east, Y = up, Z = south. Positions below come from OpenStreetMap.
   ========================================================================= */
const toW = (xk, yk, hm) => new THREE.Vector3(xk * KM, hm * VS, -yk * KM);
const OSM = JSON.parse(document.getElementById('osm').textContent);
const ROAD_LINES = JSON.parse(document.getElementById('roads').textContent);

// Real river courses (OSM): lahar paths
const RIVERS = { carbet: OSM.carbet, galion: OSM.galion, matylis: OSM.matylis };
// Summit pits and craters (OSM outlines)
const CRATERS = OSM.craters;
// Vents used as plume sources (centres of the OSM features)
const VENTS = {
  tarissan: [0.038, -0.135], dupuy: [0.035, -0.07], sud: [0.107, -0.215], nord: [0.03, 0.11],
  f1956: [0.172, -0.175],   // "Gouffre 56", named after the 1956 phreatic event
  f30: [0.176, -0.432],     // "Faille du 30 août" (OSM)
  nw: [-0.12, 0.07],        // radial NW fracture of 16 Aug 1976 (position approximate)
};
const FRACTURES = {
  f1956: { pts: [[0.06, -0.09], [0.172, -0.175], [0.29, -0.25], [0.36, -0.31]], name: 'Fracture SE (1956)' },
  nord: { pts: OSM.craters['Fente du nord'], name: 'Fente du Nord' },
  nw: { pts: [[-0.02, 0.03], [-0.12, 0.07], [-0.24, 0.12]], name: 'Fracture NO' },
  f30: { pts: [[0.107, -0.215], [0.14, -0.32], [0.176, -0.432]], name: 'Faille du 30 août' },
};
const TOWNS = [
  { n: 'Basse-Terre', x: -7.43, y: -4.966, r: 0.9, evac: 'main', lights: 70 },
  { n: 'Saint-Claude', x: -3.665, y: -2.157, r: 0.8, evac: 'main', lights: 55 },
  { n: 'Matouba', x: -3.387, y: -0.403, r: 0.35, evac: 'main', lights: 14 },
  { n: 'Papaye', x: -2.41, y: 0.024, r: 0.25, evac: 'main', lights: 8 },
  { n: 'Gourbeyre', x: -3.001, y: -5.523, r: 0.5, evac: 'main', lights: 25 },
  { n: 'Vieux-Fort', x: -3.417, y: -10.474, r: 0.4, evac: 'vf', lights: 16 },
  { n: 'Trois-Rivières', x: 2.111, y: -7.547, r: 0.6, evac: null, lights: 30 },
  { n: 'Baillif', x: -8.72, y: -2.485, r: 0.5, evac: null, lights: 22 },
  { n: 'Vieux-Habitants', x: -10.678, y: 1.587, r: 0.5, evac: null, lights: 22 },
  { n: 'Capesterre-Belle-Eau', x: 10.074, y: -0.293, r: 0.8, evac: null, lights: 40 },
];
const PTS = {
  BT: [-7.43, -4.966], SC: [-3.665, -2.157], MAT: [-3.387, -0.403], SAV: [-0.12, -0.70], COL: [0.47, -0.274],
  CIT: [0.863, -1.237], ECH: [0.717, -0.552], W: [-8, 0], S: [-1.4, -7.8], BAIL: [-9.7, -0.45], CAP: [10.074, -0.293], MAR: [-5.5, 0],
};
// Schematic evacuation zone (union of discs, km): x, y, radius.
const EVAC_ZONE = [[-3.0, -1.2, 2.3], [-7.0, -4.6, 2.0], [-3.1, -5.6, 2.1], [-1.0, -0.9, 2.2], [-3.2, -8.0, 2.0]];

/* ---------- IGN RGE ALTI elevation grids (embedded, gzip + row deltas) ---------- */
let REG = null, DOMEG = null;
async function decodeGrid(g) {
  const bin = Uint8Array.from(atob(g.b64), (c) => c.charCodeAt(0));
  const stream = new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
  const u16 = new Uint16Array(await new Response(stream).arrayBuffer());
  const data = new Float32Array(g.w * g.h);
  for (let j = 0; j < g.h; j++) {
    let acc = 0;
    const o = j * g.w;
    for (let i = 0; i < g.w; i++) { acc = (acc + u16[o + i]) & 0xffff; data[o + i] = acc / 20 - 500; }
  }
  return { w: g.w, h: g.h, x0: g.x0, x1: g.x1, yTop: g.yTop, yBot: g.yBot, data };
}
async function loadDEM() {
  const m = JSON.parse(document.getElementById('dem').textContent);
  [REG, DOMEG] = await Promise.all([decodeGrid(m.region), decodeGrid(m.dome)]);
}
function sampleGrid(G, x, y) {
  const u = (x - G.x0) / (G.x1 - G.x0) * (G.w - 1), v = (G.yTop - y) / (G.yTop - G.yBot) * (G.h - 1);
  const i = clamp(Math.floor(u), 0, G.w - 2), j = clamp(Math.floor(v), 0, G.h - 2);
  const fu = clamp(u - i, 0, 1), fv = clamp(v - j, 0, 1);
  const d = G.data, o = j * G.w + i;
  return lerp(lerp(d[o], d[o + 1], fu), lerp(d[o + G.w], d[o + G.w + 1], fu), fv);
}
/** Elevation in metres: ~8 m grid on the 4×4 km summit area, ~48 m elsewhere; synthetic sea floor. */
function heightAt(x, y) {
  let h = sampleGrid(REG, x, y);
  const m = Math.min(x - DOMEG.x0, DOMEG.x1 - x, y - DOMEG.yBot, DOMEG.yTop - y);
  if (m > 0) h = lerp(h, sampleGrid(DOMEG, x, y), smoothstep(0, 0.25, m));
  return h;
}

'''
s = s[:a] + new_geo + s[b:]

# 3. Init: decode DEM before building the terrain
rep("  await new Promise(r => requestAnimationFrame(() => setTimeout(r, 30)));\n  terrain = buildTerrain();",
    "  await new Promise(r => requestAnimationFrame(() => setTimeout(r, 30)));\n  await loadDEM();\n  terrain = buildTerrain();")
rep('<div id="loading"><p>Génération du relief…</p></div>', '<div id="loading"><p>Chargement du relief IGN…</p></div>')

# 4. Terrain shader: 5 evacuation discs
rep('uniform vec3 uZone[4];', 'uniform vec3 uZone[5];')
rep('for (int i = 0; i < 4; i++) { float dz', 'for (int i = 0; i < 5; i++) { float dz')
rep('uVF: { value: new THREE.Vector3(-4.4 * KM, 10.2 * KM, 1.2 * KM) },', 'uVF: { value: new THREE.Vector3(-3.417 * KM, 10.474 * KM, 1.2 * KM) },')

# 5. Bare dome colouring follows the real dome
rep("""  const rd = Math.hypot(x, y);
  const dome = smoothstep(0.5, 0.36, rd);""",
"""  const rd = Math.hypot(x - 0.04, y + 0.12);
  const dome = smoothstep(0.55, 0.38, rd) * smoothstep(1270, 1340, h);""")

# 6. Roads: real OSM network; crater outlines
rep("""  const roadMat = new THREE.LineBasicMaterial({ color: 0xe8dcc0, transparent: true, opacity: 0.35 });
  for (const road of ROADS) {""",
"""  const roadMat = new THREE.LineBasicMaterial({ color: 0xe8dcc0, transparent: true, opacity: 0.35 });
  const pitMat = new THREE.MeshStandardMaterial({ color: 0x3a3128, roughness: 1, side: THREE.DoubleSide,
    polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 });
  for (const [name, pts] of Object.entries(CRATERS)) {
    if (name === 'Fente du nord' || name === 'Faille du 30 août') continue;
    const r = ribbon(pts, 0.005, 0.004, 0.025);
    scene.add(new THREE.Mesh(r.geo, pitMat));
  }
  for (const road of ROAD_LINES) {""")

# 7. Evacuation flow routes through real town positions
a = s.index('  const routes = [\n    [[-4.0, -3.0]')
b = s.index('  ].map(r => {', a)
s = s[:a] + '''  const BT = [-7.43, -4.966], SC = [-3.665, -2.157], MT = [-3.387, -0.403], GB = [-3.001, -5.523], VF = [-3.417, -10.474],
    TR = [2.111, -7.547], BA = [-8.72, -2.485], VH = [-10.678, 1.587], CP = [10.074, -0.293];
  const EAST = [[-5.2, -6.2], GB, [-0.8, -6.9], TR, [5.0, -6.0], [8.0, -3.6], CP, [10.9, 4.0], [11.3, 10.5]];
  const routes = [
    [SC, [-5.6, -3.6], BT, [-8.1, -3.9], BA, [-10.0, 0], VH, [-11.4, 5.5], [-11.8, 10.5]],
    [BT, ...EAST],
    [MT, SC, [-5.6, -3.6], [-6.6, -4.9], ...EAST],
    [VF, [-3.3, -8.2], ...EAST.slice(1)],
''' + s[b:]

# 8. Labels with real positions and OSM elevations
a = s.index("  addLabel('La Soufrière · 1 467 m'")
b = s.index("  setupUI();", a)
s = s[:a] + '''  addLabel('La Soufrière · 1 467 m', 0, 0, 'feature summit', { lift: 60, far: 400 });
  addLabel('Savane à Mulets · 1 140 m', ...PTS.SAV, 'feature', { lift: 8, far: 70 });
  addLabel('Col de l’Échelle · 1 264 m', ...PTS.COL, 'feature', { lift: 8, far: 70 });
  addLabel('L’Échelle · 1 397 m', ...PTS.ECH, 'feature', { lift: 10, far: 140 });
  addLabel('La Citerne · 1 155 m', ...PTS.CIT, 'feature', { lift: 10, far: 140 });
  addLabel('Carmichaël · 1 414 m', 0.089, 1.072, 'feature', { lift: 10, far: 140 });
  addLabel('Bains Jaunes', -0.633, -1.125, 'feature', { lift: 8, far: 90 });
  addLabel('Rivière du Grand Carbet', ...RIVERS.carbet[Math.floor(RIVERS.carbet.length * 0.35)], 'feature', { lift: 10, far: 150 });
  addLabel('Rivière du Galion', ...RIVERS.galion[Math.floor(RIVERS.galion.length * 0.45)], 'feature', { lift: 10, far: 150 });
  addLabel('Ravine Matylis', ...RIVERS.matylis[Math.floor(RIVERS.matylis.length * 0.5)], 'feature', { lift: 8, far: 90 });
  addLabel('Gouffre Tarissan', ...VENTS.tarissan, 'feature', { lift: 4, far: 40, from: '1976-08-22' });
  addLabel('Cratère Sud', ...VENTS.sud, 'feature', { lift: 4, far: 40, from: '1976-08-30' });
  addLabel('Fente du Nord', ...VENTS.nord, 'feature', { lift: 4, far: 40, from: '1976-07-25' });
  addLabel('Gouffre 56 · fracture SE', ...VENTS.f1956, 'feature', { lift: 3, far: 40, from: '1976-07-08' });
  addLabel('Faille du 30 août', ...VENTS.f30, 'feature', { lift: 3, far: 40, from: '1976-08-30' });

''' + s[b:]

# 9. Events: blocks of 14 Sep toward Savane à Mulets (~0.55 km from Cratère Sud)
rep("blocks: { n: 70, range: 0.7, to: PTS.SAV, spread: 0.8 } },", "blocks: { n: 70, range: 0.6, to: PTS.SAV, spread: 0.8 } },")
rep("blocks: { n: 40, range: 0.45, to: PTS.COL, spread: 1.2 }, lahar: [['matylis', 1.0]] },",
    "blocks: { n: 40, range: 0.45, to: PTS.ECH, spread: 1.2 }, lahar: [['matylis', 1.0]] },")
rep("blocks: { n: 40, range: 0.5, to: [0.15, -1.1], spread: 0.8 } },", "blocks: { n: 40, range: 0.5, to: RIVERS.matylis[10], spread: 0.6 } },")

# 10. Camera presets re-centred on real geography
rep("evac: { t: [-30, 3, 40], d: 165, az: -10, el: 52 },", "evac: { t: [-42, 3, 42], d: 165, az: -10, el: 52 },")
rep("south: { t: [-8, 5, 40], d: 125, az: 15, el: 38 },", "south: { t: [-10, 5, 48], d: 130, az: 15, el: 38 },")
rep("east: { t: [40, 4, 8], d: 130, az: 70, el: 30 },", "east: { t: [45, 4, 6], d: 130, az: 70, el: 30 },")

# 11. Sources & approximations panel
rep("""      <li><b>Relief procédural</b> : aucun modèle numérique de terrain n’est chargé. Le relief est généré pour respecter les valeurs documentées : sommet à 1 467 m, dôme d’environ 900 m de diamètre à la base, Savane à Mulets vers 1 140 m, Basse-Terre à environ 8 km du sommet. Le trait de côte, les ravines, les altitudes de l’Échelle et de la Citerne et le tracé des rivières sont approximatifs.</li>
      <li><b>Positions des localités</b> : coordonnées approchées (précision de quelques centaines de mètres).</li>
      <li><b>Bouches et fractures sur le dôme</b> : Gouffre Tarissan, Cratère Sud, Gouffre Dupuy, Fente du Nord, fracture SE de 1956 et Faille du 30 août sont placés selon leur orientation décrite (nord, sud, sud-est…), pas selon un levé. La longueur de la Faille du 30 août et celle de la fracture NO du 16 août ne sont pas documentées ici. Les fractures sont dessinées plus larges qu’en réalité pour rester visibles.</li>""",
"""      <li><b>Relief réel, état actuel</b> : modèle numérique de terrain IGN RGE ALTI®, à environ 8 m de résolution sur les 4 × 4 km autour du sommet et environ 48 m ailleurs, sans exagération verticale. Il décrit le relief actuel, pas celui de 1976 : le dôme a peu changé, mais l’effondrement d’un flanc du piton Tarade (séisme des Saintes, 2004) et quelques retouches du sommet y figurent. Les fonds marins, absents des données, sont synthétiques.</li>
      <li><b>Lieux</b> : bourgs, sommets, cratères, rivières et routes viennent d’OpenStreetMap, avec le réseau routier actuel. La Savane à Mulets est placée à l’extrémité de la D11, à 1 137 m dans le MNT.</li>
      <li><b>Bouches et fractures sur le dôme</b> : Gouffre Tarissan, Cratère Sud, Gouffre Dupuy, Fente du Nord, Gouffre 56 et Faille du 30 août sont placés à leur position OpenStreetMap. Le tracé de la fracture SE de 1956, rouverte le 8 juillet, passe par le Gouffre 56 ; celui de la Faille du 30 août relie le Cratère Sud à l’objet OSM du même nom. Ces deux tracés et la fracture NO du 16 août restent approximatifs. Les fractures sont dessinées plus larges qu’en réalité pour rester visibles.</li>""")
rep("""      <li><b>Coulées de boue</b> : seule l’extension du 8 juillet (3,5 km sur le Carbet) est documentée. Les autres sont tracées sur 1 à 2,5 km. Le tracé de la ravine Matylis est approximatif. La largeur est exagérée.</li>""",
"""      <li><b>Coulées de boue</b> : elles suivent le lit réel des rivières (OSM). Seule l’extension du 8 juillet (3,5 km sur le Grand Carbet) est documentée ; les autres sont tracées sur 1 à 2,5 km. La largeur est exagérée.</li>""")
rep("""      <li>IGN — Chronologie""", """      <li>IGN — RGE ALTI® via la Géoplateforme (service WMS, couche ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES), Licence Ouverte Etalab 2.0</li>
      <li>© contributeurs OpenStreetMap (ODbL) — bourgs, sommets, cratères, rivières, routes</li>
      <li>IGN — Chronologie""", 0)
rep("""      <li>IPGP — Chronologie de la crise 1975–1977""", """      <li>IGN — RGE ALTI® via la Géoplateforme (service WMS, couche ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES), Licence Ouverte Etalab 2.0</li>
      <li>© contributeurs OpenStreetMap (ODbL) — bourgs, sommets, cratères, rivières, routes</li>
      <li>IPGP — Chronologie de la crise 1975–1977""")
open(html_p, 'w', encoding='utf-8').write(s)
print('patched, size', len(s))
