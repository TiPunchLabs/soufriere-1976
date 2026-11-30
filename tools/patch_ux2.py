"""Second UX pass: map navigation (pan / zoom / rotate), mobile layout, sea shader, panel fixes.

argv: in.html (already patched by patch_ux.py) out.html
"""
import re, sys

SRC, OUT = sys.argv[1:3]
h = open(SRC, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


# ================================================================ sea
rep("""const sea = new THREE.Mesh(new THREE.PlaneGeometry(3600, 3600).rotateX(-Math.PI / 2),
  new THREE.MeshStandardMaterial({ color: 0x135a72, roughness: 0.18, metalness: 0.05, transparent: true, opacity: 0.86 }));""",
    """// Sea: colour by (synthetic) depth, wind ripples, sky reflection, sun glint and a foam fringe at the shore.
const SEA_U = { uT: { value: 0 }, uBathW: { value: null }, uBathR: { value: null },
  uGW: { value: new THREE.Vector4() }, uGR: { value: new THREE.Vector4() } };   // x0, z of north edge, width, height (world)
const sea = new THREE.Mesh(new THREE.PlaneGeometry(6000, 6000).rotateX(-Math.PI / 2), new THREE.ShaderMaterial({
  uniforms: { ...SEA_U, ...FOG_U, ...LIGHT_U, uHor: SKY_U.uHor, uTop: SKY_U.uTop, uSunDir: SKY_U.uSunDir, uSunCol: SKY_U.uSunCol, uDay: SKY_U.uDay },
  vertexShader: `
    uniform float uFogD;
    varying vec3 vWPos; varying float vFog;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWPos = wp.xyz;
      vec4 mv = viewMatrix * wp;
      gl_Position = projectionMatrix * mv;
      ${fogVert}
    }`,
  fragmentShader: `
    uniform sampler2D uBathW, uBathR;
    uniform vec4 uGW, uGR;
    uniform vec3 uLight, uAmb, uHor, uTop, uSunDir, uSunCol, uFogC;
    uniform float uT, uDay;
    varying vec3 vWPos; varying float vFog;
    float hsh(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float nz(vec2 p) { vec2 i = floor(p), f = fract(p); vec2 u = f * f * (3.0 - 2.0 * f);
      return mix(mix(hsh(i), hsh(i + vec2(1, 0)), u.x), mix(hsh(i + vec2(0, 1)), hsh(i + vec2(1, 1)), u.x), u.y); }
    // Trade-wind ripples: two layers drifting west
    float wave(vec2 p) { return nz(p * 0.55 + vec2(uT * 0.22, uT * 0.05)) * 0.6 + nz(p * 1.7 + vec2(uT * 0.45, -uT * 0.12)) * 0.4; }
    // Depth in metres from the embedded grids (sqrt-encoded, 0 = land); open ocean outside them
    float depthM(vec2 p) {
      vec2 uw = (p - uGW.xy) / uGW.zw, ur = (p - uGR.xy) / uGR.zw;
      float d = 1.0;
      if (uw.x > 0.0 && uw.x < 1.0 && uw.y > 0.0 && uw.y < 1.0) {
        d = texture2D(uBathW, uw).r;
        float e = min(min(uw.x, 1.0 - uw.x), min(uw.y, 1.0 - uw.y));
        d = mix(1.0, d, smoothstep(0.0, 0.03, e));
      }
      if (ur.x > 0.02 && ur.x < 0.98 && ur.y > 0.02 && ur.y < 0.98) d = texture2D(uBathR, ur).r;
      return d * d * 420.0;
    }
    void main() {
      vec2 p = vWPos.xz;
      vec3 V = normalize(cameraPosition - vWPos);
      float dist = length(cameraPosition - vWPos);
      float dm = depthM(p);
      vec3 col = mix(vec3(0.17, 0.60, 0.58), vec3(0.045, 0.34, 0.47), smoothstep(0.0, 45.0, dm));
      col = mix(col, vec3(0.018, 0.15, 0.29), smoothstep(30.0, 320.0, dm));
      // Ripples fade with distance so the far sea stays calm instead of shimmering
      float amp = 0.55 / (1.0 + dist * 0.012);
      float w0 = wave(p), e = 0.35;
      vec3 n = normalize(vec3((w0 - wave(p + vec2(e, 0.0))) * amp, 1.0, (w0 - wave(p + vec2(0.0, e))) * amp));
      col *= uAmb * 1.25 + uLight * (0.75 + 0.5 * max(dot(n, normalize(uSunDir + vec3(0.0, 0.25, 0.0))), 0.0));
      vec3 R = reflect(-V, n);
      vec3 skyR = mix(uHor, uTop, pow(clamp(R.y, 0.0, 1.0), 0.5));
      float fres = 0.04 + 0.5 * pow(1.0 - max(dot(n, V), 0.0), 4.0);
      col = mix(col, skyR * (0.35 + 0.65 * uDay), fres);
      col += uSunCol * pow(max(dot(R, uSunDir), 0.0), 260.0) * 1.3 * uDay;
      float foam = smoothstep(3.0, 0.2, dm) * (0.45 + 0.55 * nz(p * 2.6 + vec2(uT * 0.5, uT * 0.3)));
      col = mix(col, vec3(0.92, 0.96, 0.95) * (uAmb + uLight), foam * 0.6);
      gl_FragColor = vec4(mix(col, uFogC, vFog), 1.0);
      ${fragTail}
    }`,
}));
/** Depth textures for the sea shader, from the same grids as the relief. */
function buildSeaTextures() {
  const mk = (G, U, V) => {
    const a = new Uint8Array(G.w * G.h);
    for (let k = 0; k < a.length; k++) a[k] = Math.round(Math.sqrt(clamp(-G.data[k], 0, 420) / 420) * 255);
    const t = new THREE.DataTexture(a, G.w, G.h, THREE.RedFormat, THREE.UnsignedByteType);
    t.unpackAlignment = 1; t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true;
    U.value = t;
    V.value.set(G.x0 * KM, -G.yTop * KM, (G.x1 - G.x0) * KM, (G.yTop - G.yBot) * KM);
  };
  mk(WIDE, SEA_U.uBathW, SEA_U.uGW);
  mk(REG, SEA_U.uBathR, SEA_U.uGR);
}""")
rep("  sea.material.opacity = lerp(0.86, 0.985, smoothstep(250, 700, camera.position.distanceTo(controls.target)));\n", "")
rep("  sea.material.color.setRGB(lerp(0.01, 0.075, day), lerp(0.02, 0.32, day), lerp(0.04, 0.42, day));\n", "")
rep("  await loadDEM();\n", "  await loadDEM();\n  buildSeaTextures();\n")
rep("  FUM_U.uT.value = t;", "  FUM_U.uT.value = t;\n  SEA_U.uT.value = t;")
rep("      <li><b>Archipel</b> :", "      <li><b>Mer</b> : sa couleur suit une profondeur fictive, qui augmente simplement avec la distance à la côte. Les vrais hauts-fonds, comme les lagons du Grand et du Petit Cul-de-Sac Marin, ne sont donc pas rendus. Vagues, écume et reflets sont décoratifs.</li>\n      <li><b>Archipel</b> :")

# ================================================================ navigation
rep("controls.maxDistance = 1150;", """controls.maxDistance = 2400;
controls.screenSpacePanning = false;   // dragging slides over the map instead of lifting the view
controls.zoomToCursor = true;
controls.panSpeed = 1.2;
// Map-style by default: drag = move, right button / two fingers = rotate. The toggle swaps both.
let navMode = 'pan';
function setNavMode(m) {
  navMode = m;
  const pan = m === 'pan';
  controls.mouseButtons = { LEFT: pan ? THREE.MOUSE.PAN : THREE.MOUSE.ROTATE, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: pan ? THREE.MOUSE.ROTATE : THREE.MOUSE.PAN };
  controls.touches = { ONE: pan ? THREE.TOUCH.PAN : THREE.TOUCH.ROTATE, TWO: pan ? THREE.TOUCH.DOLLY_ROTATE : THREE.TOUCH.DOLLY_PAN };
}
setNavMode('pan');
const MOBILE = window.matchMedia('(max-width: 760px)').matches;
/** Portrait screens see a narrower slice: pull the guided camera back so presets still fit. */
const camFit = () => Math.max(1, 0.95 / camera.aspect);
/** Preset adapted to the screen: portrait override when one exists, otherwise a wider distance. */
const camP = (p) => (camera.aspect < 0.8 && p.pt ? { ...p, ...p.pt } : { ...p, d: p.d * camFit() });""")
rep("  archipel: { t: [215, 0, -95], d: 820, az: 38, el: 52 },", "  archipel: { t: [215, 0, -95], d: 820, az: 38, el: 52, pt: { t: [120, 0, -20], d: 1250, az: -52, el: 56 } },")
rep("  const p = CAMS[e.cam || 'overview'];", "  const p = camP(CAMS[e.cam || 'overview']);")
rep("  const p = CAMS[currentMajor(sNow).cam || 'overview'];", "  const p = camP(CAMS[currentMajor(sNow).cam || 'overview']);")
rep("    const p = CAMS[b.dataset.view];", "    const p = camP(CAMS[b.dataset.view]);")
rep("renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));",
    "renderer.setPixelRatio(Math.min(window.devicePixelRatio, window.innerWidth <= 760 ? 1.5 : 2));")
rep("""  if (!guided) {
    controls.update();""", """  if (!guided) {
    // Keep the pivot over the archipelago so the map cannot be lost
    const tg = controls.target, tx = clamp(tg.x, -230, 770), tz = clamp(tg.z, -570, 290);
    camera.position.x += tx - tg.x; camera.position.z += tz - tg.z; tg.x = tx; tg.z = tz; tg.y = clamp(tg.y, 0, 16);
    controls.update();""")
rep("  flyTo([c.x * KM, 0, -c.y * KM], c.g === 'sud' ? 115 : 190, undefined, 48);",
    "  flyTo([c.x * KM, 0, -c.y * KM], (c.g === 'sud' ? 115 : 190) * Math.min(camFit(), 1.5), undefined, 48);")
rep("far: c.g === 'sud' ? 1500 : 1700,", "far: 4200,")
rep("""<section id="caption" class="panel" aria-live="polite">""", """<div id="nav" role="group" aria-label="Navigation sur la carte">
  <button class="btn" id="navIn" aria-label="Zoomer" title="Zoomer (molette ou pincement)">+</button>
  <button class="btn" id="navOut" aria-label="Dézoomer" title="Dézoomer">−</button>
  <button class="btn" id="navMode" aria-pressed="false" title="Glisser déplace la carte. Activez pour que glisser fasse tourner la vue."><svg viewBox="0 0 24 24"><path d="M12 5V2L7 6l5 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg></button>
</div>
<div id="navHint" class="panel">Glisser : déplacer · clic droit ou ⟳ : tourner · molette : zoomer</div>
<section id="caption" class="panel" aria-live="polite">""")
rep("  #tip { position: absolute;", """  #nav { position: fixed; top: 16px; right: 322px; display: flex; flex-direction: column; gap: 6px; }
  #nav .btn { background: var(--panel); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); font-size: 18px; padding: 0; }
  #nav .btn:hover { background: rgba(40, 52, 60, .85); }
  #navHint { position: fixed; top: 20px; right: 368px; padding: 5px 10px; font-size: 11.5px; color: #d9dfdc; pointer-events: none; transition: opacity .5s; }
  #navHint.off { opacity: 0; }
  #btnSpeed { display: none; font-variant-numeric: tabular-nums; }
  #popPanel { position: relative; }
  #popClose { position: absolute; top: 6px; right: 6px; height: 24px; min-width: 24px; padding: 0; font-size: 11px; }
  #tip { position: absolute;""")
rep("""  $('capMin').addEventListener('click', () => {""", """  $('navIn').addEventListener('click', () => zoomBy(0.6));
  $('navOut').addEventListener('click', () => zoomBy(1 / 0.6));
  $('navMode').addEventListener('click', () => {
    setNavMode(navMode === 'pan' ? 'rot' : 'pan');
    $('navMode').setAttribute('aria-pressed', String(navMode === 'rot'));
    $('navMode').title = navMode === 'rot' ? 'Glisser fait tourner la vue. Désactivez pour déplacer la carte.' : 'Glisser déplace la carte. Activez pour que glisser fasse tourner la vue.';
  });
  const hideHint = () => $('navHint').classList.add('off');
  controls.addEventListener('start', hideHint);
  setTimeout(hideHint, 9000);
  if (MOBILE) $('navHint').textContent = 'Un doigt : déplacer · deux doigts : zoomer et tourner';
  $('btnSpeed').addEventListener('click', () => {
    const order = [1, 2, 4, 0.5];
    speed = order[(order.indexOf(speed) + 1) % order.length];
    $('btnSpeed').textContent = speed === 0.5 ? '½×' : `${speed}×`;
    document.querySelectorAll('.speed button').forEach(x => x.setAttribute('aria-pressed', String(parseFloat(x.dataset.speed) === speed)));
  });
  $('popClose').addEventListener('click', () => { $('popPanel').hidden = true; $('btnPop').setAttribute('aria-pressed', 'false'); });
  if (MOBILE) { $('caption').classList.add('min'); $('capMin').textContent = '▸'; $('capMin').setAttribute('aria-expanded', 'false'); }
  $('capMin').addEventListener('click', () => {""")
rep("function flyTo(t, d, az, el) {", """function zoomBy(f) {
  if (guided) { guided = false; $('btnCam').setAttribute('aria-pressed', 'false'); }
  syncCamStateFromCamera();
  fly = { t: camState.t.clone(), d: clamp((fly ? fly.d : camState.d) * f, 6, 2400), az: camState.az, el: camState.el };
}
function flyTo(t, d, az, el) {""")
rep("""  <div class="speed" role="group" aria-label="Vitesse">""", """  <button class="btn" id="btnSpeed" aria-label="Vitesse de lecture" title="Vitesse de lecture">1×</button>
  <div class="speed" role="group" aria-label="Vitesse">""")
rep("""    speed = parseFloat(b.dataset.speed);""", """    speed = parseFloat(b.dataset.speed);
    $('btnSpeed').textContent = speed === 0.5 ? '½×' : `${speed}×`;""")

# ================================================================ population panel fixes
rep('<aside id="popPanel" class="panel" aria-label="Habitants par commune">',
    '<aside id="popPanel" class="panel" aria-label="Habitants par commune">\n  <button class="btn" id="popClose" aria-label="Fermer le panneau des habitants">✕</button>')
m = re.search(r'  <div class="plg">.*?</div>\n', h, re.S)
h = h[:m.start()] + ('  <div class="plg" title="Chiffre : dernier recensement connu à la date affichée (1974). Courbe : recensements de 1961 à 1990 ; '
                     'la partie après le trait n’était pas encore connue."><span class="c" style="background:var(--evac)"></span>évacuée '
                     '<span class="c" style="background:#f0b27a;margin-left:6px"></span>retour partiel '
                     '<span class="c" style="background:#5fc3b0;margin-left:6px"></span>accueil (enquête)<br>Courbe : recensements 1961–1990, trait = date affichée. '
                     'Cliquez une commune pour la situer.</div>\n') + h[m.end():]
rep("  .plg { font-size: 10px; color: var(--muted); margin-top: 6px; }",
    "  .plg { font-size: 10px; color: var(--muted); margin-top: 6px; flex: none; }\n  .plg .c { display: inline-block; width: 7px; height: 7px; border-radius: 50%; margin-right: 4px; }")
rep("  #popList { overflow: auto; margin-top: 6px; padding-right: 4px; flex: 1;", "  #popList { overflow: hidden auto; margin-top: 6px; padding: 0 6px 0 5px; flex: 1; min-height: 84px;")
rep("  #popDetail { position: relative; margin-top: 8px;", "  #popDetail { flex: none; position: relative; margin-top: 8px;")
rep("  #popHead { font-size: 11.5px; color: #d9dfdc; }", "  #popHead { font-size: 11.5px; color: #d9dfdc; margin-right: 22px; flex: none; }\n  #popPanel:has(#popDetail:not([hidden])) #popHead { display: none; }")

# ================================================================ mobile layout
m = re.search(r"  @media \(max-width: 760px\) \{.*?\n  \}\n</style>", h, re.S)
h = h[:m.start()] + """  @media (max-width: 760px) {
    .title { top: 10px; left: 12px; max-width: calc(100vw - 168px); }
    .kicker { font-size: 9.5px; }
    h1 { font-size: 21px; }
    .subtitle { display: none; }
    .views { position: fixed; top: 138px; left: 12px; margin: 0; }
    .views .btn { height: 28px; font-size: 11px; padding: 0 8px; }
    #side { display: contents; }
    #dataPanel { position: fixed; top: 10px; right: 10px; width: 138px; padding: 6px 8px; }
    #chart { height: 38px; }
    .stats, .status .note, #dataPanel h2 { display: none; }
    .status { margin-top: 4px; padding-top: 4px; font-size: 10.5px; line-height: 1.3; }
    .status .pill { font-size: 10px; padding: 1px 6px; }
    #nav { top: 180px; right: 10px; }
    #navIn, #navOut { display: none; }
    #navHint { top: auto; right: auto; left: 8px; bottom: calc(172px + env(safe-area-inset-bottom)); font-size: 11px; }
    #caption { left: 8px; right: 8px; width: auto; bottom: calc(110px + env(safe-area-inset-bottom)); padding: 8px 12px 10px; }
    #capTitle { font-size: 14px; margin: 2px 0 4px; }
    #capText { font-size: 12.5px; max-height: 30vh; overflow: auto; }
    #capSrc { font-size: 10px; }
    #date { font-size: 18px; }
    #time { font-size: 11.5px; }
    .controls { left: 8px; right: 8px; bottom: calc(8px + env(safe-area-inset-bottom)); height: auto; flex-wrap: wrap; justify-content: space-between;
      gap: 6px; padding: 6px 8px 8px; }
    .controls .track { order: -1; flex: 1 0 100%; height: 30px; }
    .controls .btn { height: 34px; min-width: 34px; padding: 0 7px; }
    .speed { display: none; }
    #btnSpeed { display: inline-flex; }
    #btnCam span, #btnInfo span, #btnBati span, #btnPop span { display: none; }
    #popPanel { position: fixed; left: 8px; right: 8px; top: 8px; bottom: calc(110px + env(safe-area-inset-bottom)); width: auto; z-index: 5; background: var(--panel-solid); }
    #toast { display: none; }
    #tip { display: none; }
    .lbl { font-size: 11px; }
    .lbl .pop { font-size: 9.5px; }
    .lbl .st { max-width: 170px; }
    .dlg { padding: 16px 16px 20px; }
  }
  @media (max-height: 520px) and (min-width: 761px) {
    #caption { width: min(420px, 46vw); padding: 8px 12px; }
    #capText { max-height: 22vh; overflow: auto; font-size: 12px; }
    #dataPanel .stats, #dataPanel .note { display: none; }
  }
</style>""" + h[m.end():]
rep("max-height: calc(100vh - 64px);", "max-height: calc(100vh - 64px); max-height: calc(100dvh - 64px);")
rep("max-height: calc(100vh - 66px); }", "max-height: calc(100vh - 66px); max-height: calc(100dvh - 66px); }")
rep('<meta name="viewport" content="width=device-width,initial-scale=1">', '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">')

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
