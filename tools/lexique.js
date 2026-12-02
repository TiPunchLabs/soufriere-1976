/* Lexique: marks the first occurrence of each glossary term per reading cell and opens a short definition.
   Source of this file: tools/lexique.js, embedded by tools/glossary.py. Data: <script id="glossary">. */
(function () {
  'use strict';
  const BLOCKS = 'P,H1,H2,H3,H4,LI,UL,OL,DIV,SECTION,ASIDE,NAV,HEADER,DIALOG,FIGURE,FIGCAPTION,DL,DT,DD,ARTICLE,MAIN,FOOTER'.split(',');
  const SKIP_TEXT = 'a, button, script, style, svg, [data-notr], .lx-pop, #lexique, #lex';
  let G = null, RX = null, ALTS = [], LANG = 'fr', ENTRY = {}, pop = null, anchor = null, opener = null;

  function load() {
    if (G) return;
    G = JSON.parse(document.getElementById('glossary').textContent);
    LANG = G.lang.includes(document.documentElement.lang) ? document.documentElement.lang : 'fr';
    for (const e of G.entries) {
      ENTRY[e.id] = e;
      if (!e.mark) continue;
      for (const f of e[LANG].forms) ALTS.push({ id: e.id, f, cs: /^[A-Z]/.test(f) });
    }
    ALTS.sort((a, b) => b.f.length - a.f.length);
    RX = new RegExp('(?<![\\p{L}\\p{N}])(?:' + ALTS.map(a => '(' + a.f + ')').join('|') + ')(?![\\p{L}\\p{N}])', 'giu');
    const st = document.createElement('style');
    st.textContent = CSS;
    document.head.appendChild(st);
  }
  const ui = (k) => G.ui[LANG][k];

  /** Matches in a string: [{i, n, id}], first occurrence per entry not yet in `seen`. */
  function find(text, seen) {
    const out = [];
    RX.lastIndex = 0;
    let m;
    while ((m = RX.exec(text))) {
      const k = m.slice(1).findIndex(x => x !== undefined), a = ALTS[k];
      if (a.cs && !new RegExp('^(?:' + a.f + ')$', 'u').test(m[0])) continue;
      if (seen.has(a.id)) continue;
      seen.add(a.id);
      out.push({ i: m.index, n: m[0].length, id: a.id });
    }
    return out;
  }
  function markNode(id, text) {
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'lx'; b.dataset.lx = id; b.textContent = text;
    b.setAttribute('aria-haspopup', 'dialog'); b.setAttribute('aria-expanded', 'false');
    return b;
  }
  /** Build a fragment for plain text with marks; `seen` carries the per-cell rule across calls. */
  function fragment(text, seen) {
    const fr = document.createDocumentFragment();
    let p = 0;
    for (const h of find(text, seen)) {
      if (h.i > p) fr.appendChild(document.createTextNode(text.slice(p, h.i)));
      fr.appendChild(markNode(h.id, text.slice(h.i, h.i + h.n)));
      p = h.i + h.n;
    }
    if (p < text.length) fr.appendChild(document.createTextNode(text.slice(p)));
    return fr;
  }
  /** Replace an element's content by `text`, marked, in a single DOM write. */
  function setText(el, text) {
    load();
    if (anchor && el.contains(anchor)) close(false);
    el.replaceChildren(fragment(text, new Set()));
  }
  /** Mark one cell in place: text nodes outside links, buttons and quotations. */
  function markCell(cell) {
    const seen = new Set(), nodes = [];
    const w = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT);
    for (let n = w.nextNode(); n; n = w.nextNode()) if (!n.parentElement.closest(SKIP_TEXT)) nodes.push(n);
    for (const n of nodes) {
      const hits = find(n.nodeValue, seen);
      if (!hits.length) continue;
      const fr = document.createDocumentFragment(), t = n.nodeValue;
      let p = 0;
      for (const h of hits) {
        if (h.i > p) fr.appendChild(document.createTextNode(t.slice(p, h.i)));
        fr.appendChild(markNode(h.id, t.slice(h.i, h.i + h.n)));
        p = h.i + h.n;
      }
      if (p < t.length) fr.appendChild(document.createTextNode(t.slice(p)));
      n.replaceWith(fr);
    }
  }
  const isLeaf = (el) => ![...el.children].some(c => BLOCKS.includes(c.tagName));
  /** Mark every leaf reading cell under `root` that is not excluded. */
  function mark(root, exclude) {
    load();
    if (anchor && (root.contains(anchor) || !anchor.isConnected)) close(false);   // the cell was just rewritten
    const cells = [root, ...root.querySelectorAll(BLOCKS.join(','))].filter(el => BLOCKS.includes(el.tagName) && isLeaf(el));
    for (const c of cells) if (!c.closest(SKIP_TEXT) && !(exclude && c.closest(exclude))) markCell(c);
  }

  /* ---------- Definition popover ---------- */
  function build() {
    pop = document.createElement('div');
    pop.className = 'lx-pop'; pop.hidden = true; pop.tabIndex = -1;
    pop.setAttribute('role', 'dialog'); pop.setAttribute('data-notr', '');
    pop.innerHTML = '<button type="button" class="lx-x"></button><p class="lx-h" id="lxPopH"></p><p class="lx-d"></p><a class="lx-more" href="#"></a>';
    pop.setAttribute('aria-labelledby', 'lxPopH');
    pop.querySelector('.lx-x').addEventListener('click', () => close(true));
    pop.querySelector('.lx-more').addEventListener('click', (ev) => {
      const id = anchor && anchor.dataset.lx, back = anchor;
      if (!id) return;
      if (document.getElementById('lex')) { ev.preventDefault(); close(false); openDialog(id, back); }
      else close(false);
    });
    pop.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') { ev.preventDefault(); ev.stopPropagation(); close(true); } });
    pop.addEventListener('focusout', (ev) => { if (ev.relatedTarget && !pop.contains(ev.relatedTarget) && ev.relatedTarget !== anchor) close(false); });
  }
  function place() {
    if (!anchor || pop.hidden) return;
    if (!anchor.isConnected) { close(false); return; }
    const r = anchor.getBoundingClientRect(), W = innerWidth, H = innerHeight;
    const w = Math.min(320, W - 24);
    pop.style.width = w + 'px';
    pop.style.left = Math.max(12, Math.min(r.left, W - w - 12)) + 'px';
    const h = pop.offsetHeight, below = r.bottom + 8 + h <= H - 8;
    pop.style.top = (below ? r.bottom + 8 : Math.max(8, r.top - 8 - h)) + 'px';
  }
  function open(btn) {
    if (!pop) build();
    if (anchor === btn && !pop.hidden) { close(true); return; }
    if (anchor) close(false);
    const e = ENTRY[btn.dataset.lx];
    anchor = btn;
    (btn.closest('dialog') || document.body).appendChild(pop);   // inside an open modal dialog, or the page
    pop.querySelector('.lx-x').setAttribute('aria-label', ui('close'));
    pop.querySelector('.lx-x').textContent = '✕';
    pop.querySelector('.lx-h').textContent = e[LANG].term;
    pop.querySelector('.lx-d').textContent = e[LANG].def;
    const more = pop.querySelector('.lx-more');
    more.textContent = ui('more');
    more.href = '#lx-' + e.id;
    pop.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    place();
    pop.focus();
  }
  function close(refocus) {
    if (!pop || pop.hidden) return;
    pop.hidden = true;
    const a = anchor;
    anchor = null;
    if (a) { a.setAttribute('aria-expanded', 'false'); if (refocus && a.isConnected) a.focus(); }
  }

  /* ---------- 3D page: Lexique dialog built from the data ---------- */
  function fillDialog(dlg) {
    if (dlg.dataset.built) return;
    dlg.dataset.built = '1';
    const box = dlg.querySelector('.dlg');
    const h = document.createElement('h2'); h.id = 'lexH'; h.textContent = ui('title');
    const intro = document.createElement('p'); intro.textContent = ui('intro');
    box.append(h, intro);
    for (const g of Object.keys(G.groups)) {
      const list = G.entries.filter(e => e.group === g);
      if (!list.length) continue;
      const h3 = document.createElement('h3'); h3.textContent = G.groups[g][LANG];
      const dl = document.createElement('dl'); dl.className = 'lx-list';
      for (const e of list) {
        const d = document.createElement('div'); d.className = 'lx-e'; d.id = 'lx-' + e.id; d.tabIndex = -1;
        const dt = document.createElement('dt'); dt.textContent = e[LANG].term;
        const dd = document.createElement('dd');
        const p = document.createElement('p'); p.textContent = e[LANG].def;
        dd.append(p, srcLine(e));
        d.append(dt, dd); dl.appendChild(d);
      }
      box.append(h3, dl);
    }
  }
  function srcLine(e) {
    const p = document.createElement('p'); p.className = 'lx-src';
    p.textContent = ui('src') + ' ' + e.src.map(s => s.t + (s.c ? ' ' + ui('comp') : '')).join(' ; ');
    return p;
  }
  function openDialog(id, back) {
    load();
    const dlg = document.getElementById('lex');
    fillDialog(dlg);
    opener = back || document.activeElement;
    if (!dlg.open) dlg.showModal();
    const t = id && document.getElementById('lx-' + id);
    if (t) { t.scrollIntoView({ block: 'start' }); t.focus({ preventScroll: true }); }
    else dlg.querySelector('.close').focus();
  }
  function initDialog() {
    const dlg = document.getElementById('lex');
    if (!dlg || dlg.dataset.wired) return;
    dlg.dataset.wired = '1';
    dlg.querySelector('.close').setAttribute('aria-label', ui('close'));
    dlg.querySelector('.close').addEventListener('click', () => dlg.close());
    dlg.addEventListener('close', () => { close(false); if (opener && opener.isConnected) opener.focus(); opener = null; });
  }

  document.addEventListener('click', (ev) => {
    const b = ev.target.closest && ev.target.closest('button.lx');
    if (b) { load(); open(b); return; }
    if (pop && !pop.hidden && !pop.contains(ev.target)) close(false);
  });
  addEventListener('resize', () => place());
  addEventListener('scroll', () => place(), { passive: true, capture: true });

  window.Lexique = {
    mark, setText, openDialog,
    ui: (k) => { load(); return ui(k); },
    init() { load(); initDialog(); },
    /** Marks currently in the page, for checks: [{id, cell}] */
    marks: () => [...document.querySelectorAll('button.lx')].map(b => ({ id: b.dataset.lx, text: b.textContent }))
  };

  const CSS = `
button.lx { display: inline; margin: 0; padding: 0; border: 0; background: none; font: inherit; color: inherit; letter-spacing: inherit;
  text-transform: inherit; text-align: inherit; cursor: help; text-decoration: underline dotted; text-decoration-thickness: 1.5px;
  text-underline-offset: 0.18em; -webkit-user-select: text; user-select: text; pointer-events: auto; }
button.lx:hover, button.lx[aria-expanded="true"] { text-decoration-style: solid; text-decoration-color: #c99a06; }
button.lx:focus-visible { outline: 2px solid #c99a06; outline-offset: 1px; }
.lx-pop { position: fixed; z-index: 1000; box-sizing: border-box; padding: 12px 36px 12px 14px; background: #f3ecdc; color: #14110f;
  border: 1.5px solid #14110f; border-radius: 0; box-shadow: 4px 4px 0 rgba(20,17,15,.18); text-align: left;
  font: 400 15px/1.45 Spectral, Georgia, serif; text-transform: none; letter-spacing: normal; }
.lx-pop[hidden] { display: none; }
.lx-pop:focus { outline: none; }
.lx-pop .lx-h { margin: 0 0 4px; font: 600 15px/1.3 'Barlow', system-ui, sans-serif; }
.lx-pop .lx-d { margin: 0 0 8px; }
.lx-pop .lx-more { font: 500 13px/1.3 'Barlow', system-ui, sans-serif; color: #14110f; text-decoration: underline; }
.lx-pop .lx-x { position: absolute; top: 4px; right: 4px; width: 28px; height: 28px; padding: 0; border: 0; background: none;
  color: #14110f; font-size: 14px; cursor: pointer; }
.lx-pop .lx-x:focus-visible, .lx-pop .lx-more:focus-visible { outline: 2px solid #c99a06; outline-offset: 1px; }
#lex .lx-list { margin: 0; }
#lex .lx-e { padding: 8px 0; border-top: 1px solid rgba(20,17,15,.18); scroll-margin-top: 12px; }
#lex .lx-e:focus { outline: 2px solid #c99a06; outline-offset: 2px; }
#lex .lx-e dt { font-weight: 600; }
#lex .lx-e dd { margin: 2px 0 0; }
#lex .lx-e dd p { margin: 2px 0; }
#lex .lx-src { font-size: 0.85em; opacity: .8; }
`;
})();
