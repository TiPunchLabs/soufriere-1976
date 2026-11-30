"""3D page, "encre et soufre" pass: opens on the exact viewpoint of the homepage engraving, shows that engraving
while the terrain loads, and takes the project typefaces (Barlow Condensed, Barlow, Spectral).

argv: in.html out.html gravure.json
"""
import json, re, sys

SRC, OUT, META = sys.argv[1:4]
h = open(SRC, encoding="utf-8").read()
M = json.load(open(META))


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


# ---------------------------------------------------------------- typefaces
m = re.search(r'<link href="https://fonts.googleapis.com/css2\?[^"]*" rel="stylesheet">', h)
h = h[:m.start()] + ('<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Barlow:wght@400;500;600'
                     '&family=Spectral:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">') + h[m.end():]
h = h.replace("Anton, 'Arial Narrow', Impact, sans-serif", "'Barlow Condensed', 'Arial Narrow', sans-serif")
h = h.replace("'Titillium Web', system-ui, sans-serif", "Barlow, system-ui, sans-serif")
rep("  h1, #date, .dlg h2 { font-weight: 400 !important; letter-spacing: .01em; }",
    "  h1, #date, .dlg h2 { font-weight: 800 !important; letter-spacing: 0; }\n  h1 { text-transform: uppercase; }")
rep("  #capText { margin: 0; color: #d9dfdc; font-size: 13.5px; }",
    "  #capText { margin: 0; color: #e2e6e3; font: 400 15.5px/1.5 Spectral, Georgia, serif; }")
rep("    --sulfur: #e6c55a;", "    --sulfur: #efc530;")
rep("  cctx.font = '10px Inter, sans-serif';", "  cctx.font = '500 10px Barlow, sans-serif';")

# ---------------------------------------------------------------- loading screen: the homepage engraving, in place
rep("  #loading { position: fixed; inset: 0; display: grid; place-items: center; background: var(--bg); z-index: 10; transition: opacity .6s; }\n"
    "  #loading.done { opacity: 0; pointer-events: none; }\n"
    "  #loading p { color: var(--muted); letter-spacing: .08em; }",
    "  /* The engraving of the homepage stays in place while the terrain loads, then the scene replaces it in one cut */\n"
    "  #loading { position: fixed; inset: 0; background: #f3ecdc; z-index: 10; overflow: hidden; }\n"
    "  #loading.done { display: none; }\n"
    "  #loading img { position: absolute; max-width: none; }\n"
    "  #loading p { position: absolute; left: 0; right: 0; bottom: 34px; margin: 0; text-align: center; color: #14110f; font: 500 14px Barlow, sans-serif; letter-spacing: .04em; }\n"
    "  #arrive { position: fixed; left: 50%; bottom: 92px; transform: translateX(-50%); display: none; align-items: center; gap: 12px; padding: 8px 8px 8px 16px;\n"
    "    font-size: 13.5px; white-space: nowrap; z-index: 4; }\n"
    "  body.arrive #arrive { display: flex; }\n"
    "  #side, #caption, .views, #navHint { transition: opacity .5s; }\n"
    "  body.arrive #side, body.arrive #caption, body.arrive .views, body.arrive #navHint, body.arrive #toast { opacity: 0; pointer-events: none; }\n"
    "  @media (max-width: 760px) { #arrive { bottom: calc(118px + env(safe-area-inset-bottom)); font-size: 12.5px; white-space: normal; width: calc(100vw - 16px); } }")
rep('<div id="loading"><p>Chargement du relief IGN…</p></div>',
    '<div id="loading"><img id="loadArt" src="gravure.svg" alt=""><p>Chargement du relief IGN…</p></div>\n'
    '<div id="arrive" class="panel"><span>Même point de vue que sur la page d’accueil. Glissez pour explorer.</span>'
    '<button class="btn" id="btnChrono">Lancer la chronologie</button></div>\n'
    '<script>\n'
    '  // Same placement rule as the homepage: 1 unit of the drawing = 1/1000 of the tangent of the view angle\n'
    '  window.homeGeom = function (W, H) {\n'
    '    var wide = W / H > 1.2, u = Math.min(W / 0.34, H / 0.281);\n'
    '    return { u: u, cx: W * (wide ? 0.64 : 0.5), cy: H * (wide ? 0.64 : 0.62) };\n'
    '  };\n'
    '  (function () {\n'
    '    var g = homeGeom(innerWidth, innerHeight), s = g.u / 1000, im = document.getElementById("loadArt");\n'
    f'    im.style.width = ({M["viewBox"][2]} * s) + "px"; im.style.left = (g.cx + ({M["viewBox"][0]}) * s) + "px"; im.style.top = (g.cy + ({M["viewBox"][1]}) * s) + "px";\n'
    '  })();\n'
    '</script>')

# ---------------------------------------------------------------- home viewpoint
rep("function zoomBy(f) {", f"""// Viewpoint of the homepage engraving: on the sea off Basse-Terre, level camera aimed at the dome.
// The lens shift (view offset) puts the dome where the engraving shows it, so both pictures superimpose.
const HOME = {{ eye: [{M['eye'][0]}, {M['eye'][1]}, {M['eye'][2]}], look: {M['look_deg']:.6f}, dist: {M['summit_km']:.3f} }};
let homeView = false, homeEase = 0;
function applyHome(k) {{
  const W = window.innerWidth, H = window.innerHeight, g = homeGeom(W, H);
  camera.fov = lerp(45, THREE.MathUtils.radToDeg(2 * Math.atan(H / (2 * g.u))), k);
  if (k > 0.001) camera.setViewOffset(W, H, (W / 2 - g.cx) * k, (H / 2 - g.cy) * k, W, H); else camera.clearViewOffset();
  camera.updateProjectionMatrix();
  PX_U.uPx.value = (H * renderer.getPixelRatio()) / (2 * Math.tan(THREE.MathUtils.degToRad(camera.fov) / 2));
}}
function enterHome() {{
  homeView = true; homeEase = 0; fly = null;
  guided = false; $('btnCam').setAttribute('aria-pressed', 'false');
  if (playing) togglePlay();
  const a = THREE.MathUtils.degToRad(HOME.look), dx = Math.sin(a), dz = -Math.cos(a);
  camera.position.set(HOME.eye[0] * KM, HOME.eye[2] * VS, -HOME.eye[1] * KM);
  controls.target.set(camera.position.x + dx * HOME.dist * KM, camera.position.y, camera.position.z + dz * HOME.dist * KM);
  camera.lookAt(controls.target);
  applyHome(1);
  document.body.classList.add('arrive');
}}
/** The visitor takes over: the lens widens back to the normal view. */
function leaveHome() {{
  if (!homeView) return;
  homeView = false;
  document.body.classList.remove('arrive');
  if (REDUCED_MOTION) applyHome(0); else homeEase = 1;
  syncCamStateFromCamera();
}}
function zoomBy(f) {{
  leaveHome();""")
rep("function flyTo(t, d, az, el) {", "function flyTo(t, d, az, el) {\n  leaveHome();")
rep("function updateCamera(s, dt) {", """function updateCamera(s, dt) {
  if (homeView) return;
  if (homeEase > 0) { homeEase = Math.max(0, homeEase - dt / 0.9); applyHome(homeEase * homeEase * (3 - 2 * homeEase)); }""")
rep("""function togglePlay() {
  if (!playing && sNow >= TOTAL - 0.01) sNow = 0;""", """function togglePlay() {
  if (homeView && !playing) { leaveHome(); guided = true; $('btnCam').setAttribute('aria-pressed', 'true'); }
  if (!playing && sNow >= TOTAL - 0.01) sNow = 0;""")
rep("  controls.addEventListener('start', () => { fly = null; });", "  controls.addEventListener('start', () => { leaveHome(); fly = null; });\n  $('btnChrono').addEventListener('click', togglePlay);")
rep("    guided = !guided;\n    fly = null;", "    leaveHome();\n    guided = !guided;\n    fly = null;")
rep("  if (/^\\d{4}-\\d{2}-\\d{2}$/.test(q.get('d') || '')) sNow = (MAJORS.find(e => e.ms >= dayMs(q.get('d'))) || MAJORS[MAJORS.length - 1]).s0;",
    "  if (/^\\d{4}-\\d{2}-\\d{2}$/.test(q.get('d') || '')) sNow = (MAJORS.find(e => e.ms >= dayMs(q.get('d'))) || MAJORS[MAJORS.length - 1]).s0 + (parseFloat(q.get('o')) || 0);")
rep("  onResize();\n  document.getElementById('loading').classList.add('done');", """  onResize();
  if (q.get('view') === 'home') enterHome();
  // Capture mode for the methodology figures: ?bare=scene hides the interface, ?bare=raw also strips the scene to the measured relief
  if (q.has('bare')) {
    document.body.classList.remove('arrive');
    for (const el of document.querySelectorAll('.panel, #side, .title, #nav, #labels, #arrive')) el.style.display = 'none';
    if (q.get('bare') === 'raw') {
      const plain = new THREE.MeshStandardMaterial({ color: 0xd9d2c2, roughness: 1 });
      scene.traverse((o) => {
        if (o.isPoints || o.isLine || o.isSprite) o.visible = false;
        else if (o.isMesh && o.material.vertexColors) o.material = plain;
        else if (o.isMesh && o !== sea && o !== sky) o.visible = false;
      });
    }
  }
  document.getElementById('loading').classList.add('done');""")
rep("""function onResize() {""", """function onResize() {
  if (homeView) requestAnimationFrame(() => applyHome(1));""")

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
