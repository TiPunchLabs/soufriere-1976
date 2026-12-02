"""Homepage, "encre et soufre": a documentary poster that opens onto the landscape. The engraving (gravure.svg) is
placed with the same rule as the 3D camera, so the 3D page can open on the very same view.

argv: gravure.json press.json out.html
"""
import html, json, sys

META, PRESS, OUT = sys.argv[1:4]
M = json.load(open(META))
press = sorted(json.load(open(PRESS)), key=lambda p: p["date"])
esc = html.escape
MOISL = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']
MOIS = ['nov.', 'déc.', 'janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.', 'janv.', 'févr.', 'mars']
VB = M["viewBox"]


def fdate(s):
    y, m, d = s.split('-')
    return f"{'1er' if d == '01' else int(d)} {MOISL[int(m) - 1]} {y}"


SEISMIC = [['1975-11', 211], ['1975-12', 88], ['1976-01', 39], ['1976-02', 93], ['1976-03', 607], ['1976-04', 729],
           ['1976-05', 611], ['1976-06', 668], ['1976-07', 1220], ['1976-08', 5989], ['1976-09', 1716], ['1976-10', 2315],
           ['1976-11', 1040], ['1976-12', 399], ['1977-01', 302], ['1977-02', 179], ['1977-03', 154]]
mx = max(v for _, v in SEISMIC)
bars = ""
for i, (ym, v) in enumerate(SEISMIC):
    hg = max(3, v / mx * 220)
    y, m = ym.split('-')
    lab = f"{MOISL[int(m) - 1]} {y}"
    bars += (f'<g class="b" data-m="{ym}" data-l="{lab}" data-v="{v:,}">'.replace(",", " ")
             + f'<rect x="{i * 26 + 4}" y="{240 - hg:.1f}" width="18" height="{hg:.1f}" style="--i:{i}"/>'
             + f'<text x="{i * 26 + 13}" y="256">{MOIS[i] if i % 2 == 0 else ""}</text></g>')
CHART = (f'<svg class="seis" viewBox="0 0 {len(SEISMIC) * 26 + 4} 262" role="img" aria-label="Séismes enregistrés par mois, de novembre 1975 à mars 1977. '
         f'Maximum en août 1976 : 5 989.">{bars}<path d="M0,240.5 H{len(SEISMIC) * 26 + 4}" class="axis"/></svg>')

PASS = [
    ('1975-11-25', '1975-11', '25 novembre 1975', 'La terre se met à trembler',
     'Le réseau de l’observatoire enregistre un essaim : 188 séismes du 25 au 27 novembre, 211 sur le mois. En surface, rien de visible. Au printemps 1976, la sismicité s’emballe : 607 séismes en mars, 729 en avril.'),
    ('1976-07-08', '1976-07', '8 juillet 1976', 'La première explosion',
     'À 8 h 55, une fracture se rouvre sur le flanc sud-est du dôme. Un nuage de poussière plonge Saint-Claude dans l’obscurité pendant 20 à 40 minutes. Aucune lave : c’est de la vieille roche, pulvérisée par la vapeur. Environ 25 000 habitants partent d’eux-mêmes.'),
    ('1976-08-15', '1976-08', '15 août 1976', 'L’ordre d’évacuer',
     'Des analyses de cendres font craindre une montée de magma. Le préfet ordonne l’évacuation du sud de la Basse-Terre, préfecture comprise : sept communes, 72 000 personnes selon le Smithsonian, 73 600 selon d’autres sources. Le soir même, 18 500 d’entre elles gagnent les centres d’hébergement.'),
    ('1976-08-30', '1976-08', '30 août 1976', 'Les savants ne sont plus d’accord',
     'Une explosion surprend sept volcanologues au sommet : quatre sont blessés. Haroun Tazieff juge le danger surestimé et conteste le diagnostic de Robert Brousse, soutenu par Claude Allègre. La controverse devient nationale.'),
    ('1976-10-04', '1976-10', '4 octobre 1976', 'Un retour par étapes',
     'Vieux-Habitants et le nord de Capesterre ont rouvert le 15 septembre. La préfecture gradue ensuite l’accès : libre le jour, nuit sur déclaration ou nuit interdite selon la commune. Fin septembre, 300 personnes dorment à Trois-Rivières, sur 8 500 habitants.'),
    ('1976-12-01', '1976-12', '1er décembre 1976', 'Basse-Terre rouvre',
     'Une conférence d’experts conclut le 18 novembre à la fin du danger. L’évacuation est levée le 1er décembre. Le retour est lent : les écoles de Basse-Terre ne rouvrent que le 1er janvier 1977.'),
    ('1977-03-01', '1977-03', '1er mars 1977', 'La dernière explosion',
     'Le volcan s’apaise au printemps. Bilan : 26 explosions phréatiques, aucune lave, aucune victime. Les scientifiques parleront d’une éruption magmatique avortée.'),
]
passages = ""
for d, m, when, t, p in PASS:
    passages += f"""      <li class="pas" data-m="{m}">
        <time datetime="{d}">{when}</time>
        <h3>{t}</h3>
        <p>{p}</p>
        <a class="quiet" href="soufriere-1976.html?d={d}">Voir ce moment en 3D</a>
        {'<div class="chart-inline" aria-hidden="true"></div>' if d == '1976-08-15' else ''}
      </li>
"""

first = next(p for p in press if p["date"] == "1976-07-09" and p["outlet"].startswith("France-Antilles"))
rows = ""
for p in press:
    if p is first:
        continue
    rows += f"""      <li><time datetime="{p['date']}">{fdate(p['date'])}</time><div><p class="pub">{esc(p['outlet'].split(',')[0])}</p>
        <h4 data-notr lang="fr">{esc(p['title'])}</h4><p class="sum">{esc(p['sum'])}</p><a class="quiet" href="{esc(p['url'])}" target="_blank" rel="noopener">{esc(p['link'])}</a></div></li>
"""

PAGE = f"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>La Soufrière 1976</title>
<meta name="description" content="Guadeloupe, 1976 : la Soufrière entre en éruption sans lave et 72 000 personnes sont évacuées. La chronologie, la presse de l’époque et une reconstitution 3D sourcée.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@800&family=Barlow:wght@500;600&family=Spectral:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">
<link rel="preload" as="image" href="gravure.svg">
<script>document.documentElement.classList.add('js');</script>
<style>
  :root {{ --paper: #f3ecdc; --ink: #14110f; --sulfur: #efc530; --rule: rgba(20, 17, 15, .22); --pad: clamp(18px, 4.5vw, 64px); }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{ margin: 0; background: var(--paper); color: var(--ink); font: 400 20px/1.55 Spectral, Georgia, serif; -webkit-font-smoothing: antialiased; }}
  h1, h2, h3, h4, p, ul, ol, figure {{ margin: 0; }}
  a {{ color: inherit; }}
  :focus-visible {{ outline: 3px solid var(--ink); outline-offset: 3px; }}
  .wrap {{ max-width: 1180px; margin: 0 auto; padding: 0 var(--pad); }}
  .disp {{ font-family: 'Barlow Condensed', 'Arial Narrow', sans-serif; font-weight: 800; text-transform: uppercase; letter-spacing: -.012em; line-height: .92; }}
  .ui {{ font-family: Barlow, system-ui, sans-serif; font-weight: 500; }}
  .quiet {{ font: 500 15px/1.3 Barlow, system-ui, sans-serif; text-underline-offset: 4px; text-decoration-thickness: 1px; }}
  .quiet:hover {{ text-decoration-thickness: 2px; }}

  /* ---- opening screen: one panoramic scene */
  .hero {{ position: relative; height: 100svh; min-height: 560px; overflow: hidden; }}
  #art {{ position: absolute; max-width: none; pointer-events: none; }}
  /* leaving for the 3D scene: the words step aside, the engraving stays */
  .mast, .lower, .top, .where {{ transition: opacity .32s ease, transform .32s ease; }}
  .hero.leaving .mast, .hero.leaving .top {{ opacity: 0; transform: translateY(-10px); }}
  .hero.leaving .lower, .hero.leaving .where {{ opacity: 0; transform: translateY(10px); }}
  .top {{ position: absolute; inset: 0 0 auto 0; z-index: 3; display: flex; justify-content: flex-end; gap: clamp(14px, 2.4vw, 30px); padding: 18px var(--pad);
    font: 500 15px Barlow, system-ui, sans-serif; }}
  .top a {{ text-decoration: none; padding: 4px 0; border-bottom: 1px solid transparent; }}
  .top a:hover {{ border-color: var(--ink); }}
  .langs {{ display: inline-flex; gap: 6px; font-weight: 600; }}
  .langs a {{ padding: 4px 4px; }}
  .langs a[aria-current="true"] {{ background: var(--sulfur); }}
  .mast {{ position: absolute; z-index: 2; left: var(--pad); top: clamp(40px, 5.5svh, 64px); right: var(--pad); }}
  .presents {{ margin: 0; display: flex; align-items: center; gap: 10px; text-decoration: none; font: 800 clamp(19px, 2.1vw, 30px)/1 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; letter-spacing: 0; }}
  .presents img {{ width: clamp(40px, 4.4vw, 64px); height: auto; display: block; }}
  .presents span {{ padding: .08em .12em 0; }}
  .mast h1 {{ font-size: clamp(60px, min(11vw, 20svh), 200px); padding-top: .08em; margin-top: 6px; }}
  .lower {{ position: absolute; z-index: 2; left: var(--pad); bottom: clamp(28px, 5svh, 52px); }}
  .mast h1 span {{ display: block; width: max-content; }}
  .mast .yr {{ background: var(--sulfur); padding: .04em .1em 0 .06em; margin-left: -.06em; }}
  .hook {{ font-size: clamp(20px, 2.1vw, 30px); line-height: 1.25; font-weight: 500; max-width: 19em; }}
  .hook span {{ background: var(--paper); box-decoration-break: clone; -webkit-box-decoration-break: clone; padding: .08em .3em .08em 0; }}
  .act {{ display: inline-flex; align-items: center; gap: 12px; margin-top: clamp(16px, 2.6svh, 28px); background: var(--ink); color: var(--paper); text-decoration: none;
    font: 600 18px/1 Barlow, system-ui, sans-serif; padding: 17px 24px; border: 2px solid var(--ink); }}
  .act:hover {{ background: var(--paper); color: var(--ink); }}
  .act svg {{ width: 18px; height: 18px; fill: currentColor; }}
  .where {{ position: absolute; z-index: 2; right: var(--pad); bottom: 14px; max-width: 34em; text-align: right; font: 500 12.5px/1.4 Barlow, system-ui, sans-serif; }}
  .where span {{ background: var(--paper); padding: 1px 4px; box-decoration-break: clone; -webkit-box-decoration-break: clone; }}

  /* ---- reading sections */
  section {{ padding: clamp(64px, 9vw, 120px) 0; border-top: 2px solid var(--ink); }}
  .sec-h {{ font-size: clamp(40px, 6vw, 84px); }}
  .intro {{ margin-top: 18px; max-width: 34em; }}

  /* chronology with the seismic chart alongside */
  .chrono {{ display: grid; grid-template-columns: minmax(0, 1fr) minmax(300px, 420px); gap: clamp(28px, 6vw, 96px); margin-top: clamp(32px, 5vw, 64px); align-items: start; }}
  .pas-list {{ list-style: none; padding: 0; }}
  .pas {{ padding: 30px 0 34px; border-top: 1px solid var(--rule); max-width: 33em; }}
  .pas time {{ display: inline-block; font: 800 clamp(30px, 3.4vw, 44px)/1 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; padding: .06em .12em 0 .08em; margin-left: -.08em; }}
  .pas.on time {{ background: var(--sulfur); }}
  .pas h3 {{ margin-top: 10px; font-size: 26px; font-weight: 600; line-height: 1.2; }}
  .pas p {{ margin-top: 10px; }}
  .pas .quiet {{ display: inline-block; margin-top: 12px; }}
  .side {{ position: sticky; top: 28px; }}
  .side h3, .chart-inline h3 {{ font: 600 16px/1.3 Barlow, system-ui, sans-serif; }}
  .side .unit, .chart-inline .unit {{ font: 500 13.5px/1.35 Barlow, system-ui, sans-serif; margin-top: 2px; }}
  .seis {{ display: block; width: 100%; height: auto; margin-top: 12px; overflow: visible; }}
  .seis rect {{ fill: rgba(20, 17, 15, .16); stroke: var(--ink); stroke-width: 1; }}
  .seis .b.on rect {{ fill: var(--sulfur); stroke-width: 2; }}
  .seis text {{ font: 500 10.5px Barlow, sans-serif; fill: var(--ink); text-anchor: middle; }}
  .seis .axis {{ stroke: var(--ink); stroke-width: 1.5; }}
  .read {{ margin-top: 12px; font: 500 15px/1.4 Barlow, system-ui, sans-serif; min-height: 4.2em; }}
  .read b {{ font: 800 34px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; background: var(--sulfur); padding: .04em .14em 0; margin-right: 6px; }}
  .chart-inline {{ display: none; margin-top: 22px; padding: 16px 0 0; border-top: 1px solid var(--rule); }}

  /* press */
  .lead-in {{ margin-top: clamp(28px, 4vw, 48px); max-width: 30em; font-size: clamp(22px, 2.3vw, 28px); line-height: 1.35; }}
  .front {{ margin-top: clamp(24px, 4vw, 44px); border: 2px solid var(--ink); padding: clamp(20px, 4vw, 48px); }}
  .front .pub {{ display: flex; justify-content: space-between; gap: 16px; flex-wrap: wrap; font: 600 16px Barlow, system-ui, sans-serif; border-bottom: 1px solid var(--ink); padding-bottom: 10px; }}
  .front h3 {{ margin-top: clamp(16px, 3vw, 30px); font: 600 clamp(34px, 6.4vw, 88px)/1.04 Spectral, Georgia, serif; letter-spacing: -.01em; text-wrap: balance; }}
  .front p {{ margin-top: 18px; max-width: 34em; }}
  .front .quiet {{ display: inline-block; margin-top: 14px; }}
  .front .rights {{ margin-top: 14px; font: 500 13.5px/1.4 Barlow, system-ui, sans-serif; max-width: 46em; }}
  .clips {{ list-style: none; padding: 0; margin-top: clamp(32px, 5vw, 56px); }}
  .clips li {{ display: grid; grid-template-columns: minmax(130px, 200px) 1fr; gap: 6px clamp(18px, 4vw, 56px); padding: 22px 0; border-top: 1px solid var(--rule); }}
  .clips time {{ font: 600 15px/1.4 Barlow, system-ui, sans-serif; font-variant-numeric: tabular-nums; padding-top: 4px; }}
  .clips .pub {{ font: 600 14.5px Barlow, system-ui, sans-serif; }}
  .clips h4 {{ margin-top: 2px; font-size: clamp(21px, 2.2vw, 27px); font-weight: 600; line-height: 1.2; max-width: 30em; }}
  .clips .sum {{ margin-top: 6px; font-size: 18px; max-width: 34em; }}
  .clips .quiet {{ display: inline-block; margin-top: 8px; }}
  .fine {{ margin-top: 26px; font: 500 14px/1.5 Barlow, system-ui, sans-serif; max-width: 52em; }}

  /* method */
  .pair {{ display: grid; grid-template-columns: 1fr 1fr; gap: clamp(14px, 2.4vw, 28px); margin-top: clamp(28px, 4vw, 52px); }}
  .pair img {{ display: block; width: 100%; height: auto; border: 2px solid var(--ink); }}
  figcaption {{ margin-top: 10px; font: 500 15px/1.4 Barlow, system-ui, sans-serif; }}
  figcaption b {{ font-weight: 600; background: var(--sulfur); padding: 0 4px; }}
  .three {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 28px clamp(24px, 4vw, 56px); margin-top: clamp(32px, 5vw, 56px); }}
  .three h3 {{ font: 800 30px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; border-bottom: 2px solid var(--ink); padding-bottom: 8px; }}
  .three ul, .diverge ul {{ padding-left: 20px; margin-top: 12px; font-size: 18.5px; }}
  .three li, .diverge li {{ margin-top: 6px; }}
  .diverge {{ margin-top: clamp(32px, 5vw, 56px); max-width: 38em; }}
  .diverge h3 {{ font-size: 26px; font-weight: 600; }}
  .more {{ display: grid; grid-template-columns: 1fr 1fr; gap: clamp(28px, 6vw, 80px); margin-top: clamp(28px, 4vw, 52px); }}
  .more h3 {{ font: 800 30px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; border-bottom: 2px solid var(--ink); padding-bottom: 8px; }}
  .more ul {{ list-style: none; padding: 0; }}
  .more li {{ padding: 20px 0 22px; border-bottom: 1px solid var(--rule); }}
  .more h4 {{ font-size: 23px; font-weight: 600; line-height: 1.2; }}
  .more p {{ margin-top: 8px; font-size: 18.5px; }}
  .more .quiet {{ display: inline-block; margin-top: 10px; }}
  .end {{ margin-top: clamp(36px, 6vw, 64px); }}
  .foot {{ display: flex; align-items: center; gap: clamp(20px, 5vw, 56px); flex-wrap: wrap; }}
  .sig {{ display: inline-flex; align-items: center; gap: 16px; text-decoration: none; flex: none; }}
  .sig img {{ width: 84px; height: auto; display: block; }}
  .sig b {{ display: block; font: 800 30px/.95 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; letter-spacing: -.01em; }}
  .sig em {{ display: inline-block; font: 600 16px/1.3 Barlow, system-ui, sans-serif; font-style: normal; text-decoration: underline; text-underline-offset: 4px; }}
  .sig:hover em {{ background: var(--sulfur); }}
  .legal {{ flex: 1 1 320px; max-width: 62em; }}
  footer {{ border-top: 2px solid var(--ink); padding: 20px 0 calc(26px + env(safe-area-inset-bottom)); font: 500 13.5px/1.5 Barlow, system-ui, sans-serif; }}


  /* ---- scroll hint (top of the page) and back-to-top button */
  .down {{ position: absolute; z-index: 2; left: 50%; bottom: 14px; transform: translateX(-50%); display: flex; flex-direction: column; align-items: center; gap: 6px;
    font: 500 13px/1 Barlow, system-ui, sans-serif; text-decoration: none; transition: opacity .3s ease; }}
  .down span {{ background: var(--paper); padding: 2px 6px; }}
  .down i {{ width: 2px; height: 30px; background: var(--ink); transform-origin: 50% 0; animation: drip 1.7s cubic-bezier(.6, 0, .3, 1) infinite; }}
  @keyframes drip {{ 0% {{ transform: scaleY(0); }} 55% {{ transform: scaleY(1); }} 100% {{ transform: scaleY(1) translateY(30px); opacity: 0; }} }}
  .hero.scrolled .down, .hero.leaving .down {{ opacity: 0; pointer-events: none; }}
  .totop {{ position: fixed; z-index: 8; right: 18px; bottom: calc(18px + env(safe-area-inset-bottom)); width: 48px; height: 48px; padding: 0; cursor: pointer;
    background: var(--paper); color: var(--ink); border: 2px solid var(--ink); display: grid; place-items: center;
    opacity: 0; transform: translateY(12px); pointer-events: none; transition: opacity .25s ease, transform .25s ease, background .15s; }}
  .totop.show {{ opacity: 1; transform: none; pointer-events: auto; }}
  .totop:hover {{ background: var(--ink); color: var(--paper); }}
  .totop svg {{ width: 22px; height: 22px; fill: currentColor; }}

  /* ---- motion: blocks rise into place as they are reached, titles and rules unfold, bars grow.
          Same family of effects on every page; nothing moves when reduced motion is requested. */
  @media (prefers-reduced-motion: no-preference) {{
    @view-transition {{ navigation: auto; }}
    ::view-transition-old(root) {{ animation: .18s ease-in both vt-out; }}
    ::view-transition-new(root) {{ animation: .32s ease-out both vt-in; }}
    @keyframes vt-out {{ to {{ opacity: 0; }} }}
    @keyframes vt-in {{ from {{ opacity: 0; }} }}
    html.js [data-reveal] {{ opacity: 0; transform: translateY(28px); transition: opacity .55s ease-out var(--d, 0s), transform .65s cubic-bezier(.22, .68, .28, 1) var(--d, 0s); }}
    html.js [data-reveal].in {{ opacity: 1; transform: none; }}
    html.js .sec-h {{ overflow: hidden; padding-top: .08em; }}
    html.js .sec-h > span {{ display: block; transform: translateY(108%); transition: transform .75s cubic-bezier(.22, .68, .28, 1); }}
    html.js .sec-h.in > span {{ transform: none; }}
    html.js main > section {{ position: relative; border-top-color: transparent; }}
    html.js main > section::before {{ content: ""; position: absolute; left: 0; right: 0; top: -2px; height: 2px; background: var(--ink); transform: scaleX(0);
      transform-origin: 0 50%; transition: transform .9s cubic-bezier(.22, .68, .28, 1); }}
    html.js main > section.in::before {{ transform: scaleX(1); }}
    html.js .seis rect {{ transform-box: fill-box; transform-origin: 50% 100%; transform: scaleY(0); transition: transform .6s cubic-bezier(.22, .68, .28, 1) calc(var(--i) * 30ms); }}
    html.js .seis.in rect {{ transform: none; }}
    /* opening screen: the navigation drops in, the masthead rises, the yellow band unrolls */
    html.js .top {{ transform: translateY(-110%); transition: opacity .32s ease, transform .5s cubic-bezier(.25, 0, .2, 1); }}
    html.js.ready .top {{ transform: none; }}
    html.js .presents, html.js .mast h1 span, html.js .lower > *, html.js .where, html.js .down {{ opacity: 0; transform: translateY(22px); }}
    html.js.ready .presents, html.js.ready .mast h1 span, html.js.ready .lower > *, html.js.ready .where {{ opacity: 1; transform: none;
      transition: opacity .5s cubic-bezier(.25, 0, .2, 1) var(--d, 0s), transform .5s cubic-bezier(.25, 0, .2, 1) var(--d, 0s), background-size .7s cubic-bezier(.22, .68, .28, 1) .3s; }}
    html.js.ready .down {{ opacity: 1; transform: translateX(-50%); transition: opacity .5s ease .9s; }}
    html.js.ready .hero.scrolled .down {{ opacity: 0; transition: opacity .3s ease; }}
    html.js .mast .yr {{ background: linear-gradient(var(--sulfur), var(--sulfur)) no-repeat 0 0 / 0% 100%; }}
    html.js.ready .mast .yr {{ background-size: 100% 100%; }}
    .mast h1 span:nth-child(1) {{ --d: .08s; }} .mast h1 span:nth-child(2) {{ --d: .18s; }} .lower > :nth-child(1) {{ --d: .3s; }} .lower > :nth-child(2) {{ --d: .4s; }} .where {{ --d: .6s; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ .down i {{ animation: none; }} }}
  @media (max-width: 860px) {{
    body {{ font-size: 18.5px; }}
    /* narrow screens: the page is read by scrolling, so the bar keeps the language switch only */
    .top {{ justify-content: flex-end; padding-top: 12px; font-size: 14px; }}
    .top > a {{ display: none; }}
    .mast {{ top: 52px; }}
    .mast h1 {{ font-size: clamp(52px, 17.2vw, 150px); }}
    .hook {{ font-size: 20px; max-width: 16em; }}
    .where {{ left: var(--pad); text-align: left; font-size: 11.5px; bottom: 58px; }}
    .down {{ bottom: 6px; }}
    .down i {{ height: 22px; }}
    .totop {{ right: 12px; width: 44px; height: 44px; }}
    footer {{ padding-bottom: calc(76px + env(safe-area-inset-bottom)); }}
    .chrono {{ grid-template-columns: 1fr; }}
    .side {{ display: none; }}
    .chart-inline {{ display: block; }}
    .clips li {{ grid-template-columns: 1fr; }}
    .pair {{ grid-template-columns: 1fr; }}
    .more {{ grid-template-columns: 1fr; }}
  }}
  @media (max-width: 860px) and (orientation: portrait) {{
    /* portrait: the action sits below the mountain, within reach of the thumb */
    .lower {{ position: static; }}
    .lower .hook {{ position: absolute; z-index: 2; left: var(--pad); right: var(--pad); top: calc(52px + 34.4vw + 80px); }}
    .lower .act {{ position: absolute; z-index: 2; left: var(--pad); right: var(--pad); bottom: clamp(108px, 16svh, 150px); margin: 0; justify-content: center; }}
  }}
  @media (prefers-reduced-motion: reduce) {{ html {{ scroll-behavior: auto; }} .mast, .lower, .top, .where {{ transition: none; }} }}
</style>
</head>
<body>

<main>
<div class="hero" id="hero">
  <img id="art" src="gravure.svg" alt="Gravure : le massif de la Soufrière vu depuis la mer, au large de Basse-Terre. Le dôme domine les pentes habitées de Saint-Claude et de Basse-Terre.">
  <nav class="top" aria-label="Sections">
    <a href="#chronologie">Chronologie</a>
    <a href="#presse">Presse</a>
    <a href="#methode">Reconstitution et sources</a>
    <a href="#plus-loin">Aller plus loin</a>
    <span class="langs" data-notr><a href="index.html" lang="fr" data-lang="fr">FR</a><a href="index.en.html" lang="en" data-lang="en">EN</a><a href="index.es.html" lang="es" data-lang="es">ES</a></span>
  </nav>
  <div class="mast">
    <p class="presents"><img src="tipunchlabs-encre.png" width="240" height="190" alt=""><span>TiPunchLabs présente</span></p>
    <h1 class="disp"><span>La Soufrière</span><span class="yr">1976</span></h1>
  </div>
  <div class="lower">
    <p class="hook"><span>Un volcan sans lave vide la moitié d’une île.</span></p>
    <a class="act" href="soufriere-1976.html?view=home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>Explorer le relief en 3D</a>
  </div>
  <a class="down" href="#chronologie" aria-label="Défiler pour lire la suite"><span>Défiler</span><i></i></a>
  <p class="where"><span>Vue depuis la mer, à 3,6 km du front de mer de Basse-Terre, Guadeloupe. Gravure calculée à partir du relief IGN, hauteurs réelles.</span></p>
</div>

<section id="chronologie">
  <div class="wrap">
    <h2 class="sec-h disp"><span>Chronologie</span></h2>
    <p class="intro">Guadeloupe, été 1976. La Soufrière crache vapeur, cendres et blocs. Par crainte d’une éruption majeure, 72 000 personnes quittent le sud de la Basse-Terre pour trois mois et demi. Elle n’aura jamais lieu.</p>
    <div class="chrono">
      <ol class="pas-list">
{passages}      </ol>
      <aside class="side" id="side" aria-label="Séismes par mois">
        <h3>Séismes enregistrés par mois</h3>
        <p class="unit">Novembre 1975 à mars 1977. Une barre = un mois entier. Source : OVSG-IPGP.</p>
        {CHART}
        <p class="read" id="read" aria-live="polite"></p>
      </aside>
    </div>
  </div>
</section>

<section id="presse">
  <div class="wrap">
    <h2 class="sec-h disp"><span>Presse</span></h2>
    <p class="lead-in">Le 8 juillet au matin, la montagne s’ouvre. Le lendemain, voici ce que l’on pouvait lire en Guadeloupe.</p>
    <article class="front">
      <p class="pub"><span>France-Antilles, une du jour</span><time datetime="1976-07-09">{fdate('1976-07-09')}</time></p>
      <h3 data-notr lang="fr">{esc(first['title'])}</h3>
      <p>{esc(first['sum'])}</p>
      <a class="quiet" href="{esc(first['url'])}" target="_blank" rel="noopener">Voir la une d’origine, numérisée par l’IPGP</a>
      <p class="rights">Titre recomposé, mot pour mot, majuscules normalisées. La page elle-même n’est pas reproduite ici : ses droits de réutilisation n’ont pas été vérifiés.</p>
    </article>
    <ol class="clips">
{rows}    </ol>
    <p class="fine">Les titres reprennent les mots imprimés, majuscules normalisées ; le titre du débat du 11 novembre est descriptif. Les résumés sont rédigés pour ce site. Unes de France-Antilles et pages du Monde numérisées par François Beauducel (IPGP) : <a href="https://www.ipgp.fr/~beaudu/soufriere/forum76.html" target="_blank" rel="noopener">À propos de la polémique « Soufrière 1976 »</a>. Les dates du Monde sont celles du numéro.</p>
  </div>
</section>

<section id="methode">
  <div class="wrap">
    <h2 class="sec-h disp"><span>Reconstitution et sources</span></h2>
    <p class="intro">Deux images, un seul point de vue : celui de la gravure d’ouverture. À gauche, ce qui est mesuré. À droite, ce que la reconstitution y ajoute.</p>
    <div class="pair">
      <figure><img src="vue-relief.jpg" width="1150" height="520" loading="lazy" alt="Le relief seul, sans couleur ni habillage, vu depuis la mer.">
        <figcaption><b>Mesuré</b> Le relief IGN RGE ALTI, à environ 8 m de résolution autour du sommet et 48 m ailleurs, sans exagération des hauteurs. C’est le relief d’aujourd’hui.</figcaption></figure>
      <figure><img src="vue-reconstitution.jpg" width="1150" height="520" loading="lazy" alt="La même vue dans la reconstitution, le 30 août 1976 : panache au sommet, communes évacuées hachurées, bâti.">
        <figcaption><b>Reconstitué</b> Le 30 août 1976 : panache et blocs au sommet, communes évacuées en hachures, bâti estimé de 1976. Les dates et les lieux sont sourcés ; les formes sont schématiques.</figcaption></figure>
    </div>
    <div class="three">
      <div><h3>Mesuré</h3><ul><li>Relief et limites des communes : IGN.</li><li>Fonds marins : EMODnet.</li><li>Séismes par mois : OVSG-IPGP.</li><li>Habitants : recensements INSEE.</li></ul></div>
      <div><h3>Reconstitué</h3><ul><li>Explosions, cendres et coulées de boue, à leur date : IPGP et bulletins du Smithsonian.</li><li>Évacuation et retours, commune par commune : thèse de J. de Vanssay (1979).</li></ul></div>
      <div><h3>Approximatif</h3><ul><li>Le bâti de 1976 est une estimation : deux bâtiments sur trois n’ont pas de date.</li><li>La forme des panaches, la houle et l’éclairage sont schématiques.</li><li>Le dôme a changé depuis 1976.</li></ul></div>
    </div>
    <div class="diverge">
      <h3>Quand les sources divergent, les deux valeurs sont données</h3>
      <ul>
        <li>Évacués : 72 000 selon le Smithsonian, 73 600 selon d’autres sources.</li>
        <li>Séismes du 24 août : 1 257 selon le Smithsonian, 1 527 selon l’IPGP.</li>
        <li>Fin de l’évacuation : décidée le 18 novembre, effective le 1er décembre.</li>
        <li>Vieux-Fort : évacuée selon le Smithsonian, autorisée à rester selon la mairie de Trois-Rivières.</li>
      </ul>
    </div>
    <a class="act end" href="soufriere-1976.html?view=home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg>Explorer le relief en 3D</a>
  </div>
</section>
<section id="plus-loin">
  <div class="wrap">
    <h2 class="sec-h disp"><span>Pour aller plus loin</span></h2>
    <p class="intro">Des lieux où l’histoire de la Soufrière se visite, et les sites qui la documentent. Les horaires et l’ouverture des lieux sont à vérifier avant de s’y rendre.</p>
    <div class="more">
      <div>
        <h3>Lieux à visiter</h3>
        <ul>
          <li><h4>Fort Delgrès, Basse-Terre</h4><p>L’ancien fort Saint-Charles, où l’observatoire s’était replié pendant l’évacuation de 1976. Sa grande poudrière abrite une exposition permanente sur les événements de 1976, d’après un guide touristique et un document de l’académie de Guadeloupe de 2017.</p><a class="quiet" href="https://www.guide-tourisme-france.com/VISITER/fort-louis-delgres--basse-terre-17922.htm" target="_blank" rel="noopener">Fiche du fort sur Guide Tourisme France</a></li>
          <li><h4>« Souffle de cendres, 1976-2026, mémoires d’un volcan », Saint-Claude</h4><p>Une exposition immersive créée pour le cinquantenaire, racontée du point de vue des habitants déplacés. Le lieu exact et les dates n’ont pas pu être confirmés ici.</p><a class="quiet" href="https://la1ere.franceinfo.fr/culture/exposition?r=guadeloupe" target="_blank" rel="noopener">Rubrique expositions de La 1ère</a></li>
          <li><h4>Maison du volcan, Bains Jaunes</h4><p>Fermée, d’après un document du Parc national de la Guadeloupe. Les Bains Jaunes restent le départ du sentier vers le sommet.</p><a class="quiet" href="https://geotrek.guadeloupe-parcnational.fr/api/en/treks/1573/la-soufriere-par-lechelle.pdf" target="_blank" rel="noopener">Fiche du sentier, Parc national</a></li>
        </ul>
      </div>
      <div>
        <h3>Sur le web</h3>
        <ul>
          <li><h4>Les archives réunies par François Beauducel, IPGP</h4><p>Le fonds le plus riche en ligne : bulletins du Smithsonian de 1976, une soixantaine de coupures de presse, la thèse de J. de Vanssay et le rapport Tazieff de juillet 1976.</p><a class="quiet" href="https://www.ipgp.fr/~beaudu/soufriere/forum76.html" target="_blank" rel="noopener">À propos de la polémique « Soufrière 1976 »</a></li>
          <li><h4>SOUFRIÈRE_50, IPGP</h4><p>Le colloque international du cinquantenaire, du 5 au 10 juillet 2026 à Saint-Claude et Basse-Terre, avec un volet ouvert au public.</p><a class="quiet" href="https://www.ipgp.fr/en/news-and-agenda/news/soufriere_50-a-week-to-revisit-fifty-years-of-scientific-progress-and-meet-the-challenges-of-21st-century-volcanology/" target="_blank" rel="noopener">Présentation sur ipgp.fr</a></li>
          <li><h4>« La Soufrière et son histoire », Société d’histoire de la Guadeloupe</h4><p>Un article de 1978 qui remonte aux premières descriptions du volcan, au XVIIe siècle.</p><a class="quiet" href="https://www.erudit.org/fr/revue/bshg/1978/v/n37/1043915ar.pdf" target="_blank" rel="noopener">Lire sur Érudit</a></li>
          <li><h4>RCI Guadeloupe</h4><p>Le récit « Tranches d’histoires : l’éruption volcanique de 1976 » et les témoignages d’habitants recueillis pour les cinquante ans.</p><a class="quiet" href="https://rci.fm/guadeloupe/infos/Societe/TRANCHES-DHISTOIRES-leruption-volcanique-de-1976" target="_blank" rel="noopener">Lire sur rci.fm</a></li>
          <li><h4>DEAL Guadeloupe</h4><p>La fiche officielle sur le risque volcanique en Guadeloupe.</p><a class="quiet" href="https://www.guadeloupe.developpement-durable.gouv.fr/IMG/pdf/rn_volcan.pdf" target="_blank" rel="noopener">Ouvrir la fiche</a></li>
          <li><h4>Revue VertigO, 2020</h4><p>Une analyse de la crise de 1976 et de sa mémoire, cinquante ans de controverse compris.</p><a class="quiet" href="https://www.erudit.org/en/revue/vertigo/2020/v20/n3/1079346ar.pdf" target="_blank" rel="noopener">Lire sur Érudit</a></li>
          <li><h4>Smithsonian, Global Volcanism Program</h4><p>La fiche scientifique du volcan et l’historique de ses éruptions.</p><a class="quiet" href="https://volcano.si.edu/volcano.cfm?vn=360060" target="_blank" rel="noopener">Ouvrir la fiche</a></li>
        </ul>
      </div>
    </div>
  </div>
</section>
</main>

<button class="totop" id="toTop" aria-label="Revenir en haut de la page" title="Revenir en haut de la page"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5l7 7-1.6 1.6L13.1 9.3V20h-2.2V9.3l-4.3 4.3L5 12z"/></svg></button>
<footer><div class="wrap foot"><a class="sig" href="https://xgueret.tipunchlabs.fr/" target="_blank" rel="noopener"><img src="tipunchlabs-encre.png" width="240" height="190" alt="Logo TiPunchLabs"><span><em>Une création TiPunchLabs</em></span></a><p class="legal">Projet documentaire à but pédagogique. Données IGN (Licence Ouverte Etalab 2.0), EMODnet Bathymetry, INSEE, © contributeurs OpenStreetMap. Les archives de presse restent la propriété de leurs éditeurs. La liste complète des sources et des approximations figure dans la reconstitution, bouton « Sources ».</p></div></footer>

<script type="application/json" id="str">{json.dumps({
    "read": "<b>{v}</b> séismes sur l’ensemble du mois de {l}. C’est un total mensuel, pas une mesure du {w}.",
    "h": "Séismes enregistrés par mois",
    "unit": "Novembre 1975 à mars 1977. Une barre = un mois entier. Source : OVSG-IPGP.",
    "aug": "<b>5 989</b> séismes sur l’ensemble du mois d’août 1976. C’est un total mensuel, pas une mesure du 15 août.",
    "first": "25 novembre 1975"}, ensure_ascii=False)}</script>
<script>
  const STR = JSON.parse(document.getElementById('str').textContent);
  // Same placement rule as the 3D page: 1 unit of the drawing = 1/1000 of the tangent of the view angle,
  // so the reconstruction can open on this exact view.
  function homeGeom(W, H) {{
    var wide = W / H > 1.2, u = Math.min(W / 0.34, H / 0.281);
    return {{ u: u, cx: W * (wide ? 0.64 : 0.5), cy: H * (wide ? 0.64 : 0.62) }};
  }}
  const hero = document.getElementById('hero'), art = document.getElementById('art');
  function place() {{
    // window width, not the hero's: a scrollbar must not shift the drawing relative to the 3D page
    const g = homeGeom(window.innerWidth, hero.clientHeight), s = g.u / 1000;
    art.style.width = ({VB[2]} * s) + 'px'; art.style.left = (g.cx + ({VB[0]}) * s) + 'px'; art.style.top = (g.cy + ({VB[1]}) * s) + 'px';
  }}
  place(); addEventListener('resize', place);

  // Entering the reconstruction: back to the opening screen if needed, clear the words, then open the same view in 3D
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.querySelectorAll('a[href*="view=home"]').forEach((a) => a.addEventListener('click', (ev) => {{
    if (still || ev.metaKey || ev.ctrlKey || ev.shiftKey || ev.button) return;
    ev.preventDefault();
    const away = scrollY > 40;
    if (away) scrollTo({{ top: 0, behavior: 'smooth' }});
    setTimeout(() => {{ hero.classList.add('leaving'); setTimeout(() => {{ location.href = a.href; }}, 340); }}, away ? 520 : 0);
  }}));
  addEventListener('pageshow', () => hero.classList.remove('leaving'));

  // Motion: reveal blocks as they are reached; neighbours in a row follow one another
  const REVEAL = '.intro, .pas, .side, .lead-in, .front, .clips li, .fine, .pair figure, .three > div, .diverge, .more > div > h3, .more li, #methode .end';
  document.querySelectorAll(REVEAL).forEach((e) => e.setAttribute('data-reveal', ''));
  document.querySelectorAll('.pair, .three').forEach((row) => [...row.children].forEach((c, i) => c.style.setProperty('--d', (i * 0.1) + 's')));
  const seen = new IntersectionObserver((es) => {{
    for (const e of es) if (e.isIntersecting) {{ e.target.classList.add('in'); seen.unobserve(e.target); }}
  }}, {{ rootMargin: '0px 0px -10% 0px', threshold: 0.08 }});
  document.querySelectorAll('[data-reveal], .sec-h, main > section, .seis').forEach((e) => seen.observe(e));
  requestAnimationFrame(() => requestAnimationFrame(() => document.documentElement.classList.add('ready')));

  // Scroll hint at the top, back-to-top button further down
  const toTop = document.getElementById('toTop');
  const onScroll = () => {{
    hero.classList.toggle('scrolled', scrollY > 60);
    toTop.classList.toggle('show', scrollY > innerHeight * 0.8);
  }};
  addEventListener('scroll', onScroll, {{ passive: true }}); onScroll();
  toTop.addEventListener('click', () => scrollTo({{ top: 0, behavior: still ? 'auto' : 'smooth' }}));


  // The chart follows the reading: the month of the passage in view is highlighted, with its sourced monthly total
  const bars = [...document.querySelectorAll('#side .b')], read = document.getElementById('read');
  function show(m, when) {{
    let b = null;
    bars.forEach(x => {{ const on = x.dataset.m === m; x.classList.toggle('on', on); if (on) b = x; }});
    if (b) read.innerHTML = STR.read.replace('{{v}}', b.dataset.v).replace('{{l}}', b.dataset.l).replace('{{w}}', when);
  }}
  const pas = [...document.querySelectorAll('.pas')];
  const io = new IntersectionObserver((es) => {{
    for (const e of es) if (e.isIntersecting) {{
      pas.forEach(p => p.classList.toggle('on', p === e.target));
      show(e.target.dataset.m, e.target.querySelector('time').textContent);
    }}
  }}, {{ rootMargin: '-40% 0px -50% 0px' }});
  pas.forEach(p => io.observe(p));
  show('1975-11', STR.first);
  // Narrow screens: the chart sits right after the evacuation passage, August highlighted
  const inl = document.querySelector('.chart-inline'), svg = document.querySelector('#side .seis').cloneNode(true);
  svg.querySelectorAll('.b').forEach(b => b.classList.toggle('on', b.dataset.m === '1976-08'));
  inl.innerHTML = `<h3>${{STR.h}}</h3><p class="unit">${{STR.unit}}</p>`;
  inl.appendChild(svg);
  seen.observe(svg);
  inl.insertAdjacentHTML('beforeend', `<p class="read">${{STR.aug}}</p>`);
</script>
</body>
</html>
"""
open(OUT, "w", encoding="utf-8").write(PAGE)
print("ok", len(PAGE))
