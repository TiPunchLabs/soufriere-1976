"""Sea pass: real EMODnet bathymetry in both relief grids, land-masked sea surface (no more grey veil over
low land), shoreline-only foam, trade-wind swell sheltered in the lee of the islands.

argv: in.html out.html bathy.tif
"""
import base64, gzip, json, math, re, sys
import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT, TIF = sys.argv[1:4]
h = open(SRC, encoding="utf-8").read()
LAT0, LON0, KLAT = 16.04498, -61.66389, 110.60
KLON = 111.32 * math.cos(math.radians(16.045))
B = dict(lon0=-61.95, lon1=-60.90, lat0=15.75, lat1=16.60)   # EMODnet extract
MAXD = 450.0   # sea floor of the mesh is clamped here (encoding floor is -500 m)


def rep(old, new, count=1):
    global h
    n = h.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]!r}"
    h = h.replace(old, new)


bat = np.array(Image.open(TIF)).astype(np.float64)
bat = ndimage.gaussian_filter(bat, 0.8)
BH, BW = bat.shape


def decode(g):
    sc = g.get("s", 20)
    d = np.frombuffer(gzip.decompress(base64.b64decode(g["b64"])), "<u2").reshape(g["h"], g["w"]).astype(np.int64)
    return (np.cumsum(d, axis=1) & 0xffff) / sc - 500.0, sc


def encode(a, sc):
    q = np.round((a + 500.0) * sc).astype(np.int64)
    assert q.min() >= 0 and q.max() < 65536
    d = np.diff(q, axis=1, prepend=0).astype(np.int16)
    return base64.b64encode(gzip.compress(d.astype("<i2").tobytes(), 9)).decode()


def with_bathy(g, name):
    a, sc = decode(g)
    xs = np.linspace(g["x0"], g["x1"], g["w"]) / KLON + LON0
    ys = np.linspace(g["yTop"], g["yBot"], g["h"]) / KLAT + LAT0
    cc = (xs - B["lon0"]) / (B["lon1"] - B["lon0"]) * BW - 0.5
    rr = (B["lat1"] - ys) / (B["lat1"] - B["lat0"]) * BH - 0.5
    R, C = np.meshgrid(rr, cc, indexing="ij")
    depth = -ndimage.map_coordinates(bat, [R, C], order=1, mode="nearest")
    sea = a < 0   # the IGN relief decides where the land is; EMODnet only gives the depth
    out = np.where(sea, -np.clip(depth, 1.0, MAXD), a)
    print(name, "sea cells %.0f%%" % (100 * sea.mean()), "median depth %.0f m" % np.median(-out[sea]),
          "EMODnet says land on %.1f%% of sea cells" % (100 * (depth[sea] <= 0).mean()))
    g["b64"] = encode(out, sc)


m = re.search(r'(<script type="application/json" id="dem">)(.*?)(</script>)', h, re.S)
dem = json.loads(m.group(2))
with_bathy(dem["region"], "region")
h = h[:m.start(2)] + json.dumps(dem, separators=(",", ":")) + h[m.end(2):]
m = re.search(r'(<script type="application/json" id="wide">)(.*?)(</script>)', h, re.S)
wide = json.loads(m.group(2))
with_bathy(wide["dem"], "wide")
h = h[:m.start(2)] + json.dumps(wide, separators=(",", ":")) + h[m.end(2):]

# ---------------------------------------------------------------- sea shader
a = h.index("    // Depth in metres from the embedded grids")
b = h.index("      gl_FragColor = vec4(mix(col, uFogC, vFog), 1.0);")
h = h[:a] + """    // Encoded depth from the embedded grids: 0 = land, sqrt(depth / 420 m) at sea; open ocean outside them
    float depthE(vec2 p) {
      vec2 uw = (p - uGW.xy) / uGW.zw, ur = (p - uGR.xy) / uGR.zw;
      float d = 1.0;
      if (uw.x > 0.0 && uw.x < 1.0 && uw.y > 0.0 && uw.y < 1.0) {
        d = texture2D(uBathW, uw).r;
        float e = min(min(uw.x, 1.0 - uw.x), min(uw.y, 1.0 - uw.y));
        d = mix(1.0, d, smoothstep(0.0, 0.03, e));
      }
      if (ur.x > 0.02 && ur.x < 0.98 && ur.y > 0.02 && ur.y < 0.98) d = texture2D(uBathR, ur).r;
      return d;
    }
    void main() {
      vec2 p = vWPos.xz;
      float de = depthE(p);
      // No water surface over land: the relief shows through, and low ground cannot flicker against the sea
      if (de < 0.026) discard;
      float dm = de * de * 420.0;
      vec3 V = normalize(cameraPosition - vWPos);
      float dist = length(cameraPosition - vWPos);
      // Real depths (EMODnet): pale lagoons, turquoise shelf, deep blue beyond the drop-off
      vec3 col = mix(vec3(0.27, 0.70, 0.64), vec3(0.11, 0.52, 0.56), smoothstep(0.5, 9.0, dm));
      col = mix(col, vec3(0.045, 0.33, 0.47), smoothstep(7.0, 60.0, dm));
      col = mix(col, vec3(0.02, 0.15, 0.30), smoothstep(45.0, 400.0, dm));
      // Trade-wind swell from the east: weaker in the lee of land (1.5 and 4 km upwind) and in shallow lagoons
      float lee = min(smoothstep(0.02, 0.06, depthE(p + vec2(15.0, 0.0))), smoothstep(0.02, 0.06, depthE(p + vec2(40.0, 0.0))));
      float sea = (0.3 + 0.7 * lee) * (0.35 + 0.65 * smoothstep(1.0, 12.0, dm));
      // Crests run north-south and travel west; fine ripples fade with distance, the long pattern stays
      vec2 q = p * vec2(1.0, 0.4);
      float fine = 1.0 / (1.0 + dist * 0.012), mid = 1.0 / (1.0 + dist * 0.003);
      #define SWELL(P) (nz((P) * 1.5 + vec2(uT * 0.5, 0.0)) * 0.45 * fine + nz((P) * 0.45 + vec2(uT * 0.22, uT * 0.03)) * 0.6 * mid + nz((P) * 0.11 + vec2(uT * 0.08, 0.0)) * 0.35)
      float w0 = SWELL(q), e = 0.5;
      vec3 n = normalize(vec3((w0 - SWELL(q + vec2(e, 0.0))) * sea * 1.7, 1.0, (w0 - SWELL(q + vec2(0.0, e * 0.4))) * sea * 1.7));
      col *= uAmb * 1.25 + uLight * (0.8 + 0.45 * max(dot(n, normalize(uSunDir + vec3(0.0, 0.25, 0.0))), 0.0));
      col *= 1.0 + (w0 - 0.7) * 0.22 * sea;
      vec3 R = reflect(-V, n);
      vec3 skyR = mix(uHor, uTop, pow(clamp(R.y, 0.0, 1.0), 0.5));
      float fres = 0.03 + 0.42 * pow(1.0 - max(dot(n, V), 0.0), 4.0);
      col = mix(col, skyR * (0.35 + 0.65 * uDay), fres);
      col += uSunCol * pow(max(dot(R, uSunDir), 0.0), 260.0) * 1.1 * uDay * sea;
      // Foam only along the shoreline, stronger on the exposed side, fading when seen from afar
      float shore = 1.0 - smoothstep(0.03, 0.047, de);
      float foam = shore * (0.35 + 0.65 * nz(p * 2.6 + vec2(uT * 0.5, uT * 0.3))) * (0.35 + 0.65 * lee) / (1.0 + dist * 0.004);
      col = mix(col, vec3(0.92, 0.96, 0.95) * (uAmb + uLight), foam * 0.55);
""" + h[b:]
rep("""      gl_FragColor = vec4(mix(col, uFogC, vFog), 1.0);
      ${fragTail}
    }`,
}));""", """      gl_FragColor = vec4(mix(col, uFogC, vFog), 1.0);
      ${fragTail}
    }`,
  // Drawn slightly in front of the shallow sea floor, so lagoons a few metres deep stay stable from afar
  polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -6,
}));""")
rep("0.05, 1);\n", "0.02, 1);\n")   # thinner haze when zoomed far out
rep("  scene.fog.density = lerp(0.0036, 0.0043, day) + dark * 0.004;", "  scene.fog.density = lerp(0.0024, 0.0028, day) + dark * 0.004;")
rep("  if (h < 7) { out.copy(PAL.sand).lerp(PAL.wetSand, n3 * 0.5); return; }", "  if (h < 2.5) { out.copy(PAL.sand).lerp(PAL.wetSand, n3 * 0.5); return; }")
# Medium windows (e.g. 1024 x 722): keep the map visible between the panels
rep("  @media (max-height: 520px) and (min-width: 761px) {", """  @media (min-width: 761px) and (max-width: 1200px), (min-width: 761px) and (max-height: 780px) {
    #side { width: 250px; }
    #dataPanel .stats, #dataPanel .note { display: none; }
    #chart { height: 84px; }
    #nav { right: 282px; }
    #navHint { right: 328px; }
    #toast { right: 282px; }
    #caption { width: min(430px, calc(100vw - 300px)); padding: 10px 14px; }
    #capText { font-size: 12.5px; max-height: 24vh; overflow: auto; }
    #date { font-size: 21px; }
    h1 { font-size: 24px; }
    .subtitle { display: none; }
  }
  @media (max-height: 520px) and (min-width: 761px) {""")
rep("  html, body { margin: 0; height: 100%;", "  html, body { margin: 0; height: 100%; -webkit-user-select: none; user-select: none;")
rep("  #capText { margin: 0; color: #d9dfdc; font-size: 13.5px; }", "  #capText { margin: 0; color: #d9dfdc; font-size: 13.5px; }\n  #capText, #capSrc, .dlg { -webkit-user-select: text; user-select: text; }")

# ---------------------------------------------------------------- texts
m = re.search(r"      <li><b>Mer</b> :.*?</li>\n", h, re.S)
h = h[:m.start()] + ("      <li><b>Mer</b> : les fonds viennent du modèle bathymétrique EMODnet (environ 115 m de résolution), limités à 450 m "
                     "de profondeur dans le maillage ; la couleur de l’eau suit cette profondeur réelle. Le trait de côte reste celui du relief IGN. "
                     "La houle est schématique : elle vient de l’est comme les alizés dominants, s’affaiblit à l’abri des îles et dans les lagons ; "
                     "sa hauteur, l’écume du rivage et les reflets ne sont pas mesurés. L’état réel de la mer en 1976 n’est pas documenté ici.</li>\n") + h[m.end():]
rep("      <li>IGN — RGE ALTI® via la Géoplateforme", "      <li>EMODnet Bathymetry Consortium — modèle numérique de terrain bathymétrique, service WCS (couche emodnet:mean), consulté en novembre 2026 : <a href=\"https://emodnet.ec.europa.eu/en/bathymetry\" target=\"_blank\" rel=\"noopener\">emodnet.ec.europa.eu/en/bathymetry</a></li>\n      <li>IGN — RGE ALTI® via la Géoplateforme")
rep("~48 m elsewhere; synthetic sea floor. */", "~48 m elsewhere; sea floor from EMODnet bathymetry (clamped at -450 m). */")

open(OUT, "w", encoding="utf-8").write(h)
print("ok", len(h))
