"""3D page: interface in the homepage charter (ivory paper, basalt ink, square corners, sulfur for the active item)."""
import sys
SRC, OUT = sys.argv[1:3]
h = open(SRC, encoding="utf-8").read()
def rep(a, b, n=1):
    global h
    assert h.count(a) == n, (h.count(a), a[:80]); h = h.replace(a, b)
rep("    --panel: rgba(12, 17, 21, 0.72);\n    --panel-solid: #12181d;\n    --line: rgba(255, 255, 255, 0.12);\n    --text: #eef1ef;\n    --muted: #a9b3b0;",
    "    --panel: #f3ecdc;\n    --panel-solid: #f3ecdc;\n    --line: rgba(20, 17, 15, 0.3);\n    --text: #14110f;\n    --muted: #57514a;\n    --ink: #14110f;")
i = h.index("</style>")
h = h[:i] + """
  /* ---- Interface in the homepage charter: ivory paper, basalt ink, square corners, sulfur for the active item ---- */
  .panel { border: 1.5px solid var(--ink); border-radius: 0; backdrop-filter: none; -webkit-backdrop-filter: none; color: var(--ink); }
  .btn { border: 1.5px solid var(--ink); border-radius: 0; background: transparent; color: var(--ink); font-weight: 500; }
  .btn:hover { background: var(--ink); color: var(--panel); }
  .btn[aria-pressed="true"] { background: var(--sulfur); border-color: var(--ink); color: var(--ink); }
  .btn[aria-pressed="true"]:hover { background: var(--ink); color: var(--panel); }
  .btn:focus-visible, input[type=range]:focus-visible, .pr:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
  .views .btn, #nav .btn { background: var(--panel); backdrop-filter: none; -webkit-backdrop-filter: none; }
  .views .btn:hover, #nav .btn:hover { background: var(--ink); color: var(--panel); }
  .speed { border: 1.5px solid var(--ink); border-radius: 0; }
  .speed button { border: 0; }
  .speed button + button { border-left: 1.5px solid var(--ink); }
  #navHint { color: var(--ink); }
  #tip { background: var(--panel); border: 1.5px solid var(--ink); border-radius: 0; color: var(--ink); }
  #tip b, #toast b { color: var(--ink); background: var(--sulfur); padding: 0 4px; font-weight: 600; }
  #dataPanel h2, #popPanel h2 { color: var(--ink); font: 600 13px/1.3 Barlow, system-ui, sans-serif; letter-spacing: 0; text-transform: none; }
  .stat b { font: 800 26px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; }
  .status { border-top: 1.5px solid var(--ink); }
  .status .pill { background: rgba(20, 17, 15, .1); color: var(--ink); border-radius: 0; }
  .status .pill.on { background: var(--evac); }
  #popHead, #popDetail p { color: var(--ink); }
  #popList { scrollbar-color: rgba(20, 17, 15, .45) transparent; }
  #popDetail { border: 1.5px solid var(--ink); border-radius: 0; background: transparent; }
  #popDetail h3 { font: 800 22px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; text-transform: uppercase; }
  #popDetail .b span { color: var(--ink); }
  #popDetail .b i { background: var(--sulfur); border: 1px solid var(--ink); border-bottom: 0; border-radius: 0; }
  #popDetail .b.fut i { background: rgba(20, 17, 15, .12); }
  .pg { color: var(--ink); font: 600 11.5px/1.3 Barlow, system-ui, sans-serif; letter-spacing: .02em; text-transform: none; border-bottom: 1px solid var(--line); padding-bottom: 2px; }
  .pr { border-radius: 0; }
  .pr:hover { background: rgba(20, 17, 15, .08); }
  .pr.sel { background: var(--sulfur); }
  .pr .v { color: var(--ink); }
  .pr .c { background: rgba(20, 17, 15, .22); }
  .pr svg polyline { stroke: rgba(20, 17, 15, .3); }
  .pr svg .known, .pr svg .cur { stroke: var(--ink); }
  #date { color: var(--ink); }
  #time { color: var(--muted); font-weight: 600; }
  #capTitle { font: 600 18px/1.25 Spectral, Georgia, serif; }
  #capText { color: var(--ink); }
  #capSrc::before { color: var(--muted); }
  #ticks i { background: var(--ink); opacity: .7; border-radius: 0; }
  #ticks i.evac { background: var(--evac); opacity: 1; }
  input[type=range] { background: linear-gradient(90deg, var(--ink) var(--p, 0%), rgba(20, 17, 15, .22) var(--p, 0%)); border-radius: 0; }
  input[type=range]::-webkit-slider-thumb { background: var(--sulfur); border: 2px solid var(--ink); }
  input[type=range]::-moz-range-thumb { background: var(--sulfur); border: 2px solid var(--ink); }
  dialog { border: 2px solid var(--ink); border-radius: 0; }
  dialog::backdrop { background: rgba(20, 17, 15, .5); }
  .dlg { font: 400 16.5px/1.5 Spectral, Georgia, serif; }
  .dlg h2 { text-transform: uppercase; font-size: 34px; }
  .dlg h3 { color: var(--ink); font: 800 22px/1 'Barlow Condensed', 'Arial Narrow', sans-serif; letter-spacing: 0; border-bottom: 2px solid var(--ink); padding-bottom: 6px; margin-top: 24px; }
  .dlg ul, .dlg a { color: var(--ink); }
  .dlg li { margin: 6px 0; }
""" + h[i:]
a = h.index("function drawChart"); b = h.index("\n}\n", a)
seg = h[a:b]
for x, y in [("'rgba(255,255,255,.08)'", "'rgba(20,17,15,.12)'"), ("'#e6c55a'", "'#efc530'"), ("'rgba(230,197,90,.55)'", "'rgba(20,17,15,.6)'"),
             ("'rgba(255,255,255,.18)'", "'rgba(20,17,15,.16)'"), ("'rgba(255,255,255,.55)'", "'rgba(20,17,15,.7)'"), ("'rgba(255,255,255,.75)'", "'rgba(20,17,15,.85)'"),
             ("'#fff'", "'#14110f'")]:
    assert x in seg, x; seg = seg.replace(x, y)
h = h[:a] + seg + h[b:]
open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
