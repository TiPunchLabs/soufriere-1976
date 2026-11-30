"""Patch soufriere-1976.html: communes of 1976, built-up 1976 vs today, evacuation by commune."""
import sys

HTML, DATA = sys.argv[1], sys.argv[2]
s = open(HTML, encoding="utf8").read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (n, old[:90])
    s = s.replace(old, new)


# ---------- data block
data = open(DATA, encoding="utf8").read()
rep('<script type="module">', f'<script type="application/json" id="communes">{data}</script>\n<script type="module">')

# ---------- CSS
rep("  .lbl.evac .tag { display: inline-block; }",
    """  .lbl.evac .tag { display: inline-block; }
  .lbl .pop { display: block; margin-left: 11px; font-size: 10.5px; font-weight: 500; color: #f1f4f2; font-variant-numeric: tabular-nums; }
  .lbl.section { font-size: 11px; color: #e3e7e5; }""")
rep("#btnCam span, #btnInfo span { display: none; }", "#btnCam span, #btnInfo span, #btnBati span { display: none; }")

# ---------- controls: built-up toggle
rep('<button class="btn" id="btnInfo"',
    '<button class="btn" id="btnBati" aria-pressed="false" title="Comparer le bâti estimé de 1976 au bâti actuel">'
    '<svg viewBox="0 0 24 24"><path d="M3 21V10l6-4 6 4v11h-4v-5H7v5zm14 0V8h4v13z"/></svg><span>Bâti : 1976</span></button>\n  '
    '<button class="btn" id="btnInfo"')

# ---------- geography constants
start = s.index("const TOWNS = [")
end = s.index("];", start) + 2
s = s[:start] + """// Communes as they were in 1976 (no creation, merger or split since 1943 in the INSEE COG; one renaming).
// p74: INSEE census 1974 (via Wikipédia, Module:Données, checked against INSEE 1982 values).
// x, y: commune seat (OSM, or IGN ADMIN EXPRESS for Bouillante and Goyave).
// ev: [start, ramp days, return, ramp days] of the evacuation, per commune.
const COMMUNES = {
  '97105': { n: 'Basse-Terre', x: -7.43, y: -4.966, p74: 15457, ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  '97124': { n: 'Saint-Claude', x: -3.665, y: -2.157, p74: 9745, ev: ['1976-08-12', 3, '1976-11-18', 13] },
  '97109': { n: 'Gourbeyre', x: -3.001, y: -5.523, p74: 6813, ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  '97104': { n: 'Baillif', x: -8.72, y: -2.485, p74: 5847, ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  '97134': { n: 'Vieux-Habitants', x: -10.678, y: 1.587, p74: 7391, ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  '97132': { n: 'Trois-Rivières', x: 2.111, y: -7.547, p74: 8869, ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  '97107': { n: 'Capesterre-Belle-Eau', old: 'Capesterre-de-Guadeloupe', renamed: '1976-06-04', x: 10.074, y: -0.293, p74: 18143,
    ev: ['1976-08-15', 0.6, '1976-11-18', 7] },
  // Disputed: evacuated on 17 Aug per SEAN/IPGP; allowed to stay per the Trois-Rivières town hall and Éd. de la Sorbonne.
  '97133': { n: 'Vieux-Fort', x: -3.417, y: -10.474, p74: 1157, ev: ['1976-08-17', 0.6, '1976-11-18', 7], disputed: true },
  '97106': { n: 'Bouillante', x: -11.33, y: 9.666, p74: 6364, ev: null },
  '97114': { n: 'Goyave', x: 9.521, y: 9.713, p74: 2588, ev: null },
};
// Sections (hamlets) of Saint-Claude, evacuated first
const SECTIONS = [
  { n: 'Matouba', x: -3.387, y: -0.403, c: '97124' },
  { n: 'Papaye', x: -2.41, y: 0.024, c: '97124' },
];
const CDATA = JSON.parse(document.getElementById('communes').textContent);
const NCOMM = CDATA.codes.length + 1;   // raster index 0 = outside any commune
const P74_EVAC = Object.values(COMMUNES).filter(c => c.ev && !c.disputed).reduce((a, c) => a + c.p74, 0);""" + s[end:]

start = s.index("// Schematic evacuation zone")
end = s.index("\n", s.index("const EVAC_ZONE")) + 1
s = s[:start] + s[end:]

# ---------- decode commune grids
rep("async function loadDEM() {", """let DENS = null, CIDX = null;
async function gunzipB64(b64) {
  const bin = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const stream = new Blob([bin]).stream().pipeThrough(new DecompressionStream('gzip'));
  return new Uint8Array(await new Response(stream).arrayBuffer());
}
/** Built-up coverage (RG: c. 1976 estimate, today) and commune index rasters on a 50 m grid. */
async function loadCommunes() {
  const g = CDATA.dens;
  [DENS, CIDX] = await Promise.all([gunzipB64(g.b64), gunzipB64(g.idx)]);
  const mk = (arr, fmt, filt) => {
    const t = new THREE.DataTexture(arr, g.w, g.h, fmt, THREE.UnsignedByteType);
    t.unpackAlignment = 1; t.magFilter = filt; t.minFilter = filt; t.needsUpdate = true;
    return t;
  };
  TERRAIN_U.uDens.value = mk(DENS, THREE.RGFormat, THREE.LinearFilter);
  TERRAIN_U.uComm.value = mk(CIDX, THREE.RedFormat, THREE.NearestFilter);
  TERRAIN_U.uGrid.value.set(g.x0 * KM, -g.y0 * KM, g.w * g.cell * KM, g.h * g.cell * KM);
}
function evacC(code, date) {
  const ev = COMMUNES[code]?.ev;
  return ev ? after(date, ev[0], ev[1]) * (1 - after(date, ev[2], ev[3])) : 0;
}
async function loadDEM() {""")

rep("""function evacMain(date) {
  return after(date, '1976-08-12', 3) * (1 - after(date, '1976-11-18', 13));
}
function evacVF(date) {
  return after(date, '1976-08-17', 0.6) * (1 - after(date, '1976-11-18', 13));
}""", """function evacMain(date) {
  return evacC('97105', date);
}""")

# ---------- terrain uniforms & shader
rep("""  uEvac: { value: 0 },
  uEvacVF: { value: 0 },
  uZone: { value: EVAC_ZONE.map(([x, y, r]) => new THREE.Vector3(x * KM, -y * KM, r * KM)) },
  uVF: { value: new THREE.Vector3(-3.417 * KM, 10.474 * KM, 1.2 * KM) },""",
    """  uDens: { value: null },
  uComm: { value: null },
  uGrid: { value: new THREE.Vector4() },   // x0, -y0 (world), width, height (world units)
  uCEv: { value: new Float32Array(17) },   // evacuation state per commune raster index
  uNow: { value: 0 },                      // 0 = built-up c. 1976, 1 = today""")
rep("""        uniform float uDefol, uEvac, uEvacVF;
        uniform vec3 uZone[5];
        uniform vec3 uVF;""", """        uniform float uDefol, uNow;
        uniform sampler2D uDens, uComm;
        uniform vec4 uGrid;
        uniform float uCEv[17];
        vec2 gridUV(vec2 p) { return vec2((p.x - uGrid.x) / uGrid.z, (uGrid.y - p.y) / uGrid.w); }
        float commAt(vec2 uv) { return uCEv[int(texture2D(uComm, uv).r * 255.0 + 0.5)]; }
        // Bilinear blend of per-texel evacuation states: smooth boundary instead of 50 m stair steps
        float commEv(vec2 p) {
          vec2 sz = vec2(textureSize(uComm, 0));
          vec2 t = gridUV(p) * sz - 0.5, f = fract(t), b = (floor(t) + 0.5) / sz, d = 1.0 / sz;
          return mix(mix(commAt(b), commAt(b + vec2(d.x, 0.0)), f.x), mix(commAt(b + vec2(0.0, d.y)), commAt(b + d), f.x), f.y);
        }""")
rep("""          float zone = 0.0;
          for (int i = 0; i < 5; i++) { float dz = length(p - uZone[i].xy); zone = max(zone, smoothstep(uZone[i].z, uZone[i].z - 4.0, dz)); }
          float vf = smoothstep(uVF.z, uVF.z - 4.0, length(p - uVF.xy)) * uEvacVF;
          float z = max(zone * uEvac, vf);
          float stripes = smoothstep(0.25, 0.3, abs(fract((p.x + p.y) * 0.18) - 0.5));
          float edge = clamp(zone * (1.0 - zone) * 4.0, 0.0, 1.0) * uEvac;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.85, 0.32, 0.07), (z * (0.09 + 0.09 * stripes) + edge * 0.28) * land);""",
    """          // Built-up areas (BD TOPO footprints; c. 1976 = estimate, see notes)
          vec2 dn = texture2D(uDens, gridUV(p)).rg;
          float bd = mix(dn.r, dn.g, uNow);
          float speck = step(tnHash(floor(p * 4.0)), bd * 1.5) * smoothstep(0.015, 0.06, bd);
          vec3 roof = mix(vec3(0.66, 0.60, 0.53), vec3(0.58, 0.33, 0.24), step(0.6, tnHash(floor(p * 4.0) + 7.0)));
          diffuseColor.rgb = mix(diffuseColor.rgb, roof, (smoothstep(0.03, 0.4, bd) * 0.45 + speck * 0.55) * land);
          // Evacuation by commune, with a brighter rim along the zone boundary
          float z = commEv(p);
          float rim = 0.0;
          rim = max(rim, abs(z - commEv(p + vec2(1.2, 0.0))));
          rim = max(rim, abs(z - commEv(p - vec2(1.2, 0.0))));
          rim = max(rim, abs(z - commEv(p + vec2(0.0, 1.2))));
          rim = max(rim, abs(z - commEv(p - vec2(0.0, 1.2))));
          float stripes = smoothstep(0.25, 0.3, abs(fract((p.x + p.y) * 0.18) - 0.5));
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.85, 0.32, 0.07), (z * (0.09 + 0.09 * stripes) + smoothstep(0.05, 0.6, rim) * 0.45) * land);""")

# ---------- terrain vertex colour: drop procedural town discs
rep("""  for (const t of TOWNS) {
    const dt = Math.hypot(x - t.x, y - t.y);
    const f = smoothstep(t.r, t.r * 0.35, dt) * (0.45 + 0.55 * (vnoise(x * 28, y * 28) > 0.42 ? 1 : 0));
    out.lerp(n3 > 0.5 ? PAL.town : PAL.town2, f * 0.85);
  }
""", "")
rep(" town: 0xa89f92, town2: 0x857b6f,", "")

# ---------- town lights from the c. 1976 built-up estimate
start = s.index("const LIGHTS_U = {")
end = s.index("  const vert = `", start)
s = s[:start] + """const LIGHTS_U = { uLit: { value: new Float32Array(17) } };
/** Night lights sampled from the c. 1976 built-up estimate, tagged with their commune raster index. */
function buildTownLights() {
  const gd = CDATA.dens, n = gd.w * gd.h;
  const cum = new Float64Array(n);
  let acc = 0;
  for (let k = 0; k < n; k++) { const v = DENS[k * 2]; acc += v > 6 ? v : 0; cum[k] = acc; }
  const N = 900;
  const pos = new Float32Array(N * 3), town = new Float32Array(N), rr = new Float32Array(N * 4);
  for (let o = 0; o < N; o++) {
    const r = rnd() * acc;
    let lo = 0, hi = n - 1;
    while (lo < hi) { const m = (lo + hi) >> 1; if (cum[m] < r) lo = m + 1; else hi = m; }
    const i = lo % gd.w, j = Math.floor(lo / gd.w);
    const x = gd.x0 + (i + rnd()) * gd.cell, y = gd.y0 + (j + rnd()) * gd.cell;
    const w = toW(x, y, Math.max(2, heightAt(x, y)) + 6);
    pos.set([w.x, w.y, w.z], o * 3); town[o] = CIDX[lo]; rr.set([rnd(), rnd(), 0, 0], o * 4);
  }
""" + s[end:]
rep("    #define NT ${TOWNS.length}", "    #define NT 17")

# ---------- frame update: evacuation per commune
rep("""  TERRAIN_U.uEvac.value = evacMain(date);
  TERRAIN_U.uEvacVF.value = evacVF(date);""", """  CDATA.codes.forEach((c, k) => { TERRAIN_U.uCEv.value[k + 1] = evacC(c, date); });
  TERRAIN_U.uNow.value += ((batiNow ? 1 : 0) - TERRAIN_U.uNow.value) * Math.min(1, dt * 4);""")
rep("""  TOWNS.forEach((tw, i) => {
    const ev = tw.evac === 'main' ? evacMain(date) : tw.evac === 'vf' ? evacVF(date) : 0;
    LIGHTS_U.uLit.value[i] = night * (1 - ev * 0.92);
  });""", """  for (let k = 0; k < NCOMM; k++) LIGHTS_U.uLit.value[k] = night * (1 - (k ? evacC(CDATA.codes[k - 1], date) : 0) * 0.92);""")

# ---------- labels
rep("""function addLabel(text, xk, yk, cls, opts = {}) {
  const el = document.createElement('div');
  el.className = `lbl ${cls}`;
  el.innerHTML = `${text}<span class="tag">évacuée</span>`;""", """function addLabel(text, xk, yk, cls, opts = {}) {
  const el = document.createElement('div');
  el.className = `lbl ${cls}`;
  el.innerHTML = `<span class="nm">${text}</span><span class="tag">${opts.tag ?? 'évacuée'}</span>${opts.sub ? `<span class="pop">${opts.sub}</span>` : ''}`;""")
rep("""  townLabels = TOWNS.map(t => Object.assign(addLabel(t.n, t.x, t.y, 'town', { lift: 30, far: 360 }), { town: t }));""",
    """  const nf = new Intl.NumberFormat('fr-FR');
  townLabels = Object.entries(COMMUNES).map(([code, c]) => addLabel(c.n, c.x, c.y, 'town', {
    lift: 30, far: 380, code, comm: c, sub: `${nf.format(c.p74)} hab. (1974)`, tag: c.disputed ? 'évacuée ?' : 'évacuée' }));
  for (const sc of SECTIONS) townLabels.push(addLabel(sc.n, sc.x, sc.y, 'town section', { lift: 22, far: 170, code: sc.c }));
  // Inter-commune boundaries (IGN ADMIN EXPRESS), draped on the relief
  const bMat = new THREE.LineDashedMaterial({ color: 0xf4efe2, transparent: true, opacity: 0.42, dashSize: 1.6, gapSize: 1.0 });
  for (const b of CDATA.bounds) {
    const P = resample(b, 0.06).map(([x, y]) => toW(x, y, Math.max(3, heightAt(x, y)) + 5));
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(P), bMat);
    line.computeLineDistances();
    scene.add(line);
  }""")
rep("""    if (L.town) {
      const ev = L.town.evac === 'main' ? evacMain(date) : L.town.evac === 'vf' ? evacVF(date) : 0;
      L.el.classList.toggle('evac', ev > 0.5);
    }""", """    if (L.code && o > 0) {
      L.el.classList.toggle('evac', evacC(L.code, date) > 0.5);
      if (L.comm?.old) {
        const nm = date < dayMs(L.comm.renamed) ? L.comm.old : L.comm.n;
        if (L.nm !== nm) { L.el.firstChild.textContent = nm; L.nm = nm; }
      }
    }""")

# ---------- init order and toggle
rep("  await loadDEM();\n", "  await loadDEM();\n  await loadCommunes();\n")
rep("  const dlg = $('info');", """  $('btnBati').addEventListener('click', () => {
    batiNow = !batiNow;
    $('btnBati').setAttribute('aria-pressed', String(batiNow));
    $('btnBati').querySelector('span').textContent = batiNow ? 'Bâti : aujourd’hui' : 'Bâti : 1976';
  });
  const dlg = $('info');""")
rep("let townLabels = [];", "let townLabels = [];\nlet batiNow = false;")

# ---------- status panel
rep("txt.textContent = em < 0.99 ? 'Matouba, Papaye, Saint-Claude…' : '72 000 à 73 600 personnes';",
    "txt.textContent = em < 0.99 ? 'Matouba, Papaye, Saint-Claude…' : '7 communes · 72 000 à 73 600 personnes';")

# ---------- toast header for non-eruptive minor events
rep("$('toast').innerHTML = `<b>Émission mineure</b><br>${mi.toast}`;",
    "$('toast').innerHTML = `<b>${mi.head ?? 'Émission mineure'}</b><br>${mi.toast}`;")

# ---------- events
rep("""  { d: '1976-08-12', dwell: 10, cam: 'plume', evac: 'start',""",
    """  { d: '1976-06-04', minor: true, head: 'Communes', toast: '4 juin 1976 — Capesterre-de-Guadeloupe prend le nom de Capesterre-Belle-Eau.',
    src: 'INSEE, Code officiel géographique' },
  { d: '1976-08-12', dwell: 10, cam: 'plume', evac: 'start',""")
rep("""    text: 'Le préfet ordonne l’évacuation totale et obligatoire du sud de la Basse-Terre, préfecture comprise : 72 000 personnes selon le Smithsonian, 73 600 selon d’autres sources. Elles resteront éloignées environ trois mois et demi. Le contour de la zone est schématique.',
    src: `${SRC.SEAN} ; ${SRC.WIKI}` },""",
    """    text: 'Le préfet ordonne l’évacuation totale et obligatoire du sud de la Basse-Terre, préfecture comprise : sept communes, de Vieux-Habitants à Capesterre-Belle-Eau. 72 000 personnes selon le Smithsonian, 73 600 selon d’autres sources ; ces sept communes comptaient 72 265 habitants au recensement de 1974. Elles resteront éloignées environ trois mois et demi.',
    src: `${SRC.SEAN} ; ${SRC.WIKI} ; Mairie de Trois-Rivières ; Éd. de la Sorbonne ; INSEE 1974` },""")
rep("Une fracture radiale s’ouvre au nord-ouest du dôme. Le 17, 1 500 habitants de Vieux-Fort sont à leur tour évacués.',\n    src: `${SRC.SEAN} ; ${SRC.IPGP}`,",
    "Une fracture radiale s’ouvre au nord-ouest du dôme. Le 17, selon le Smithsonian, 1 500 habitants de Vieux-Fort sont à leur tour évacués (la commune en comptait 1 157 en 1974). La mairie de Trois-Rivières écrit au contraire que Vieux-Fort, abrité par les monts Caraïbes, a pu rester.',\n    src: `${SRC.SEAN} ; ${SRC.IPGP} ; Mairie de Trois-Rivières ; INSEE 1974`,")

# ---------- info dialog
rep("""      <li><b>Zone évacuée</b> : contour schématique couvrant Matouba, Saint-Claude, Basse-Terre, Gourbeyre et Vieux-Fort. L’inclusion de Gourbeyre est probable mais non vérifiée. Le statut de Baillif et de Trois-Rivières n’a pas été établi : ces communes sont laissées hors zone. Les flux de départ et de retour sur les routes sont symboliques.</li>""",
    """      <li><b>Zone évacuée</b> : représentée commune par commune, sur les limites communales. Les sept communes citées par la mairie de Trois-Rivières et les Éditions de la Sorbonne (Vieux-Habitants, Baillif, Basse-Terre, Saint-Claude, Gourbeyre, Trois-Rivières, Capesterre-Belle-Eau) sont colorées en entier, faute de contour plus fin : les hauteurs inhabitées et les écarts éventuellement maintenus ne sont pas distingués. Vieux-Fort est montrée évacuée le 17 août comme l’écrivent le Smithsonian et l’IPGP, avec la mention « évacuée ? » : d’autres sources disent qu’elle ne l’a pas été. Saint-Claude (Matouba, Papaye) est évacuée à partir du 12 août et rentre en dernier. Les flux de départ et de retour sur les routes sont symboliques.</li>
      <li><b>Communes de 1976</b> : limites IGN ADMIN EXPRESS actuelles. Aucune commune de la zone n’a été créée, fusionnée ou scindée depuis (Code officiel géographique INSEE) ; de petites rectifications de limites ne sont pas exclues. Seul changement : Capesterre-de-Guadeloupe devient Capesterre-Belle-Eau le 4 juin 1976, et l’étiquette change à cette date. Les populations affichées sont celles du recensement de 1974.</li>
      <li><b>Bâti de 1976 (estimation)</b> : calculé à partir des 91 494 bâtiments actuels de la BD TOPO® IGN et de leur date d’apparition (issue des fichiers fonciers). 11 035 sont datés d’avant 1977, 19 245 d’après ; 61 180 (67 %) ne sont pas datés. Ces derniers sont répartis selon la part de bâti ancien parmi les bâtiments datés du voisinage (rayon ≈ 400 m, puis 1,5 km). Résultat : environ 2,4 km² d’emprise bâtie vers 1976, contre 7,0 km² aujourd’hui. C’est un ordre de grandeur. Il est cohérent avec la photographie aérienne IGN des années 1950, mais ne la reproduit pas. Les bâtiments détruits depuis 1976 manquent forcément. Le pic de dates en 1976 dans les fichiers fonciers (3 150 bâtiments) laisse penser que cette année sert parfois de date par défaut. Le bouton « Bâti » montre l’emprise actuelle à titre de comparaison. Les lumières nocturnes suivent le bâti estimé de 1976.</li>""")
rep("""      <li>IGN — RGE ALTI® via la Géoplateforme""",
    """      <li>INSEE — recensements de 1967, 1974 et 1982 (populations légales historiques ; valeurs 1974 lues dans Wikipédia, Module:Données/&lt;commune&gt;/évolution population, source INSEE HIST_POP_COM, recoupées avec le fichier INSEE base-pop-historiques-1876-2023 pour 1982) ; Code officiel géographique, fichier des mouvements de communes</li>
      <li>IGN — ADMIN EXPRESS COG (limites et chefs-lieux de communes) et BD TOPO® (bâtiments, date d’apparition), Géoplateforme, consultés en novembre 2026, Licence Ouverte Etalab 2.0</li>
      <li>Ville de Trois-Rivières, « Risques naturels, le volcan de la Soufrière » : plus de 73 000 évacués « de Vieux-Habitants à Capesterre », Vieux-Fort autorisée à rester</li>
      <li>Éditions de la Sorbonne, <i>Ressources mondialisées</i>, chapitre « La Soufrière de Guadeloupe : patrimonialisations d’un géosymbole » : sept communes évacuées</li>
      <li>IGN — RGE ALTI® via la Géoplateforme""")
rep("""      <li>Contour officiel de la zone évacuée : non trouvé.</li>""",
    """      <li>Contour officiel de la zone évacuée, à l’échelle des quartiers : non trouvé. L’évacuation est représentée par commune entière.</li>
      <li>Carte du bâti en 1976 : aucune orthophotographie de 1965–1980 n’est disponible en ligne pour la Guadeloupe sur la Géoplateforme (seule la couverture des années 1950 l’est).</li>""")

# ---------- evacuation camera framing all seven communes
rep("  evac: { t: [-42, 3, 42], d: 165, az: -10, el: 52 },", "  evac: { t: [-4, 3, 36], d: 215, az: -8, el: 55 },")

open(HTML, "w", encoding="utf8").write(s)
print("ok", len(s))
