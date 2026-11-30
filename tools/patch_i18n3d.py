"""3D page: French / English / Spanish. French strings are the keys; translations are embedded as JSON.

argv: in.html out.html [translations.json]   (translations: {"en": {fr: en}, "es": {fr: es}})
"""
import json, sys

SRC, OUT = sys.argv[1:3]
TRANS = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {"en": {}, "es": {}}
h = open(SRC, encoding="utf-8").read()


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


# ---------------------------------------------------------------- core
rep('<script type="module">', '<script type="application/json" id="i18n">' + json.dumps(TRANS, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    + '</script>\n<script type="module">')
rep("const clamp = (v, a, b) => Math.min(b, Math.max(a, v));", """const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

/* =========================================================================
   Languages: French is the source; every other string is looked up by its French text
   ========================================================================= */
const LANG = (() => {
  let l = new URLSearchParams(location.search).get('lang');
  try { if (l) localStorage.setItem('lang', l); else l = localStorage.getItem('lang'); } catch (e) { /* storage unavailable */ }
  return ['fr', 'en', 'es'].includes(l) ? l : 'fr';
})();
const TR = JSON.parse(document.getElementById('i18n').textContent)[LANG] || {};
const I18N_KEYS = new Set();
const t = (s) => { if (typeof s !== 'string') return s; I18N_KEYS.add(s); return LANG === 'fr' ? s : (TR[s] ?? s); };
const tf = (s, v) => t(s).replace(/\\{(\\w+)\\}/g, (_, k) => v[k]);
window.__i18nKeys = () => [...I18N_KEYS];
/** Translate the static page: an element with text of its own is one unit (its inline markup travels with it). */
function translateDom() {
  document.documentElement.lang = LANG;
  document.title = t(document.title);
  const md = document.querySelector('meta[name=description]'); md.content = t(md.content);
  const hasLetters = (s) => /[A-Za-zÀ-ÿ]{2}/.test(s);
  const norm = (s) => s.replace(/\\s+/g, ' ').trim();
  const walk = (el) => {
    if (el.closest('[data-notr], script, style, #labels, canvas, svg')) return;
    for (const a of ['title', 'aria-label', 'alt']) if (el.hasAttribute(a) && hasLetters(el.getAttribute(a))) el.setAttribute(a, t(el.getAttribute(a)));
    const own = [...el.childNodes].filter(n => n.nodeType === 3 && hasLetters(n.nodeValue));
    if (own.length && !el.querySelector('[id]')) { el.innerHTML = t(norm(el.innerHTML)); return; }
    for (const n of own) n.nodeValue = n.nodeValue.replace(norm(n.nodeValue), t(norm(n.nodeValue)));
    for (const c of [...el.children]) walk(c);
  };
  walk(document.body);
  const home = document.querySelector('.kicker .home');
  if (home) home.href = LANG === 'fr' ? 'index.html' : `index.${LANG}.html`;
  for (const a of document.querySelectorAll('.langs a')) {
    a.setAttribute('aria-current', String(a.dataset.lang === LANG));
    a.addEventListener('click', (ev) => { ev.preventDefault(); const u = new URL(location.href); u.searchParams.set('lang', a.dataset.lang); location.href = u.href; });
  }
}
translateDom();""")

# ---------------------------------------------------------------- language switch in the masthead
rep('<div class="kicker"><a class="home" href="index.html" title="Retour à la page d’accueil">Accueil</a> · Guadeloupe</div>',
    '<div class="kicker"><a class="home" href="index.html" title="Retour à la page d’accueil">Accueil</a> · Guadeloupe</div>\n'
    '    <div class="langs" data-notr aria-label="Langue"><a href="?lang=fr" data-lang="fr" lang="fr">FR</a><a href="?lang=en" data-lang="en" lang="en">EN</a><a href="?lang=es" data-lang="es" lang="es">ES</a></div>')
rep("  h1 .years { background: #efc530; padding: .05em .12em 0; }",
    "  h1 .years { background: #efc530; padding: .05em .12em 0; }\n"
    "  .plate { position: relative; }\n"
    "  .langs { position: absolute; top: 8px; right: 12px; display: flex; gap: 8px; font: 600 12px/1.3 Barlow, system-ui, sans-serif; pointer-events: auto; }\n"
    "  .langs a { color: #14110f; text-decoration: none; padding: 1px 3px; }\n"
    "  .langs a[aria-current=\"true\"] { background: #efc530; }\n"
    "  .kicker { padding-right: 92px; }")

# ---------------------------------------------------------------- data
rep("const P74_ALL = ", "for (const c of Object.values(COMMUNES)) { for (const s of c.st || []) s[2] = t(s[2]); for (const o of c.obs || []) o[1] = t(o[1]); }\nconst P74_ALL = ")
rep("  ['1976-09-15', 32788, 'rationnaires au 15 septembre'], ['1976-11-18', 7000, 'encore dans les camps le 18 novembre']];",
    "  ['1976-09-15', 32788, 'rationnaires au 15 septembre'], ['1976-11-18', 7000, 'encore dans les camps le 18 novembre']];\nfor (const c of CENTRES) c[2] = t(c[2]);")
rep("for (const e of EVENTS) Object.assign(e, parseD(e.d));",
    "for (const e of EVENTS) { for (const k of ['title', 'text', 'tl', 'toast', 'head', 'src']) if (e[k]) e[k] = t(e[k]); Object.assign(e, parseD(e.d)); }")
rep("  ['iles', 'Les Saintes, Marie-Galante, La Désirade']];", "  ['iles', 'Les Saintes, Marie-Galante, La Désirade']];\nfor (const g of POP_GROUPS) g[1] = t(g[1]);")

# ---------------------------------------------------------------- formats
rep("""const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
const MOIS_C = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'];
const fmt = new Intl.NumberFormat('fr-FR');""", """const MOIS = { fr: ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'],
  en: ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'],
  es: ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'] }[LANG];
const MOIS_C = { fr: ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.'],
  en: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
  es: ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sept', 'oct', 'nov', 'dic'] }[LANG];
const fmt = new Intl.NumberFormat({ fr: 'fr-FR', en: 'en-GB', es: 'es-ES' }[LANG], { useGrouping: 'always' });
const dayNum = (n) => (LANG === 'fr' && n === 1 ? '1er' : n);""")
rep("function fmtShort(str) { const d = new Date(dayMs(str)); return `${d.getUTCDate() === 1 ? '1er' : d.getUTCDate()} ${MOIS_C[d.getUTCMonth()]}`; }",
    "function fmtShort(str) { const d = new Date(dayMs(str)); return `${dayNum(d.getUTCDate())} ${MOIS_C[d.getUTCMonth()]}`; }")
rep("function fmtDate(ms) { const d = new Date(ms); const day = d.getUTCDate(); return `${day === 1 ? '1er' : day} ${MOIS[d.getUTCMonth()]} ${d.getUTCFullYear()}`; }",
    "function fmtDate(ms) {\n  const d = new Date(ms), day = dayNum(d.getUTCDate()), m = MOIS[d.getUTCMonth()], y = d.getUTCFullYear();\n  return LANG === 'es' ? `${day} de ${m} de ${y}` : `${day} ${m} ${y}`;\n}")
rep("  const nf = new Intl.NumberFormat('fr-FR');\n", "  const nf = fmt;\n")

# ---------------------------------------------------------------- strings built in code
rep("    sub: `${nf.format(c.p74)} hab. (1974)`, tag: c.disputed ? 'évacuée ?' : 'évacuée' }));",
    "    sub: tf('{n} hab. (1974)', { n: nf.format(c.p74) }), tag: c.disputed ? t('évacuée ?') : t('évacuée') }));")
rep("""  el.innerHTML = `<span class="nm">${text}</span><span class="tag">${opts.tag ?? 'évacuée'}</span>""",
    """  if (cls.includes('feature')) text = t(text);
  el.innerHTML = `<span class="nm">${text}</span><span class="tag">${opts.tag ?? t('évacuée')}</span>""")
rep("    $('navMode').title = navMode === 'rot' ? 'Glisser fait tourner la vue. Désactivez pour déplacer la carte.' : 'Glisser déplace la carte. Activez pour que glisser fasse tourner la vue.';",
    "    $('navMode').title = navMode === 'rot' ? t('Glisser fait tourner la vue. Désactivez pour déplacer la carte.') : t('Glisser déplace la carte. Activez pour que glisser fasse tourner la vue.');")
rep("  if (MOBILE) $('navHint').textContent = 'Un doigt : déplacer · deux doigts : zoomer et tourner';",
    "  if (MOBILE) $('navHint').textContent = t('Un doigt : déplacer · deux doigts : zoomer et tourner');")
rep("    $('btnBati').querySelector('span').textContent = batiNow ? 'Bâti : aujourd’hui' : 'Bâti : 1976';",
    "    $('btnBati').querySelector('span').textContent = batiNow ? t('Bâti : aujourd’hui') : t('Bâti : 1976');")
rep("  $('btnPlay').setAttribute('aria-label', playing ? 'Pause' : 'Lecture');", "  $('btnPlay').setAttribute('aria-label', playing ? t('Pause') : t('Lecture'));")
rep("    $('toast').innerHTML = `<b>${mi.head ?? 'Émission mineure'}</b><br>${mi.toast}`;", "    $('toast').innerHTML = `<b>${mi.head ?? t('Émission mineure')}</b><br>${mi.toast}`;")
rep("  $('stMonthLbl').textContent = `en ${MOIS_C[d.getUTCMonth()]} ${d.getUTCFullYear()}`;",
    "  $('stMonthLbl').textContent = tf('en {m} {y}', { m: MOIS_C[d.getUTCMonth()], y: d.getUTCFullYear() });")
rep("  $('stMonth').textContent = mc == null ? 'n.d.' : fmt.format(mc);", "  $('stMonth').textContent = mc == null ? t('n.d.') : fmt.format(mc);")
rep("  $('stDay').textContent = mc == null ? 'n.d.' : fmt.format(Math.round(dr));", "  $('stDay').textContent = mc == null ? t('n.d.') : fmt.format(Math.round(dr));")
rep("pill.textContent = 'Population'; txt.textContent = date > dayMs('1976-07-09') ? 'Départs spontanés (~25 000)' : 'Habitants sur place'; }",
    "pill.textContent = t('Population'); txt.textContent = date > dayMs('1976-07-09') ? t('Départs spontanés (~25 000)') : t('Habitants sur place'); }")
rep("    pill.textContent = early ? 'Évacuation en cours' : date < dayMs('1976-09-15') ? 'Zone évacuée' : 'Retours partiels';",
    "    pill.textContent = early ? t('Évacuation en cours') : date < dayMs('1976-09-15') ? t('Zone évacuée') : t('Retours partiels');")
rep("    txt.textContent = early ? 'Matouba, Papaye, Saint-Claude…' : ce ? `${fmt.format(ce[1])} en centres d’hébergement (${fmtShort(ce[0])})` : '7 communes · 72 000 à 73 600 personnes';",
    "    txt.textContent = early ? 'Matouba, Papaye, Saint-Claude…' : ce ? tf('{n} en centres d’hébergement ({d})', { n: fmt.format(ce[1]), d: fmtShort(ce[0]) }) : t('7 communes · 72 000 à 73 600 personnes');")
rep("pill.textContent = 'Retour en cours'; txt.textContent = 'annoncé le 18 novembre'; }", "pill.textContent = t('Retour en cours'); txt.textContent = t('annoncé le 18 novembre'); }")
rep("  else { pill.className = 'pill'; pill.textContent = 'Population'; txt.textContent = 'Retour achevé · aucune victime'; }",
    "  else { pill.className = 'pill'; pill.textContent = t('Population'); txt.textContent = t('Retour achevé · aucune victime'); }")
rep("  if (c.g === 'sud') status = s ? `Depuis le ${fmtShort(s[0])} 1976 : ${s[2]}.` : 'Vie normale : aucune mesure d’évacuation à cette date.';",
    "  if (c.g === 'sud') status = s ? tf('Depuis le {d} 1976 : {t}.', { d: fmtShort(s[0]), t: s[2] }) : t('Vie normale : aucune mesure d’évacuation à cette date.');")
rep("  else if (c.host >= 5) status = `Commune d’accueil pendant l’évacuation : ${fmt.format(c.host)} des 372 ménages de l’enquête de Vanssay y sont hébergés (échantillon non représentatif).`;",
    "  else if (c.host >= 5) status = tf('Commune d’accueil pendant l’évacuation : {n} des 372 ménages de l’enquête de Vanssay y sont hébergés (échantillon non représentatif).', { n: fmt.format(c.host) });")
rep("  else status = 'Hors de la zone évacuée ; pas d’accueil relevé dans l’enquête de Vanssay.';",
    "  else status = t('Hors de la zone évacuée ; pas d’accueil relevé dans l’enquête de Vanssay.');")
rep("  if (ob) status += ` Le ${fmtShort(ob[0])} : ${ob[1]}.`;", "  if (ob) status += ' ' + tf('Le {d} : {t}.', { d: fmtShort(ob[0]), t: ob[1] });")
rep("return `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(1).replace('.', ',')} %`; };",
    "return `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(1).replace('.', LANG === 'en' ? '.' : ',')}${LANG === 'en' ? '' : ' '}%`; };")
rep("""  box.innerHTML = `<button class="btn x" aria-label="Fermer la fiche">✕</button><h3>${name}</h3><p>${status}</p>""",
    """  box.innerHTML = `<button class="btn x" aria-label="${t('Fermer la fiche')}">✕</button><h3>${name}</h3><p>${status}</p>""")
rep("""    <p class="dl">Recensements INSEE. 1967 → 1974 : ${pct(c.cs[1], c.cs[2])} · 1974 → 1982 : ${pct(c.cs[2], c.cs[3])} (connu après coup, en gris).</p>`;""",
    """    <p class="dl">${tf('Recensements INSEE. 1967 → 1974 : {a} · 1974 → 1982 : {b} (connu après coup, en gris).', { a: pct(c.cs[1], c.cs[2]), b: pct(c.cs[2], c.cs[3]) })}</p>`;""")
rep("      row.title = `${c.n} — recensements INSEE : ` + c.cs.map((v, i) => `${CENSUS_Y[i]} : ${fmt.format(v)}`).join(' · ');",
    "      row.title = tf('{n} — recensements INSEE : ', { n: c.n }) + c.cs.map((v, i) => `${CENSUS_Y[i]} : ${fmt.format(v)}`).join(' · ');")
rep("  let line = `<b>${fmt.format(P74_ALL)}</b> habitants dans les 32 communes au recensement de 1974, dont <b>${fmt.format(P74_EVAC)}</b> dans les 7 communes évacuées le 15 août 1976.`;",
    "  let line = tf('<b>{a}</b> habitants dans les 32 communes au recensement de 1974, dont <b>{b}</b> dans les 7 communes évacuées le 15 août 1976.', { a: fmt.format(P74_ALL), b: fmt.format(P74_EVAC) });")
rep("    line += ce ? `<br>Centres d’hébergement : <b>${fmt.format(ce[1])}</b> ${ce[2]}.` : '';",
    "    line += ce ? '<br>' + tf('Centres d’hébergement : <b>{n}</b> {t}.', { n: fmt.format(ce[1]), t: ce[2] }) : '';")
rep("    line += ' Pas de décompte officiel connu par commune d’accueil.';", "    line += ' ' + t('Pas de décompte officiel connu par commune d’accueil.');")
rep("  } else if (date >= dayMs('1976-12-01')) line += '<br>Évacuation levée le 1er décembre ; les camps ferment peu à peu.';",
    "  } else if (date >= dayMs('1976-12-01')) line += '<br>' + t('Évacuation levée le 1er décembre ; les camps ferment peu à peu.');")
rep("  cctx.fillText('5 989', peak * bw + bw / 2, padT - 3);", "  cctx.fillText(fmt.format(5989), peak * bw + bw / 2, padT - 3);")
rep("      const tag = lv > 0.95 ? (L.comm.disputed ? 'évacuée ?' : 'évacuée') : lv > 0.6 ? 'accès de jour' : lv > 0.05 ? 'retour partiel' : 'accueil';",
    "      const tag = lv > 0.95 ? (L.comm.disputed ? t('évacuée ?') : t('évacuée')) : lv > 0.6 ? t('accès de jour') : lv > 0.05 ? t('retour partiel') : t('accueil');")
# every explicit key is registered even when its branch has not run yet (used by the collector)
rep("translateDom();", "translateDom();\n['Pause', 'Lecture', 'Bâti : aujourd’hui', 'Bâti : 1976', 'Glisser fait tourner la vue. Désactivez pour déplacer la carte.', "
    "'Un doigt : déplacer · deux doigts : zoomer et tourner', 'Émission mineure', 'n.d.', 'Départs spontanés (~25 000)', 'Habitants sur place', 'Évacuation en cours', "
    "'Zone évacuée', 'Retours partiels', '{n} en centres d’hébergement ({d})', '7 communes · 72 000 à 73 600 personnes', 'Retour en cours', 'annoncé le 18 novembre', "
    "'Retour achevé · aucune victime', 'Depuis le {d} 1976 : {t}.', 'Vie normale : aucune mesure d’évacuation à cette date.', "
    "'Commune d’accueil pendant l’évacuation : {n} des 372 ménages de l’enquête de Vanssay y sont hébergés (échantillon non représentatif).', "
    "'Hors de la zone évacuée ; pas d’accueil relevé dans l’enquête de Vanssay.', 'Le {d} : {t}.', 'Fermer la fiche', "
    "'Recensements INSEE. 1967 → 1974 : {a} · 1974 → 1982 : {b} (connu après coup, en gris).', '{n} — recensements INSEE : ', "
    "'Centres d’hébergement : <b>{n}</b> {t}.', 'Pas de décompte officiel connu par commune d’accueil.', 'Évacuation levée le 1er décembre ; les camps ferment peu à peu.', "
    "'évacuée ?', 'évacuée', 'accès de jour', 'retour partiel', 'accueil', 'en {m} {y}', 'Population', "
    "'<b>{a}</b> habitants dans les 32 communes au recensement de 1974, dont <b>{b}</b> dans les 7 communes évacuées le 15 août 1976.'].forEach(t);")

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
