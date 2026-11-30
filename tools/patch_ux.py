"""UX pass: side column layout, label decluttering, commune focus + detail card, view presets,
timeline tooltip with snapping, collapsible caption.

argv: in.html out.html
"""
import re, sys

SRC, OUT = sys.argv[1:3]
h = open(SRC, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


# ---------------------------------------------------------------- layout: one right-hand column
m = re.search(r'<aside id="popPanel".*?</aside>\n', h, re.S)
pop_html = m.group(0)
h = h[:m.start()] + h[m.end():]
pop_html = pop_html.replace('  <div id="popList"></div>', '  <div id="popDetail" hidden></div>\n  <div id="popList"></div>')
pop_html = pop_html.replace('<span class="c" style="background:#5fc3b0"></span>accueil (enquête)</div>',
                            '<span class="c" style="background:#5fc3b0"></span>accueil (enquête). Cliquez une commune pour la situer.</div>')
assert 'popDetail' in pop_html and 'Cliquez' in pop_html
rep('<aside id="dataPanel" class="panel" aria-label="Données mesurées">', '<div id="side">\n<aside id="dataPanel" class="panel" aria-label="Données mesurées">')
m = re.search(r'<aside id="dataPanel".*?</aside>\n', h, re.S)
h = h[:m.end()] + pop_html + "</div>\n" + h[m.end():]

rep("  #dataPanel { position: fixed; top: 16px; right: 16px; width: 290px; padding: 12px 14px 12px; }",
    """  #side { position: fixed; top: 16px; right: 16px; bottom: 92px; width: 290px; display: flex; flex-direction: column; gap: 10px; pointer-events: none; }
  #side > * { pointer-events: auto; }
  #dataPanel { flex: none; padding: 12px 14px 12px; }""")
rep("  #popPanel { position: fixed; right: 16px; top: 384px; bottom: 170px; width: 290px; padding: 10px 12px; display: flex; flex-direction: column; }",
    "  #popPanel { flex: 1; min-height: 0; padding: 10px 12px; display: flex; flex-direction: column; }")
rep("  #popList { overflow: auto; margin-top: 6px; padding-right: 4px; flex: 1; }",
    """  #popList { overflow: auto; margin-top: 6px; padding-right: 4px; flex: 1; scrollbar-width: thin; scrollbar-color: rgba(255,255,255,.28) transparent; }
  #popDetail { position: relative; margin-top: 8px; padding: 8px 10px; border: 1px solid rgba(230,197,90,.4); border-radius: 9px; background: rgba(230,197,90,.07); font-size: 11.5px; }
  #popDetail[hidden] { display: none; }
  #popDetail h3 { margin: 0 24px 2px 0; font-size: 13.5px; font-weight: 600; }
  #popDetail p { margin: 2px 0; color: #d9dfdc; }
  #popDetail .x { position: absolute; top: 4px; right: 4px; height: 24px; min-width: 24px; padding: 0; font-size: 11px; }
  #popDetail .bars { display: flex; align-items: flex-end; gap: 6px; margin: 8px 0 4px; }
  #popDetail .b { flex: 1; text-align: center; font-variant-numeric: tabular-nums; }
  #popDetail .b span { display: block; font-size: 9.5px; color: #f1f4f2; }
  #popDetail .b i { display: block; margin: 2px auto 2px; width: 70%; background: var(--sulfur); border-radius: 2px 2px 0 0; }
  #popDetail .b em { font-style: normal; font-size: 9.5px; color: var(--muted); }
  #popDetail .b.fut i { background: rgba(255,255,255,.25); }
  #popDetail .b.fut span { color: var(--muted); }
  #popDetail .dl { font-size: 10.5px; color: var(--muted); }""")
rep("  .pr { display: grid; grid-template-columns: 1fr auto 58px; align-items: center; gap: 6px; font-size: 11.5px; padding: 1px 0; }",
    """  .pr { display: grid; grid-template-columns: 1fr auto 58px; align-items: center; gap: 6px; font-size: 11.5px; padding: 2px 5px; margin: 0 -5px;
    border-radius: 6px; cursor: pointer; }
  .pr:hover { background: rgba(255,255,255,.08); }
  .pr.sel { background: rgba(230,197,90,.18); }
  .pr:focus-visible { outline: 2px solid var(--sulfur); outline-offset: 1px; }""")
rep("  #toast { position: fixed; right: 16px; bottom: 92px;", "  #toast { position: fixed; right: 322px; bottom: 92px;")
rep("    #dataPanel { top: auto; bottom: 92px; right: 16px; left: auto; width: 190px; padding: 8px 10px; }",
    "    #side { display: contents; }\n    #dataPanel { position: fixed; top: auto; bottom: 92px; right: 16px; left: auto; width: 190px; padding: 8px 10px; }")
rep("    #popPanel { left: 16px; right: 16px; top: 16px; bottom: 92px; width: auto; z-index: 5; background: var(--panel-solid); }",
    "    #popPanel { position: fixed; left: 16px; right: 16px; top: 16px; bottom: 92px; width: auto; z-index: 5; background: var(--panel-solid); }\n    .views { display: none; }")

# ---------------------------------------------------------------- views, tooltip, caption toggle (markup + css)
rep("</header>", """  <div class="views" role="group" aria-label="Points de vue">
    <button class="btn" data-view="dome">Le volcan</button>
    <button class="btn" data-view="evac">Sud Basse-Terre</button>
    <button class="btn" data-view="archipel">L’archipel</button>
  </div>
</header>""")
rep("  .subtitle { margin: 0; color: var(--muted); font-size: 13px; max-width: 380px; }",
    """  .subtitle { margin: 0; color: var(--muted); font-size: 13px; max-width: 380px; }
  .views { margin-top: 10px; display: inline-flex; gap: 6px; pointer-events: auto; }
  .views .btn { height: 30px; font-size: 12px; background: var(--panel); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); }
  .views .btn:hover { background: rgba(40, 52, 60, .85); }
  .lbl.town { cursor: pointer; }
  #tip { position: absolute; bottom: 38px; transform: translateX(-50%); padding: 4px 9px; font-size: 11.5px; white-space: nowrap;
    background: var(--panel-solid); border: 1px solid var(--line); border-radius: 7px; opacity: 0; pointer-events: none; transition: opacity .15s; }
  #tip.show { opacity: 1; }
  #tip b { color: var(--sulfur); font-weight: 600; }
  #capMin { margin-left: auto; height: 26px; min-width: 26px; padding: 0 6px; font-size: 12px; }
  #caption.min #capText, #caption.min #capSrc { display: none; }
  #caption.min #capTitle { margin-bottom: 0; }""")
rep('<div class="cap-date"><span id="date">–</span><span id="time"></span></div>',
    '<div class="cap-date"><span id="date">–</span><span id="time"></span><button class="btn" id="capMin" aria-expanded="true" aria-controls="capText" title="Réduire ou déployer le texte">▾</button></div>')
rep('    <div id="ticks"></div>', '    <div id="ticks"></div>\n    <div id="tip" role="tooltip"></div>')

# ---------------------------------------------------------------- camera fly-to
rep("let guided = true;", """let guided = true;
let fly = null;   // free-camera transition towards a preset or a commune
function flyTo(t, d, az, el) {
  if (guided) { guided = false; $('btnCam').setAttribute('aria-pressed', 'false'); }
  syncCamStateFromCamera();
  fly = { t: new THREE.Vector3(...t), d, az: az ?? camState.az, el };
}""")
rep("""  if (!guided) {
    controls.update();""", """  if (!guided && fly) {
    const k = REDUCED_MOTION ? 1 : 1 - Math.exp(-dt * 2.4);
    camState.t.lerp(fly.t, k);
    camState.d = lerp(camState.d, fly.d, k);
    camState.el = lerp(camState.el, fly.el, k);
    camState.az += (((fly.az - camState.az + 540) % 360) - 180) * k;
    camPos(camState, camera.position);
    controls.target.copy(camState.t);
    camera.lookAt(camState.t);
    if (camState.t.distanceTo(fly.t) < 0.4 && Math.abs(camState.d - fly.d) < 0.8) fly = null;
    return;
  }
  if (!guided) {
    controls.update();""")
rep("  controls.addEventListener('start', () => {", "  controls.addEventListener('start', () => { fly = null; });\n  controls.addEventListener('start', () => {")
rep("    guided = !guided;\n    if (guided) syncCamStateFromCamera();", "    guided = !guided;\n    fly = null;\n    if (guided) syncCamStateFromCamera();")

# ---------------------------------------------------------------- labels: priority, click, declutter
rep("""  const L = { el, pos: toW(xk, yk, Math.max(5, heightAt(xk, yk)) + (opts.lift ?? 25)), ...opts };""",
    """  const L = { el, pos: toW(xk, yk, Math.max(5, heightAt(xk, yk)) + (opts.lift ?? 25)), ...opts };
  L.prio = cls.includes('summit') ? 1000 : opts.comm ? 500 + opts.comm.p74 / 1000 : cls.includes('section') ? 300 : 200;
  if (opts.comm) el.addEventListener('click', () => selectCommune(opts.code));""")
rep("""    L.el.style.opacity = o.toFixed(2);
    if (o > 0) L.el.style.transform = `translate(${((_p.x + 1) / 2 * W).toFixed(1)}px, ${((1 - _p.y) / 2 * H - 6).toFixed(1)}px)`;""",
    """    L.o = o;
    if (o > 0) { L.sx = (_p.x + 1) / 2 * W; L.sy = (1 - _p.y) / 2 * H - 6; }""")
rep("""  }
}

function onResize() {""", """  }
  // Declutter: sizes are measured in one batch now and then; labels are placed by priority and
  // any label overlapping an already placed one is hidden.
  const all = ++lblTick % 15 === 1;
  for (const L of labels) if (L.o > 0 && (all || !L.w)) { L.w = L.el.offsetWidth; L.h = L.el.offsetHeight; }
  const rank = (L) => L.prio + (L.code === selected && L.comm ? 2000 : 0) + (L.comm && evacC(L.code, date) > 0.05 ? 100 : 0);
  const placed = [];
  for (const L of [...labels].sort((a, b) => rank(b) - rank(a))) {
    let o = L.o;
    if (o > 0.05 && L.w) {
      const x0 = L.sx - 3, y0 = L.sy - 1, x1 = L.sx + L.w + 3, y1 = L.sy + L.h + 1;
      if (placed.some(r => x0 < r[2] && x1 > r[0] && y0 < r[3] && y1 > r[1])) o = 0; else placed.push([x0, y0, x1, y1]);
    }
    L.el.style.opacity = o.toFixed(2);
    L.el.style.pointerEvents = o > 0.5 && L.comm ? 'auto' : 'none';
    if (L.o > 0) L.el.style.transform = `translate(${L.sx.toFixed(1)}px, ${L.sy.toFixed(1)}px)`;
  }
}
let lblTick = 0;

function onResize() {""")

# ---------------------------------------------------------------- commune selection + detail card
rep("""const popRows = [];
let popKey = '';""", """const popRows = [];
let popKey = '', selected = null;
/** Select a commune (from the list or from its map label): highlight, detail card, camera. */
function selectCommune(code) {
  const c = COMMUNES[code];
  selected = code; popKey = '';
  if ($('popPanel').hidden) { $('popPanel').hidden = false; $('btnPop').setAttribute('aria-pressed', 'true'); }
  for (const r of popRows) {
    r.row.classList.toggle('sel', r.code === code);
    if (r.code === code) r.row.scrollIntoView({ block: 'nearest' });
  }
  flyTo([c.x * KM, 0, -c.y * KM], c.g === 'sud' ? 115 : 190, undefined, 48);
}
function renderDetail(date) {
  const box = $('popDetail');
  if (!selected) { box.hidden = true; return; }
  const c = COMMUNES[selected], yr = new Date(date).getUTCFullYear() + new Date(date).getUTCMonth() / 12;
  const s = lastDated(c.st, date), ob = lastDated(c.obs, date);
  let status;
  if (c.g === 'sud') status = s ? `Depuis le ${fmtShort(s[0])} 1976 : ${s[2]}.` : 'Vie normale : aucune mesure d’évacuation à cette date.';
  else if (c.host >= 5) status = `Commune d’accueil pendant l’évacuation : ${fmt.format(c.host)} des 372 ménages de l’enquête de Vanssay y sont hébergés (échantillon non représentatif).`;
  else status = 'Hors de la zone évacuée ; pas d’accueil relevé dans l’enquête de Vanssay.';
  if (ob) status += ` Le ${fmtShort(ob[0])} : ${ob[1]}.`;
  const mx = Math.max(...c.cs);
  const pct = (a, b) => { const v = (b / a - 1) * 100; return `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(1).replace('.', ',')} %`; };
  const name = c.old && date < dayMs(c.renamed) ? c.old : c.n;
  box.innerHTML = `<button class="btn x" aria-label="Fermer la fiche">✕</button><h3>${name}</h3><p>${status}</p>
    <div class="bars">${c.cs.map((v, i) => `<div class="b${CENSUS_Y[i] > yr ? ' fut' : ''}"><span>${fmt.format(v)}</span><i style="height:${Math.round(v / mx * 34)}px"></i><em>${CENSUS_Y[i]}</em></div>`).join('')}</div>
    <p class="dl">Recensements INSEE. 1967 → 1974 : ${pct(c.cs[1], c.cs[2])} · 1974 → 1982 : ${pct(c.cs[2], c.cs[3])} (connu après coup, en gris).</p>`;
  box.hidden = false;
}""")
rep("""      row.className = 'pr';""", """      row.className = 'pr';
      row.tabIndex = 0; row.setAttribute('role', 'button');
      row.addEventListener('click', () => selectCommune(code));
      row.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); selectCommune(code); } });""")
rep("""function buildPopPanel() {
  const list = $('popList');""", """function buildPopPanel() {
  const list = $('popList');
  $('popDetail').addEventListener('click', (ev) => {
    if (!ev.target.closest('.x')) return;
    selected = null; popKey = '';
    for (const r of popRows) r.row.classList.remove('sel');
  });""")
rep("""  $('popHead').innerHTML = line;""", """  $('popHead').innerHTML = line;
  renderDetail(date);""")

# ---------------------------------------------------------------- UI wiring
rep("""  scrub.addEventListener('change', () => { scrubbing = false; });""", """  // Releasing the cursor next to an event tick snaps to that event
  const nearMajor = (s) => {
    let best = null;
    for (const e of MAJORS) if (Math.abs(e.s0 - s) < TOTAL * 0.012 && (!best || Math.abs(e.s0 - s) < Math.abs(best.s0 - s))) best = e;
    return best;
  };
  scrub.addEventListener('change', () => {
    const e = nearMajor(sNow);
    if (e) sNow = e.s0 + 0.05;
    scrubbing = false;
  });
  const tip = $('tip'), track = scrub.parentElement;
  track.addEventListener('pointermove', (ev) => {
    const r = scrub.getBoundingClientRect();
    const f = clamp((ev.clientX - r.left) / r.width, 0, 1), e = nearMajor(f * TOTAL);
    tip.innerHTML = e ? `<b>${fmtDate(e.ms)}</b> · ${e.title.split(' : ').slice(1).join(' : ') || e.title}` : fmtDate(dateAt(f * TOTAL));
    tip.style.left = `${clamp(f * r.width, 90, r.width - 90)}px`;
    tip.classList.add('show');
  });
  track.addEventListener('pointerleave', () => tip.classList.remove('show'));
  document.querySelectorAll('.views .btn').forEach(b => b.addEventListener('click', () => {
    const p = CAMS[b.dataset.view];
    flyTo(p.t, p.d, p.az, p.el);
  }));
  $('capMin').addEventListener('click', () => {
    const min = $('caption').classList.toggle('min');
    $('capMin').textContent = min ? '▸' : '▾';
    $('capMin').setAttribute('aria-expanded', String(!min));
  });""")

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
