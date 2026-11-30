"""Patch the animation: whole-archipelago relief, all 32 communes, dated population and evacuation stages.

argv: in.html out.html communes_out.json (region, 32 codes) wide_out.json pop_all.json
"""
import json, re, sys

SRC_HTML, OUT, CREG, WIDE, POP = sys.argv[1:6]
h = open(SRC_HTML, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


creg = json.load(open(CREG))
wide = json.load(open(WIDE))
pop = json.load(open(POP))
assert creg["codes"] == wide["codes"], "commune order must match in both rasters"

# ---------------------------------------------------------------- data blocks
m = re.search(r'(<script type="application/json" id="communes">)(.*?)(</script>)', h, re.S)
h = h[:m.start(2)] + json.dumps(creg, separators=(",", ":")) + h[m.end(2):]
m = re.search(r'<script type="application/json" id="communes">.*?</script>', h, re.S)
h = h[:m.end()] + '\n<script type="application/json" id="wide">' + json.dumps(wide, separators=(",", ":")) + "</script>" + h[m.end():]

# ---------------------------------------------------------------- communes table
SEAT = {  # local km; first ten kept from the previous version (OSM), others IGN ADMIN EXPRESS chef-lieu
    '97105': (-7.43, -4.966), '97124': (-3.665, -2.157), '97109': (-3.001, -5.523), '97104': (-8.72, -2.485),
    '97134': (-10.678, 1.587), '97132': (2.111, -7.547), '97107': (10.074, -0.293), '97133': (-3.417, -10.474),
    '97106': (-11.33, 9.666), '97114': (9.521, 9.713),
    '97101': (16.96, 25.02), '97113': (18.38, 17.79), '97128': (29.73, 19.96), '97117': (34.25, 31.66),
    '97121': (-13.51, 20.75), '97118': (7.86, 16.21), '97115': (3.27, 25.05), '97120': (13.94, 21.68),
    '97108': (47.37, -16.88), '97126': (36.9, -10.08), '97125': (41.69, 22.84), '97110': (62.94, 28.6),
    '97116': (22.12, 31.7), '97122': (14.06, 41.13), '97111': (-13.95, 28.97), '97112': (37.18, -17.95),
    '97102': (16.59, 47.24), '97131': (8.72, -19.71), '97119': (18.62, 36.92), '97129': (-3.69, 31.87),
    '97103': (8.22, 24.64), '97130': (2.2, -21.61),
}
GROUP = {
    'sud': ['97105', '97124', '97109', '97104', '97134', '97132', '97107', '97133'],
    'nord': ['97106', '97114', '97118', '97103', '97115', '97129', '97111', '97121'],
    'gt': ['97120', '97101', '97113', '97128', '97125', '97117', '97116', '97119', '97122', '97102'],
    'iles': ['97131', '97130', '97112', '97108', '97126', '97110'],
}
# de Vanssay (1979), survey of 392 evacuated households: households hosted per commune (p. 80-81)
HOST = {'97120': 82.5, '97103': 45, '97101': 35, '97121': 30, '97113': 24.5, '97106': 21.5, '97117': 20.5,
        '97118': 16.5, '97115': 15.5, '97128': 13.5, '97111': 13.5, '97116': 12.5, '97129': 12, '97114': 7.5,
        '97125': 7, '97122': 5, '97119': 1}
# Evacuation regime per commune: [date, level, text]. Level drives the map tint only (1 = no access,
# 0.8 = daytime access to work, 0.4 = night stay on declaration, 0 = normal life). de Vanssay 1979, pp. 16-30.
DAY_WORK = ['1976-08-28', 0.8, 'accès de jour pour travailler (7 h – 18 h)']
DAY_OPEN = ['1976-08-26', 0.8, 'barrages ouverts de 7 h à 18 h']
NIGHT_BAN = ['1976-10-04', 0.75, 'jour 5 h – 18 h ; nuit : accès et séjour interdits']
NIGHT_DECL = ['1976-10-04', 0.4, 'jour libre ; nuit sur déclaration à la gendarmerie']
END = ['1976-12-01', 0, 'retour autorisé (décision du 18 novembre)']
FULL = ['1976-08-15', 1, 'évacuation obligatoire']
ST = {
    '97105': [FULL, DAY_WORK, NIGHT_BAN, ['1976-10-28', 0.65, 'reprise de la vie diurne ; nuit interdite'], END],
    '97124': [['1976-08-12', 0.5, 'Matouba, Papaye et une partie de la commune évacués'], FULL, DAY_WORK, NIGHT_BAN,
              ['1976-10-29', 0.65, 'plus de laissez-passer de jour ; nuit interdite'], END],
    '97104': [FULL, DAY_WORK, NIGHT_BAN, END],
    '97109': [FULL, DAY_OPEN, ['1976-10-04', 0.55, 'est du pont des Dames : nuit sur déclaration ; ailleurs 5 h – 18 h'], END],
    '97132': [FULL, DAY_OPEN, NIGHT_DECL, END],
    '97107': [FULL, DAY_OPEN, ['1976-09-15', 0.55, 'nord (jusqu’à Petit Bel Air) rouvert : 4 500 personnes'],
              ['1976-10-04', 0.3, 'nord : vie normale ; sud : nuit sur déclaration'], END],
    '97134': [FULL, DAY_OPEN, ['1976-09-15', 0, 'rouverte à la vie normale']],
    '97133': [['1976-08-17', 1, 'évacuée selon le Smithsonian (contesté)'], ['1976-08-24', 0, 'retour autorisé le 24 août']],
}
# Dated, sourced observations of people actually present (de Vanssay 1979)
OBS = {
    '97134': [['1976-09-17', 'un quart seulement est rentré ; peu restent la nuit']],
    '97132': [['1976-09-27', '500 le jour, 300 la nuit, sur 8 500 hab.']],
    '97107': [['1976-10-18', 'les 3/4 de la population sont rentrés']],
}
NAMES = {c: v['n'] for c, v in pop.items()}
NAMES['97107'] = 'Capesterre-Belle-Eau'
rows = []
for grp, codes in GROUP.items():
    for c in codes:
        p = pop[c]
        x, y = SEAT[c]
        o = {'n': NAMES[c], 'x': x, 'y': y, 'g': grp, 'cs': [p['1961'], p['1967'], p['1974'], p['1982'], p['1990']]}
        o['p74'] = p['1974']
        if c == '97107':
            o['old'], o['renamed'] = 'Capesterre-de-Guadeloupe', '1976-06-04'
        if c in ST:
            o['st'] = ST[c]
        if c in OBS:
            o['obs'] = OBS[c]
        if c in HOST:
            o['host'] = HOST[c]
        if c == '97133':
            o['disputed'] = True
        rows.append(f"  '{c}': {json.dumps(o, ensure_ascii=False)},")
assert len(rows) == 32 and sorted(SEAT) == sorted(pop)
comm_js = ("const COMMUNES = {\n" + "\n".join(rows) + "\n};\n")

start = h.index("// Communes as they were in 1976")
end = h.index("// Sections (hamlets) of Saint-Claude")
h = h[:start] + """// The 32 communes of the Guadeloupe archipelago in 1976 (Saint-Martin and Saint-Barthélemy, then part of
// the département, lie 230 km north and are not shown). No creation, merger or split since 1943 (INSEE COG);
// one renaming (Capesterre, 4 June 1976).
// cs: INSEE census populations 1961, 1967, 1974, 1982, 1990 (Wikipédia Module:Données, source INSEE HIST_POP_COM;
//     1982 values checked against the INSEE base-pop-historiques file: all 32 identical).
// x, y: commune seat (OSM for the southern ten, IGN ADMIN EXPRESS chef-lieu otherwise), local km.
// g: group (sud = evacuated zone, nord = northern Basse-Terre, gt = Grande-Terre, iles = dependencies).
// st: dated evacuation regime [date, map level, text]; obs: dated head-counts; host: households hosted in the
//     de Vanssay (1979) survey of 392 evacuated households. All from de Vanssay (1979) unless stated.
""" + comm_js + h[end:]

rep("const NCOMM = CDATA.codes.length + 1;   // raster index 0 = outside any commune",
    "const NCOMM = CDATA.codes.length + 1;   // raster index 0 = outside any commune\n"
    "const WD = JSON.parse(document.getElementById('wide').textContent);")
rep("const P74_EVAC = Object.values(COMMUNES).filter(c => c.ev && !c.disputed).reduce((a, c) => a + c.p74, 0);",
    "const P74_EVAC = Object.values(COMMUNES).filter(c => c.g === 'sud' && !c.disputed).reduce((a, c) => a + c.p74, 0);\n"
    "const P74_ALL = Object.values(COMMUNES).reduce((a, c) => a + c.p74, 0);\n"
    "const CENSUS_Y = [1961, 1967, 1974, 1982, 1990];\n"
    "// Evacuees in reception centres (de Vanssay 1979, p. 30 and p. 80, from prefecture reports)\n"
    "const CENTRES = [['1976-08-15', 18500, 'dans les centres le soir du 15 août'], ['1976-08-31', 20000, 'environ, fin août'],\n"
    "  ['1976-09-15', 32788, 'rationnaires au 15 septembre'], ['1976-11-18', 7000, 'encore dans les camps le 18 novembre']];")

# ---------------------------------------------------------------- relief
rep("acc = (acc + u16[o + i]) & 0xffff; data[o + i] = acc / 20 - 500; }",
    "acc = (acc + u16[o + i]) & 0xffff; data[o + i] = acc / sc - 500; }")
rep("  const data = new Float32Array(g.w * g.h);\n", "  const data = new Float32Array(g.w * g.h), sc = g.s || 20;\n")
rep("let REG = null, DOMEG = null;", "let REG = null, DOMEG = null, WIDE = null;")
rep("  [REG, DOMEG] = await Promise.all([decodeGrid(m.region), decodeGrid(m.dome)]);",
    "  [REG, DOMEG, WIDE] = await Promise.all([decodeGrid(m.region), decodeGrid(m.dome), decodeGrid(WD.dem)]);")
rep("""function heightAt(x, y) {
  let h = sampleGrid(REG, x, y);""",
    """// Detail frame of the southern Basse-Terre mesh (km); outside it the ~150 m archipelago grid is used.
const DETAIL = { x0: -15, x1: 15, y0: -13, y1: 11 };
function heightAt(x, y) {
  const mr = Math.min(x - REG.x0, REG.x1 - x, y - REG.yBot, REG.yTop - y);
  let h = mr > 0 ? sampleGrid(REG, x, y) : sampleGrid(WIDE, x, y);
  if (mr > 0 && mr < 0.4) h = lerp(sampleGrid(WIDE, x, y), h, mr / 0.4);""")

# ---------------------------------------------------------------- evacuation state per commune
rep("""function evacC(code, date) {
  const ev = COMMUNES[code]?.ev;
  return ev ? after(date, ev[0], ev[1]) * (1 - after(date, ev[2], ev[3])) : 0;
}""", """/** Map level of the evacuation regime in force at `date` (see COMMUNES.st), with a half-day ramp. */
function evacC(code, date) {
  const st = COMMUNES[code]?.st;
  if (!st) return 0;
  let v = 0;
  for (const [d, lv] of st) v = lerp(v, lv, after(date, d, 0.5));
  return v;
}
/** Hosting communes (de Vanssay survey), highlighted while the evacuation lasts. */
function hostC(code, date) {
  return COMMUNES[code]?.host >= 5 ? after(date, '1976-08-15', 0.6) * (1 - after(date, '1976-12-01', 4)) : 0;
}
function lastDated(list, date) {
  let r = null;
  for (const it of list || []) if (date >= dayMs(it[0])) r = it;
  return r;
}""")

# ---------------------------------------------------------------- terrain material + wide mesh
rep("  uCEv: { value: new Float32Array(17) },   // evacuation state per commune raster index",
    "  uCEv: { value: new Float32Array(33) },   // evacuation level (>0) or hosting (<0) per commune raster index")
rep("""function buildTerrain() {
  const NX = 440, NY = 370;""", """const TERRAIN_W = { ...TERRAIN_U, uDens: { value: null }, uComm: { value: null }, uGrid: { value: new THREE.Vector4() } };
const inDetail = (x, y) => x > DETAIL.x0 + 0.25 && x < DETAIL.x1 - 0.25 && y > DETAIL.y0 + 0.25 && y < DETAIL.y1 - 0.25;

/** Detailed southern mesh (warped grid), or the archipelago mesh with a hole under the detailed one. */
function buildTerrain(wide = false) {
  const U = wide ? TERRAIN_W : TERRAIN_U;
  const NX = wide ? 455 : 440, NY = wide ? 393 : 370;""")
rep("    const yk = warp(-1 + 2 * j / NY, 13, 11);", "    const yk = wide ? lerp(WIDE.yBot, WIDE.yTop, j / NY) : warp(-1 + 2 * j / NY, 13, 11);")
rep("      const xk = warp(-1 + 2 * i / NX, 15, 15);", "      const xk = wide ? lerp(WIDE.x0, WIDE.x1, i / NX) : warp(-1 + 2 * i / NX, 15, 15);")
rep("""  const idx = new Uint32Array(NX * NY * 6);
  let q = 0;
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
    const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1;
    idx[q++] = a;""", """  let idx = new Uint32Array(NX * NY * 6);
  let q = 0;
  for (let j = 0; j < NY; j++) for (let i = 0; i < NX; i++) {
    const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1;
    if (wide && inDetail(xs[a], ys[a]) && inDetail(xs[b], ys[b]) && inDetail(xs[c], ys[c]) && inDetail(xs[d], ys[d])) continue;
    idx[q++] = a;""")
rep("""  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  geo.computeVertexNormals();
  // Winding check: normals must point up
  if (geo.attributes.normal.getY(Math.floor(nv / 2)) < 0) {""", """  idx = idx.slice(0, q);
  geo.setIndex(new THREE.BufferAttribute(idx, 1));
  geo.computeVertexNormals();
  // Winding check: normals must point up (vertex 0 is open sea in both meshes)
  if (geo.attributes.normal.getY(0) < 0) {""")
rep("""  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.93, metalness: 0 });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, TERRAIN_U);""", """  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.93, metalness: 0,
    polygonOffset: !wide, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);""")
rep("        uniform float uCEv[17];", "        uniform float uCEv[33];")
rep("""          float z = commEv(p);
          float rim = 0.0;
          rim = max(rim, abs(z - commEv(p + vec2(1.2, 0.0))));
          rim = max(rim, abs(z - commEv(p - vec2(1.2, 0.0))));
          rim = max(rim, abs(z - commEv(p + vec2(0.0, 1.2))));
          rim = max(rim, abs(z - commEv(p - vec2(0.0, 1.2))));
          float stripes = smoothstep(0.25, 0.3, abs(fract((p.x + p.y) * 0.18) - 0.5));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.85, 0.32, 0.07), (z * (0.09 + 0.09 * stripes) + smoothstep(0.05, 0.6, rim) * 0.45) * land);""",
    """          // Positive = evacuation regime level, negative = hosting commune
          float zr = commEv(p), z = max(zr, 0.0), zh = max(-zr, 0.0);
          float rim = 0.0;
          rim = max(rim, abs(z - max(commEv(p + vec2(1.2, 0.0)), 0.0)));
          rim = max(rim, abs(z - max(commEv(p - vec2(1.2, 0.0)), 0.0)));
          rim = max(rim, abs(z - max(commEv(p + vec2(0.0, 1.2)), 0.0)));
          rim = max(rim, abs(z - max(commEv(p - vec2(0.0, 1.2)), 0.0)));
          float stripes = smoothstep(0.25, 0.3, abs(fract((p.x + p.y) * 0.18) - 0.5));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.85, 0.32, 0.07), (z * (0.09 + 0.09 * stripes) + smoothstep(0.05, 0.6, rim) * 0.45) * land);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.25, 0.78, 0.72), zh * 0.16 * land);""")
rep("""  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;""", """  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = !wide;
  mesh.receiveShadow = true;
  return mesh;""")

# ---------------------------------------------------------------- textures for both grids
rep("""async function loadCommunes() {
  const g = CDATA.dens;
  [DENS, CIDX] = await Promise.all([gunzipB64(g.b64), gunzipB64(g.idx)]);""", """let WDENS = null, WCIDX = null;
async function loadCommunes() {
  const g = CDATA.dens, gw = WD.grid;
  [DENS, CIDX, WDENS, WCIDX] = await Promise.all([gunzipB64(g.b64), gunzipB64(g.idx), gunzipB64(gw.b64), gunzipB64(gw.idx)]);""")
rep("""  const mk = (arr, fmt, filt) => {
    const t = new THREE.DataTexture(arr, g.w, g.h, fmt, THREE.UnsignedByteType);""", """  const mk = (arr, fmt, filt, G = g) => {
    const t = new THREE.DataTexture(arr, G.w, G.h, fmt, THREE.UnsignedByteType);""")
rep("""  TERRAIN_U.uGrid.value.set(g.x0 * KM, -g.y0 * KM, g.w * g.cell * KM, g.h * g.cell * KM);""",
    """  TERRAIN_U.uGrid.value.set(g.x0 * KM, -g.y0 * KM, g.w * g.cell * KM, g.h * g.cell * KM);
  TERRAIN_W.uDens.value = mk(WDENS, THREE.RGFormat, THREE.LinearFilter, gw);
  TERRAIN_W.uComm.value = mk(WCIDX, THREE.RedFormat, THREE.NearestFilter, gw);
  TERRAIN_W.uGrid.value.set(gw.x0 * KM, -gw.y0 * KM, gw.w * gw.cell * KM, gw.h * gw.cell * KM);""")

# ---------------------------------------------------------------- town lights for both grids
rep("""const LIGHTS_U = { uLit: { value: new Float32Array(17) } };
/** Night lights sampled from the c. 1976 built-up estimate, tagged with their commune raster index. */
function buildTownLights() {
  const gd = CDATA.dens, n = gd.w * gd.h;
  const cum = new Float64Array(n);
  let acc = 0;
  for (let k = 0; k < n; k++) { const v = DENS[k * 2]; acc += v > 6 ? v : 0; cum[k] = acc; }
  const N = 900;""", """const LIGHTS_U = { uLit: { value: new Float32Array(33) } };
/** Night lights sampled from the c. 1976 built-up estimate, tagged with their commune raster index. */
function buildTownLights(wide = false) {
  const gd = wide ? WD.grid : CDATA.dens, D = wide ? WDENS : DENS, IDX = wide ? WCIDX : CIDX, n = gd.w * gd.h;
  const cum = new Float64Array(n);
  let acc = 0;
  for (let k = 0; k < n; k++) {
    const v = D[k * 2];
    const x = gd.x0 + (k % gd.w + 0.5) * gd.cell, y = gd.y0 + (Math.floor(k / gd.w) + 0.5) * gd.cell;
    acc += v > 6 && !(wide && inDetail(x, y)) ? v : 0;
    cum[k] = acc;
  }
  const N = wide ? 1500 : 900;""")
rep("    pos.set([w.x, w.y, w.z], o * 3); town[o] = CIDX[lo];", "    pos.set([w.x, w.y, w.z], o * 3); town[o] = IDX[lo];")
rep("    #define NT 17", "    #define NT 33")

# ---------------------------------------------------------------- labels
rep("""  .lbl.evac .tag { display: inline-block; }""", """  .lbl.evac .tag, .lbl.host .tag { display: inline-block; }
  .lbl.host .tag { background: #5fc3b0; color: #04201c; }
  .lbl .st { display: block; margin-left: 11px; font-size: 10px; color: #ffd2ad; max-width: 230px; white-space: normal; }
  .lbl .st:empty, #labels.far .lbl .st { display: none; }""")
rep("""  el.innerHTML = `<span class="nm">${text}</span><span class="tag">${opts.tag ?? 'évacuée'}</span>${opts.sub ? `<span class="pop">${opts.sub}</span>` : ''}`;""",
    """  el.innerHTML = `<span class="nm">${text}</span><span class="tag">${opts.tag ?? 'évacuée'}</span>${opts.sub ? `<span class="pop">${opts.sub}</span>` : ''}${opts.code ? '<span class="st"></span>' : ''}`;""")
rep("""  townLabels = Object.entries(COMMUNES).map(([code, c]) => addLabel(c.n, c.x, c.y, 'town', {
    lift: 30, far: 380, code, comm: c, sub: `${nf.format(c.p74)} hab. (1974)`, tag: c.disputed ? 'évacuée ?' : 'évacuée' }));""",
    """  townLabels = Object.entries(COMMUNES).map(([code, c]) => addLabel(c.n, c.x, c.y, 'town', {
    lift: 30, far: c.g === 'sud' ? 1500 : 1700, zoomOut: c.g !== 'sud', code, comm: c,
    sub: `${nf.format(c.p74)} hab. (1974)`, tag: c.disputed ? 'évacuée ?' : 'évacuée' }));""")
rep("""  for (const b of CDATA.bounds) {""", """  for (const b of [...CDATA.bounds, ...WD.bounds]) {""")
rep("""    if (L.code && o > 0) {
      L.el.classList.toggle('evac', evacC(L.code, date) > 0.5);""", """    if (L.code && o > 0 && L.comm) {
      if (L.comm.old) {
        const nm = date < dayMs(L.comm.renamed) ? L.comm.old : L.comm.n;
        if (L.nm !== nm) { L.el.firstChild.textContent = nm; L.nm = nm; }
      }
      const lv = evacC(L.code, date), host = hostC(L.code, date) > 0.5;
      const tag = lv > 0.95 ? (L.comm.disputed ? 'évacuée ?' : 'évacuée') : lv > 0.6 ? 'accès de jour' : lv > 0.05 ? 'retour partiel' : 'accueil';
      if (L.tag !== tag) { L.el.querySelector('.tag').textContent = tag; L.tag = tag; }
      L.el.classList.toggle('evac', lv > 0.05);
      L.el.classList.toggle('host', host && lv <= 0.05);
      const s = lastDated(L.comm.st, date), ob = lastDated(L.comm.obs, date);
      let st = '';
      if (s && date < dayMs('1976-12-20')) st = `${fmtShort(s[0])} : ${s[2]}`;
      if (ob && date < dayMs('1976-11-18')) st = `${fmtShort(ob[0])} : ${ob[1]}`;
      if (L.st !== st) { L.el.querySelector('.st').textContent = st; L.st = st; }
    } else if (L.code && o > 0) {
      L.el.classList.toggle('evac', evacC(L.code, date) > 0.5);""")
rep("function updateLabels(date) {\n  const W = window.innerWidth, H = window.innerHeight;",
    "function updateLabels(date) {\n  const W = window.innerWidth, H = window.innerHeight;\n  labelsEl.classList.toggle('far', camera.position.distanceTo(controls.target) > 420);")
rep("    if (L.from) o *= date >= dayMs(L.from) ? 1 : 0;",
    "    if (L.from) o *= date >= dayMs(L.from) ? 1 : 0;\n"
    "    // Labels outside the evacuated south appear only once the camera pulls back\n"
    "    if (L.zoomOut) o *= smoothstep(190, 290, camera.position.distanceTo(controls.target));")
rep("function fmtDate(ms) {", "function fmtShort(str) { const d = new Date(dayMs(str)); return `${d.getUTCDate() === 1 ? '1er' : d.getUTCDate()} ${MOIS_C[d.getUTCMonth()]}`; }\nfunction fmtDate(ms) {")

# ---------------------------------------------------------------- per-frame uniforms
rep("  CDATA.codes.forEach((c, k) => { TERRAIN_U.uCEv.value[k + 1] = evacC(c, date); });",
    "  CDATA.codes.forEach((c, k) => { const v = evacC(c, date); TERRAIN_U.uCEv.value[k + 1] = v > 0.01 ? v : -hostC(c, date); });")

# ---------------------------------------------------------------- init: wide mesh, lights
rep("""  terrain = buildTerrain();
  scene.add(terrain);""", """  terrain = buildTerrain();
  scene.add(terrain);
  scene.add(buildTerrain(true));""")
rep("  townLights = buildTownLights(); scene.add(townLights);",
    "  townLights = buildTownLights(); scene.add(townLights);\n  scene.add(buildTownLights(true));")

# ---------------------------------------------------------------- camera, fog
rep("controls.maxDistance = 420;", "controls.maxDistance = 1150;")
rep("window.innerHeight, 0.1, 4000);", "window.innerHeight, 0.5, 4000);   // near 0.5: depth precision for the low Grande-Terre seen from afar")
rep("  evac: { t: [-4, 3, 36], d: 215, az: -8, el: 55 },",
    "  evac: { t: [-4, 3, 36], d: 215, az: -8, el: 55 },\n  archipel: { t: [215, 0, -95], d: 820, az: 38, el: 52 },")
rep("""  FOG_U.uFogC.value.copy(hor);
  FOG_U.uFogD.value = scene.fog.density;""", """  // Thinner haze when the camera pulls back to the whole archipelago
  scene.fog.density *= clamp(Math.pow(190 / camera.position.distanceTo(controls.target), 1.8), 0.05, 1);
  sea.material.opacity = lerp(0.86, 0.985, smoothstep(250, 700, camera.position.distanceTo(controls.target)));
  FOG_U.uFogC.value.copy(hor);
  FOG_U.uFogD.value = scene.fog.density;""")

# ---------------------------------------------------------------- flows to the hosting areas
rep("""    [VF, [-3.3, -8.2], ...EAST.slice(1)],
  ].map(r => {""", """    [VF, [-3.3, -8.2], ...EAST.slice(1)],
    // Onwards to the Pointe-à-Pitre area (201 of 392 surveyed households) and northern Basse-Terre
    [BT, ...EAST, [8.6, 14.5], [7.86, 16.21], [9.6, 19.8], [12.2, 21.3], [13.94, 21.68]],
    [SC, [-5.6, -3.6], [-6.6, -4.9], ...EAST, [8.6, 14.5], [7.86, 16.21], [9.6, 19.8], [12.2, 21.3], [16.96, 25.02]],
    [CP, [10.9, 4.0], [11.3, 10.5], [8.6, 14.5], [7.86, 16.21], [8.22, 24.64]],
    [TR, [5.0, -6.0], [8.0, -3.6], CP, [10.9, 4.0], [11.3, 10.5], [8.6, 14.5], [9.6, 19.8], [12.2, 21.3], [18.38, 17.79]],
    [VH, [-11.4, 5.5], [-11.8, 10.5], [-12.6, 15.0], [-13.51, 20.75], [-13.95, 28.97]],
  ].map(r => {""")
rep("  const N = 320, pos = new Float32Array(N * 3);", "  const N = 560, pos = new Float32Array(N * 3);")

# ---------------------------------------------------------------- events
rep("SRC = { IPGP: 'Chronologie IPGP 1975–77',", "SRC = { DV: 'J. de Vanssay, thèse 1979 (chronologie d’après France-Antilles, FR3 et la préfecture)', IPGP: 'Chronologie IPGP 1975–77',")
rep("""  { d: '1976-08-15', dwell: 10, cam: 'evac', evac: 'full', title: '15 août : évacuation obligatoire',""",
    """  { d: '1976-08-15', dwell: 12, cam: 'archipel', evac: 'full', title: '15 août : évacuation obligatoire',""")
rep("""ces sept communes comptaient 72 265 habitants au recensement de 1974. Elles resteront éloignées environ trois mois et demi.',
    src: `${SRC.SEAN} ; ${SRC.WIKI} ; Mairie de Trois-Rivières ; Éd. de la Sorbonne ; INSEE 1974` },""",
    """ces sept communes comptaient 72 265 habitants au recensement de 1974. Le soir même, 18 500 personnes gagnent les centres d’hébergement, 98 camps répartis dans 18 communes de Basse-Terre et de Grande-Terre ; les autres logent chez des parents, des amis ou en location, surtout dans la région pointoise.',
    src: `${SRC.SEAN} ; ${SRC.WIKI} ; Mairie de Trois-Rivières ; Éd. de la Sorbonne ; INSEE 1974 ; ${SRC.DV}` },
  { d: '1976-08-24T12:00', minor: true, head: 'Communes', toast: '24 août — les habitants de Vieux-Fort sont autorisés à rentrer chez eux.', src: SRC.DV },
  { d: '1976-08-26T12:00', minor: true, head: 'Communes', toast: '26 août — barrages ouverts de 7 h à 18 h pour Capesterre, Trois-Rivières, Gourbeyre et Vieux-Habitants.', src: SRC.DV },""")
# Anchor new majors on existing dated entries (keep chronological order in EVENTS)
rep("""  { d: '1976-09-22T06:15',""", """  { d: '1976-09-15T12:00', dwell: 8, cam: 'archipel', evac: 'part', title: '15 septembre : premiers retours',
    text: 'Vieux-Habitants et Capesterre jusqu’à Petit Bel Air sont rouverts à la vie normale : 4 500 personnes peuvent rentrer. Le retour reste timide : deux jours plus tard, un quart seulement des habitants de Vieux-Habitants est revenu. Le même jour, 32 788 personnes reçoivent des rations dans les centres d’hébergement.',
    src: SRC.DV },
  { d: '1976-09-27T12:00', minor: true, head: 'Population', toast: '27 septembre — Trois-Rivières : 500 personnes viennent travailler le jour, 300 restent la nuit, sur 8 500 habitants.', src: SRC.DV },
  { d: '1976-09-22T06:15',""")
rep("""  { d: '1976-10-10T11:10',""", """  { d: '1976-10-04T12:00', dwell: 7, cam: 'archipel', evac: 'part', title: '4 octobre : nouveau régime de séjour',
    text: 'La préfecture gradue l’accès. Vie normale à Vieux-Habitants et au nord de Capesterre. Au sud de Capesterre, à Trois-Rivières et à l’est de Gourbeyre : accès libre le jour, nuit possible sur déclaration à la gendarmerie. Basse-Terre, Saint-Claude, Baillif et le reste de Gourbeyre : ouverts de 5 h à 18 h, nuit interdite.',
    src: SRC.DV },
  { d: '1976-10-10T11:10',""")
rep("""  { d: '1976-10-22T13:30',""", """  { d: '1976-10-18T12:00', minor: true, head: 'Population', toast: '18 octobre — Capesterre : « les 3/4 de la population sont rentrés ».', src: SRC.DV },
  { d: '1976-10-22T13:30',""")
rep("""  { d: '1976-11-01T13:00',""", """  { d: '1976-10-28T12:00', minor: true, head: 'Communes', toast: '28–29 octobre — reprise de la vie diurne à Basse-Terre ; plus de laissez-passer pour Saint-Claude.', src: SRC.DV },
  { d: '1976-11-01T13:00',""")
rep("""  { d: '1976-11-18', dwell: 9, cam: 'evac', evac: 'return', title: '18 novembre : le retour est décidé',
    text: 'Une conférence d’experts, réunie du 15 au 18 novembre, recommande le retour des habitants à Basse-Terre, et le retour est annoncé. Les explosions continuent, plus faibles : 1er, 6, 7, 10 et 30 novembre.',
    src: `${SRC.IPGP} ; ${SRC.SEAN}` },""", """  { d: '1976-11-18', dwell: 9, cam: 'archipel', evac: 'return', title: '18 novembre : le retour est décidé',
    text: 'Une conférence d’experts, réunie à Paris du 15 au 18 novembre, conclut à la fin de la crise ; le gouvernement autorise le retour à Basse-Terre à dater du 1er décembre. La veille, France-Antilles estimait que 15 à 20 % seulement de la population était revenue ; 7 000 réfugiés restent dans les camps. Les explosions continuent, plus faibles : 1er, 6, 7, 10 et 30 novembre.',
    src: `${SRC.IPGP} ; ${SRC.SEAN} ; ${SRC.DV}` },""")
rep("""    text: 'Selon le Smithsonian, tous les évacués ont pu rentrer chez eux. D’autres sources datent la fin de l’évacuation au 18 novembre ou au 15 décembre. La crise ne fait aucune victime.',
    src: `${SRC.SEAN} ; ${SRC.WIKI} ; SwissEduc` },""", """    text: 'Fin de l’évacuation à Basse-Terre, Saint-Claude et Baillif : selon le Smithsonian, tous les évacués peuvent rentrer. D’autres sources datent la fin au 18 novembre (décision) ou au 15 décembre. Le retour est lent : écoles de Basse-Terre rouvertes le 1er janvier 1977, hôpitaux toujours fermés fin décembre. La crise ne fait aucune victime.',
    src: `${SRC.SEAN} ; ${SRC.WIKI} ; SwissEduc ; ${SRC.DV}` },""")

# ---------------------------------------------------------------- HUD status line
rep("""  else if (date < dayMs('1976-11-18')) {
    pill.className = 'pill on';
    pill.textContent = em < 0.99 ? 'Évacuation en cours' : 'Zone évacuée';
    txt.textContent = em < 0.99 ? 'Matouba, Papaye, Saint-Claude…' : '7 communes · 72 000 à 73 600 personnes';""",
    """  else if (date < dayMs('1976-11-18')) {
    pill.className = 'pill on';
    const early = date < dayMs('1976-08-15') + DAY * 0.5;
    pill.textContent = early ? 'Évacuation en cours' : date < dayMs('1976-09-15') ? 'Zone évacuée' : 'Retours partiels';
    const ce = lastDated(CENTRES, date);
    txt.textContent = early ? 'Matouba, Papaye, Saint-Claude…' : ce ? `${fmt.format(ce[1])} en centres d’hébergement (${fmtShort(ce[0])})` : '7 communes · 72 000 à 73 600 personnes';""")

# ---------------------------------------------------------------- population panel
rep("""  .note { font-size: 10.5px; color: var(--muted); margin-top: 6px; }""", """  .note { font-size: 10.5px; color: var(--muted); margin-top: 6px; }
  #popPanel { position: fixed; right: 16px; top: 384px; bottom: 170px; width: 290px; padding: 10px 12px; display: flex; flex-direction: column; }
  #popPanel[hidden] { display: none; }
  #popPanel h2 { margin: 0 0 4px; font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); font-weight: 600; }
  #popHead { font-size: 11.5px; color: #d9dfdc; }
  #popHead b { font-variant-numeric: tabular-nums; }
  #popList { overflow: auto; margin-top: 6px; padding-right: 4px; flex: 1; }
  .pg { margin: 8px 0 2px; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: var(--sulfur); }
  .pr { display: grid; grid-template-columns: 1fr auto 58px; align-items: center; gap: 6px; font-size: 11.5px; padding: 1px 0; }
  .pr .v { font-variant-numeric: tabular-nums; color: #f1f4f2; }
  .pr svg { width: 58px; height: 16px; display: block; }
  .pr .c { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 5px; vertical-align: 1px; background: rgba(255,255,255,.25); }
  .pr.ev .c { background: var(--evac); }
  .pr.pa .c { background: #f0b27a; }
  .pr.ho .c { background: #5fc3b0; }
  .plg { font-size: 10px; color: var(--muted); margin-top: 6px; }""")
rep("""    #btnCam span, #btnInfo span, #btnBati span { display: none; }""",
    """    #btnCam span, #btnInfo span, #btnBati span, #btnPop span { display: none; }
    #popPanel { left: 16px; right: 16px; top: 16px; bottom: 92px; width: auto; z-index: 5; background: var(--panel-solid); }""")
rep("""<section id="caption" class="panel" aria-live="polite">""", """<aside id="popPanel" class="panel" aria-label="Habitants par commune">
  <h2>Habitants par commune · INSEE</h2>
  <div id="popHead"></div>
  <div id="popList"></div>
  <div class="plg">Chiffre : dernier recensement connu à la date affichée (1974). Courbe : recensements 1961 → 1990, trait = date affichée ; la partie après le trait n’était pas encore connue. <span class="c" style="background:var(--evac)"></span>évacuée · <span class="c" style="background:#f0b27a"></span>retour partiel · <span class="c" style="background:#5fc3b0"></span>accueil (enquête)</div>
</aside>
<section id="caption" class="panel" aria-live="polite">""")
rep("""  <button class="btn" id="btnInfo" title="Sources et approximations">""",
    """  <button class="btn" id="btnPop" aria-pressed="true" title="Habitants par commune (recensements INSEE)"><svg viewBox="0 0 24 24"><path d="M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm8 0a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM1 21v-2c0-3 4-5 8-5s8 2 8 5v2zm17 0v-2c0-1.5-.6-2.8-1.7-3.8 3 .3 6.7 1.6 6.7 3.8v2z"/></svg><span>Habitants</span></button>
  <button class="btn" id="btnInfo" title="Sources et approximations">""")
rep("""  const dlg = $('info');""", """  $('btnPop').addEventListener('click', () => {
    const pp = $('popPanel'), show = pp.hidden;
    pp.hidden = !show;
    $('btnPop').setAttribute('aria-pressed', String(show));
  });
  if (window.innerWidth <= 760) { $('popPanel').hidden = true; $('btnPop').setAttribute('aria-pressed', 'false'); }
  buildPopPanel();
  const dlg = $('info');""")
rep("""/* ---------- Seismic chart ---------- */""", """/* ---------- Population panel ---------- */
const POP_GROUPS = [['sud', 'Sud Basse-Terre (zone évacuée)'], ['nord', 'Nord Basse-Terre'], ['gt', 'Grande-Terre'],
  ['iles', 'Les Saintes, Marie-Galante, La Désirade']];
const popRows = [];
let popKey = '';
function sparkPts(cs) {
  const lo = Math.min(...cs) * 0.92, hi = Math.max(...cs) * 1.04;
  return cs.map((v, i) => [2 + (CENSUS_Y[i] - 1961) / 29 * 54, 14 - (v - lo) / (hi - lo) * 12]);
}
function buildPopPanel() {
  const list = $('popList');
  for (const [g, title] of POP_GROUPS) {
    const hd = document.createElement('div');
    hd.className = 'pg'; hd.textContent = title;
    list.appendChild(hd);
    const codes = Object.keys(COMMUNES).filter(c => COMMUNES[c].g === g).sort((a, b) => COMMUNES[b].p74 - COMMUNES[a].p74);
    for (const code of codes) {
      const c = COMMUNES[code], P = sparkPts(c.cs);
      const row = document.createElement('div');
      row.className = 'pr';
      row.title = `${c.n} — recensements INSEE : ` + c.cs.map((v, i) => `${CENSUS_Y[i]} : ${fmt.format(v)}`).join(' · ');
      row.innerHTML = `<span><span class="c"></span>${c.n}</span><span class="v">${fmt.format(c.p74)}</span>
        <svg viewBox="0 0 60 16" aria-hidden="true"><polyline points="${P.map(p => p.join(',')).join(' ')}" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1.2"/>
        <polyline class="known" fill="none" stroke="#e6c55a" stroke-width="1.6"/><line class="cur" y1="0" y2="16" stroke="#fff" stroke-width="1" opacity=".7"/></svg>`;
      list.appendChild(row);
      popRows.push({ code, c, row, P, known: row.querySelector('.known'), cur: row.querySelector('.cur') });
    }
  }
}
function updatePopPanel(date) {
  const key = new Date(date).toISOString().slice(0, 10);
  if (key === popKey || $('popPanel').hidden) return;
  popKey = key;
  const yr = new Date(date).getUTCFullYear() + new Date(date).getUTCMonth() / 12;
  const cx = 2 + (yr - 1961) / 29 * 54;
  for (const r of popRows) {
    const pts = r.P.filter((p, i) => CENSUS_Y[i] <= yr);
    r.known.setAttribute('points', [...pts, [cx, lerp(pts[pts.length - 1][1], r.P[pts.length]?.[1] ?? pts[pts.length - 1][1], 0)]].map(p => p.join(',')).join(' '));
    r.cur.setAttribute('x1', cx.toFixed(1)); r.cur.setAttribute('x2', cx.toFixed(1));
    const lv = evacC(r.code, date), host = hostC(r.code, date) > 0.5;
    r.row.classList.toggle('ev', lv > 0.6);
    r.row.classList.toggle('pa', lv > 0.05 && lv <= 0.6);
    r.row.classList.toggle('ho', host && lv <= 0.05);
  }
  const ce = lastDated(CENTRES, date);
  let line = `<b>${fmt.format(P74_ALL)}</b> habitants dans les 32 communes au recensement de 1974, dont <b>${fmt.format(P74_EVAC)}</b> dans les 7 communes évacuées le 15 août 1976.`;
  if (date >= dayMs('1976-08-15') && date < dayMs('1976-12-01')) {
    line += ce ? `<br>Centres d’hébergement : <b>${fmt.format(ce[1])}</b> ${ce[2]}.` : '';
    line += ' Pas de décompte officiel connu par commune d’accueil.';
  } else if (date >= dayMs('1976-12-01')) line += '<br>Évacuation levée le 1er décembre ; les camps ferment peu à peu.';
  $('popHead').innerHTML = line;
}

/* ---------- Seismic chart ---------- */""")
rep("""  updateFlows(date, t);""", """  updateFlows(date, t);
  updatePopPanel(date);""")

# ---------------------------------------------------------------- texts
rep("""  <div class="kicker">Guadeloupe · Basse-Terre</div>""", """  <div class="kicker">Guadeloupe · Basse-Terre et Grande-Terre</div>""")
rep("""aria-label="Vue 3D de la Soufrière et du sud de la Basse-Terre\"""", """aria-label="Vue 3D de la Soufrière et de l’archipel de la Guadeloupe\"""")
rep("""    <h3>Données absentes</h3>
    <ul>""", """    <h3>Données absentes</h3>
    <ul>
      <li>Nombre d’évacués hébergés par commune d’accueil : aucun décompte officiel trouvé. Seule l’enquête de J. de Vanssay (392 ménages, recrutés par les écoles, fonctionnaires surreprésentés) donne une répartition, affichée comme telle (« accueil »). Les communes d’accueil marquées sont celles qui comptent au moins 5 ménages de l’enquête ; la thèse cite 98 camps dans 18 communes sans les nommer.</li>
      <li>Nombre de départs vers la métropole et nombre de personnes restées dans la zone malgré l’ordre : non chiffrés dans les sources consultées (seulement « quelques individus », de Vanssay).</li>
      <li>Population entre deux recensements : non représentée. Le chiffre affiché reste celui de 1974 jusqu’au recensement suivant (1982) ; aucune interpolation.</li>""")
rep("""    <h3>Sources</h3>
    <ul>""", """    <h3>Sources</h3>
    <ul>
      <li>J. de Vanssay de Blavous (1979), thèse, CUAG, sur l’évacuation de 1976 : chronologie au jour le jour (France-Antilles, FR3, préfecture), régimes de séjour par commune, effectifs des centres d’hébergement, enquête auprès de 392 ménages : <a href="https://www.ipgp.fr/~beaudu/soufriere/doc/1979_deVanssay_these.pdf" target="_blank" rel="noopener">ipgp.fr/~beaudu/soufriere/doc/1979_deVanssay_these.pdf</a></li>""")
rep("""      <li><b>Lieux</b> :""", """      <li><b>Archipel</b> : Grande-Terre, nord de la Basse-Terre, Les Saintes, Marie-Galante et La Désirade viennent du même MNT IGN RGE ALTI®, rééchantillonné à environ 150 m (0,5 m de précision verticale). Le bâti de 1976 y est estimé par la même méthode qu’au sud (BD TOPO, grille de 100 m). Saint-Martin et Saint-Barthélemy, rattachés au département en 1976, sont hors champ.</li>
      <li><b>Régimes d’évacuation par commune</b> : dates et textes de la thèse de J. de Vanssay. L’intensité de la teinte orange (évacuée, accès de jour, nuit sur déclaration) est une échelle visuelle, pas une proportion d’habitants. Les flèches vers la région pointoise et le nord de la Basse-Terre sont schématiques : elles suivent les grands axes routiers actuels.</li>
      <li><b>Lieux</b> :""")

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
