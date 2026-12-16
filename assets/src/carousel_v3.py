#!/usr/bin/env python3
"""Carousel v3 ("wow"): ConceptBrief Studio screenshots + real concept constellation.

usage: carousel_v3.py OUT_DIR SHOTS_DIR CONSTELLATION_JSON
"""
import json, math, pathlib, subprocess, sys

OUT = pathlib.Path(sys.argv[1]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
SH = pathlib.Path(sys.argv[2]).resolve()
CONST = json.loads(pathlib.Path(sys.argv[3]).read_text())
HTML = OUT / "html"; HTML.mkdir(exist_ok=True)
NAME, ROLE = "Anass Hadri", "Élève ingénieur IA · INE"
REPO = "github.com/AnassHadri99/conceptbrief-ma"
W, H, TOTAL = 1080, 1350, 8

CSS = """
:root{--bg:#04060D;--text:#F3F5FB;--muted:#8E98B0;--dim:#56607A;--amber:#FFB938;--orange:#FF7A3D;--violet:#8B7CFF;
 --cyan:#3EE0D0;--blue:#6EA8FF;--lime:#B7F36B;--pink:#FF6FA0;--line:rgba(255,255,255,.10)}
*{margin:0;padding:0;box-sizing:border-box}
body{background:var(--bg);font-family:Inter,sans-serif;color:var(--text);-webkit-font-smoothing:antialiased}
.page{position:relative;width:1080px;height:1350px;overflow:hidden;background:var(--bg);page-break-after:always}
.aur{position:absolute;inset:0;pointer-events:none}
.dots{position:absolute;inset:0;opacity:.5;background-image:radial-gradient(rgba(255,255,255,.07) 1.2px,transparent 1.2px);background-size:30px 30px;
 -webkit-mask-image:radial-gradient(80% 70% at 50% 40%,#000,transparent)}
.chrome{position:absolute;left:80px;right:80px;top:64px;display:flex;justify-content:space-between;align-items:center;z-index:5;
 font:600 19px "JetBrains Mono";letter-spacing:.16em;color:var(--muted)}
.brand{display:flex;align-items:center;gap:14px;color:var(--text)}
.orb{border-radius:50%;background:radial-gradient(circle at 32% 30%,#FFF0C4,var(--amber) 38%,var(--orange) 75%,#9C3B10);box-shadow:0 0 30px rgba(255,185,56,.6)}
.foot{position:absolute;left:80px;right:80px;bottom:56px;display:flex;justify-content:space-between;align-items:center;z-index:5;font-size:22px;color:var(--muted)}
.foot b{color:var(--text)} .swipe{font:600 19px "JetBrains Mono";letter-spacing:.14em;color:var(--amber)}
.k{font:600 21px "JetBrains Mono";letter-spacing:.2em;text-transform:uppercase;color:var(--amber)}
.h{font-family:"Inter Display",Inter;font-weight:800;letter-spacing:-.045em;line-height:.98}
.g{background:linear-gradient(100deg,#FFE08A,var(--amber) 35%,var(--orange) 80%);-webkit-background-clip:text;background-clip:text;color:transparent}
.gv{background:linear-gradient(100deg,#B9B0FF,var(--violet) 40%,var(--cyan));-webkit-background-clip:text;background-clip:text;color:transparent}
.m{color:var(--muted)}
.shot{display:block;border-radius:26px;box-shadow:0 60px 140px rgba(0,0,0,.7),0 0 0 1px rgba(255,255,255,.12),0 0 120px rgba(139,124,255,.18)}
.real{font:500 17px "JetBrains Mono";color:var(--muted);letter-spacing:.04em;display:flex;align-items:center;gap:10px}
.real i{width:9px;height:9px;border-radius:50%;background:#3EE07A;box-shadow:0 0 10px #3EE07A}
.chip{font:600 17px "JetBrains Mono";letter-spacing:.08em;padding:8px 14px;border-radius:10px}
.glass{background:linear-gradient(180deg,rgba(255,255,255,.08),rgba(255,255,255,.02));border:1px solid var(--line);border-radius:26px;backdrop-filter:blur(10px)}
.callout{position:absolute;display:flex;align-items:center;gap:14px;z-index:6}
.callout .n{width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:800 24px Inter;color:#1B1203;
 background:linear-gradient(135deg,#FFE08A,var(--orange));box-shadow:0 0 0 8px rgba(255,185,56,.18),0 10px 30px rgba(0,0,0,.5)}
.callout .t{font:700 26px Inter;background:rgba(4,6,13,.85);border:1px solid rgba(255,185,56,.4);padding:10px 16px;border-radius:14px}
"""

LANGC = {"fr": "#8B7CFF", "en": "#6EA8FF", "es": "#3EE0D0", "de": "#B7F36B", "it": "#FF6FA0", "pt": "#FFB938"}


def aurora(a="139,124,255", b="255,185,56", c="62,224,208", pos=("20% 15%", "80% 70%", "90% 10%")):
    return (f'<div class="aur" style="background:radial-gradient(45% 35% at {pos[0]},rgba({a},.30),transparent 70%),'
            f'radial-gradient(45% 40% at {pos[1]},rgba({b},.22),transparent 70%),radial-gradient(35% 30% at {pos[2]},rgba({c},.16),transparent 70%)"></div><div class="dots"></div>')


def page(n, inner, aur=None, last=False):
    right = '<span class="swipe">GLISSEZ →</span>' if not last else '<span class="swipe">● OPEN SOURCE</span>'
    return f"""<section class="page">{aur or aurora()}
<div class="chrome"><div class="brand"><i class="orb" style="width:18px;height:18px"></i>CONCEPTBRIEF</div><div>{n:02d} / {TOTAL:02d}</div></div>
{inner}
<div class="foot"><div><b>{NAME}</b> · {ROLE}</div>{right}</div></section>"""


def img(name):
    return (SH / name).as_uri()


S = []
# 1 HOOK -----------------------------------------------------------------------
S.append(page(1, f"""
<div style="position:absolute;left:80px;top:170px;right:80px;z-index:4">
 <div class="k">Next-Concept Modeling</div>
 <div class="h" style="font-size:118px;margin-top:26px">Une IA qui lit<br>des <span class="g">idées</span>,<br><span class="m">pas des mots.</span></div>
</div>
<div style="position:absolute;left:110px;top:690px;width:1400px;transform:perspective(2600px) rotateY(-16deg) rotateX(6deg);transform-origin:left top;z-index:3">
 <img class="shot" src="{img('audit.png')}" style="width:1400px">
</div>
<div style="position:absolute;left:0;right:0;bottom:0;height:200px;background:linear-gradient(transparent,var(--bg) 80%);z-index:4"></div>
""", aurora(pos=("15% 10%", "75% 75%", "95% 40%"))))

# 2 PROBLEM -------------------------------------------------------------------
floats = [("Zwölf Kabel haben einen schlechten Crimp.", "de", -4, 70, 560),
          ("Le connecteur est cassé sur deux faisceaux.", "fr", 3, 190, 690),
          ("The parts are in quarantine.", "en", -2, 110, 820),
          ("Faltan terminales en el almacén.", "es", 4, 330, 940)]
fl = "".join(f'<div class="glass" style="position:absolute;left:{x}px;top:{y}px;transform:rotate({r}deg);padding:22px 28px;display:flex;gap:18px;align-items:center;font-size:32px;font-weight:600;box-shadow:0 30px 70px rgba(0,0,0,.5)"><span class="chip" style="color:{LANGC[l]};background:{LANGC[l]}22;border:1px solid {LANGC[l]}66">{l.upper()}</span>{t}</div>' for t, l, r, x, y in floats)
S.append(page(2, f"""
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">Le problème</div>
 <div class="h" style="font-size:96px;margin-top:24px">1 usine.<br>4 langues.<br><span class="g">0 rapport lisible.</span></div>
</div>
{fl}
<div style="position:absolute;left:80px;right:80px;top:1090px;font-size:30px;line-height:1.4" class="m">Équipes internationales, notes de fin de poste dans toutes les langues. <span style="color:var(--text)">Le manager, lui, doit tout relire.</span></div>
""", aurora("62,224,208", "255,111,160", "139,124,255", ("85% 20%", "15% 80%", "50% 50%"))))

# 3 PRODUCT HERO with callouts -------------------------------------------------
S.append(page(3, f"""
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">La solution</div>
 <div class="h" style="font-size:92px;margin-top:22px">ConceptBrief <span class="g">Studio.</span></div>
 <div style="font-size:32px;margin-top:22px" class="m">Note brute en entrée. Synthèse sourcée en sortie.</div>
</div>
<div style="position:absolute;left:40px;top:470px;width:1000px">
 <img class="shot" src="{img('audit.png')}" style="width:1000px;border-radius:18px">
</div>
<div style="position:absolute;left:40px;right:40px;top:1120px;display:grid;grid-template-columns:1fr 1.05fr 1.15fr;gap:14px">
 <div class="callout" style="position:static"><div class="n">1</div><div class="t" style="font-size:23px">Note multilingue</div></div>
 <div class="callout" style="position:static"><div class="n">2</div><div class="t" style="font-size:23px">Espace des concepts</div></div>
 <div class="callout" style="position:static"><div class="n">3</div><div class="t" style="font-size:23px">Synthèse sourcée</div></div>
</div>
<div style="position:absolute;left:80px;bottom:120px" class="real"><i></i>Capture réelle · rapport « Quality audit · Lot 2381 »</div>
"""))

# 4 CONCEPT SPACE zoom ----------------------------------------------------------
S.append(page(4, f"""
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">Sous le capot</div>
 <div class="h" style="font-size:88px;margin-top:22px">Chaque point =<br>le <span class="gv">sens</span> d'une phrase.</div>
</div>
<div style="position:absolute;left:80px;top:560px;width:380px;font-size:28px;line-height:1.4" class="m">
 Chaque phrase devient un <span style="color:var(--text)">vecteur de 1024 dimensions</span>.<br><br>
 Le modèle choisit <span style="color:var(--text)">les idées à garder</span>, puis les relie à la synthèse <span class="g" style="font-weight:700">A → E</span>.
</div>
<div style="position:absolute;left:500px;top:470px;width:520px">
 <img class="shot" src="{img('maint-en_space_crop.png')}" style="width:520px;border-radius:20px">
</div>
<div style="position:absolute;left:80px;bottom:120px" class="real"><i></i>Capture réelle · rapport « Maintenance · Line 4 » (ES, FR, EN)</div>
""", aurora(pos=("70% 55%", "80% 20%", "10% 80%"))))

# 5 CONSTELLATION (real data) ------------------------------------------------------
pts = CONST["points"]
cx0, cy0, sc = 540, 790, 430
concepts = list(dict.fromkeys(p["concept"] for p in pts))
# Figure layout: concept centroids spread by rank (keeps their order on each PCA axis),
# each translation kept at its real offset from its centroid.
_cent = {c: [sum(p["xyz"][k] for p in pts if p["concept"] == c) / 6 for k in (0, 1)] for c in dict.fromkeys(p["concept"] for p in pts)}
_names = list(_cent)
_rx = {c: r for r, c in enumerate(sorted(_names, key=lambda c: _cent[c][0]))}
_ry = {c: r for r, c in enumerate(sorted(_names, key=lambda c: _cent[c][1]))}
def proj(p):
    c = p["concept"]; n = len(_names) - 1
    bx, by = 170 + _rx[c] / n * 740, 520 + _ry[c] / n * 500
    dx, dy = (p["xyz"][0] - _cent[c][0]) * 900, (p["xyz"][1] - _cent[c][1]) * 600
    return bx + dx, by + dy, 1.0
svg = [f'<svg width="1080" height="1350" style="position:absolute;inset:0"><defs><filter id="gl"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
       '<radialGradient id="ha"><stop offset="0" stop-color="#FFB938" stop-opacity=".35"/><stop offset="1" stop-color="#FFB938" stop-opacity="0"/></radialGradient></defs>']
labels = []
for c in concepts:
    P = [proj(p) for p in pts if p["concept"] == c]
    mx = sum(x for x, _, _ in P) / len(P); my = sum(y for _, y, _ in P) / len(P)
    svg.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="80" fill="url(#ha)"/>')
    for (x, y, f), p in zip(P, [p for p in pts if p["concept"] == c]):
        svg.append(f'<line x1="{mx:.0f}" y1="{my:.0f}" x2="{x:.0f}" y2="{y:.0f}" stroke="rgba(255,255,255,.22)" stroke-width="1.2"/>')
    for (x, y, f), p in zip(P, [p for p in pts if p["concept"] == c]):
        svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{9*f:.1f}" fill="{LANGC[p["lang"]]}" filter="url(#gl)"/>')
    svg.append(f'<circle cx="{mx:.0f}" cy="{my:.0f}" r="7" fill="#FFF3D0" filter="url(#gl)"/>')
    labels.append((mx, my, c))
FR = {"Machine down": "Machine en panne", "Part replaced": "Pièce remplacée", "Waiting for spare part": "Pièce attendue",
      "Line restarted": "Ligne redémarrée", "Overheating": "Surchauffe", "Parts in quarantine": "Quarantaine",
      "Stock shortage": "Rupture de stock", "Production lost": "Production perdue"}
for mx, my, c in labels:
    svg.append(f'<text x="{mx:.0f}" y="{my-48:.0f}" text-anchor="middle" style="font:700 22px Inter;fill:#F3F5FB;paint-order:stroke;stroke:#04060D;stroke-width:6px">{FR[c]}</text>')
svg.append("</svg>")
legend = "".join(f'<span style="display:flex;align-items:center;gap:8px"><i style="width:12px;height:12px;border-radius:50%;background:{c};box-shadow:0 0 10px {c}"></i>{l.upper()}</span>' for l, c in LANGC.items())
nn = int(round(CONST["nearest_neighbour_same_concept"] * len(pts)))
S.append(page(5, f"""
{''.join(svg)}
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">La preuve</div>
 <div class="h" style="font-size:84px;margin-top:22px">Même idée. 6 langues.<br><span class="g">Même point.</span></div>
</div>
<div style="position:absolute;left:80px;right:80px;top:1090px;display:flex;justify-content:space-between;align-items:flex-end">
 <div><div style="display:flex;align-items:baseline;gap:18px"><div class="h g" style="font-size:80px">{nn}/{len(pts)}</div><div style="font-size:22px;line-height:1.3" class="m">phrases retrouvent<br>leur concept</div></div></div>
 <div style="display:flex;gap:16px;font:600 16px 'JetBrains Mono';color:var(--muted);flex-wrap:wrap;width:430px;justify-content:flex-end">{legend}</div>
</div>
<div style="position:absolute;left:80px;bottom:120px" class="real"><i></i>Données réelles · 8 phrases d'usine × 6 langues · encodeur SONAR</div>
""", aurora(pos=("50% 55%", "15% 20%", "90% 85%"))))

# 6 BRIEF zoom ------------------------------------------------------------------
S.append(page(6, f"""
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">Le résultat</div>
 <div class="h" style="font-size:88px;margin-top:22px">En français.<br><span class="g">Chaque ligne prouvée.</span></div>
</div>
<div style="position:absolute;left:130px;top:490px;width:800px;transform:perspective(2000px) rotateY(-8deg);transform-origin:left center">
 <img class="shot" src="{img('audit_brief_crop.png')}" style="width:800px">
</div>
<div style="position:absolute;left:80px;bottom:120px" class="real"><i></i>Capture réelle · chaque ligne renvoie à la phrase d'origine et à sa langue</div>
""", aurora("255,185,56", "255,122,61", "139,124,255", ("70% 50%", "20% 80%", "10% 20%"))))

# 7 NUMBERS ---------------------------------------------------------------------
stats = [(f"{nn}/{len(pts)}", "phrases rangées dans le bon concept, 6 langues"), ("5/5", "lignes de synthèse reliées à leur source"),
         ("< 10 s", "par rapport, sur CPU, sans GPU"), ("200", "langues comprises par l'encodeur SONAR")]
st = "".join(f'<div class="glass" style="padding:34px 34px"><div class="h g" style="font-size:96px">{a}</div><div style="font-size:25px;margin-top:10px;line-height:1.3" class="m">{b}</div></div>' for a, b in stats)
S.append(page(7, f"""
<div style="position:absolute;left:80px;top:170px;right:80px">
 <div class="k">En chiffres</div>
 <div class="h" style="font-size:88px;margin-top:22px">Mesuré,<br><span class="g">pas promis.</span></div>
</div>
<div style="position:absolute;left:80px;right:80px;top:520px;display:grid;grid-template-columns:1fr 1fr;gap:24px">{st}</div>
<div style="position:absolute;left:80px;bottom:120px" class="real"><i></i>Mesures sur la démo · détails et notebooks sur GitHub</div>
"""))

# 8 CTA -------------------------------------------------------------------------
stack = ["Python", "PyTorch", "SONAR", "Large Concept Models", "NLLB", "FastAPI"]
S.append(page(8, f"""
<div style="position:absolute;left:0;right:0;top:220px;display:flex;justify-content:center;gap:40px;align-items:center">
 <i class="orb" style="width:90px;height:90px"></i><i class="orb" style="width:150px;height:150px"></i><i class="orb" style="width:110px;height:110px"></i>
</div>
<div style="position:absolute;left:80px;right:80px;top:470px;text-align:center">
 <div class="h" style="font-size:96px">Le code est<br><span class="g">open source.</span></div>
 <div class="glass" style="display:inline-flex;margin-top:56px;padding:26px 38px;font:600 30px 'JetBrains Mono';gap:16px"><span style="color:var(--amber)">→</span>{REPO}</div>
 <div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:40px">{''.join(f'<span class="chip" style="color:var(--text);border:1px solid var(--line);background:rgba(255,255,255,.04)">{s}</span>' for s in stack)}</div>
 <div style="font-size:32px;margin-top:70px;line-height:1.4" class="m">Industrie, qualité, IA :<br><span style="color:var(--text)">parlons-en en commentaire.</span></div>
</div>
<div style="position:absolute;left:80px;right:80px;bottom:120px;text-align:center;font:15px 'JetBrains Mono';color:var(--dim)">Démo de recherche · modèles SONAR et NLLB sous licence non commerciale</div>
""", aurora(pos=("50% 25%", "20% 85%", "85% 80%")), last=True))

doc = lambda body, w, h: f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}@page{{size:{w}px {h}px;margin:0}}</style></head><body>{body}</body></html>'
CH = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=2",
      "--virtual-time-budget=4000", "--allow-file-access-from-files"]
for i, s in enumerate(S, 1):
    f = HTML / f"v3_{i:02d}.html"; f.write_text(doc(s, W, H))
    subprocess.run(CH + [f"--window-size={W},{H}", f"--screenshot={OUT / f'carousel-{i:02d}.png'}", f.as_uri()], check=True, capture_output=True)

# cover 1200x627
cover = f"""<section class="page" style="width:1200px;height:627px">{aurora(pos=("15% 20%", "80% 80%", "95% 10%"))}
<div style="position:absolute;left:64px;top:150px;width:520px;z-index:3">
 <div class="k" style="font-size:16px">Next-Concept Modeling</div>
 <div class="h" style="font-size:68px;margin-top:18px">Une IA qui lit des <span class="g">idées</span>, pas des mots.</div>
 <div style="font-size:19px;margin-top:22px" class="m"><b style="color:var(--text)">{NAME}</b> · {ROLE}</div>
</div>
<div style="position:absolute;left:590px;top:70px;width:1000px;transform:perspective(2000px) rotateY(-22deg) rotateX(6deg);transform-origin:left top">
 <img class="shot" src="{img('audit.png')}" style="width:1000px"></div></section>"""
(HTML / "cover.html").write_text(doc(cover, 1200, 627))
subprocess.run(CH + ["--window-size=1200,627", f"--screenshot={OUT / 'cover-linkedin.png'}", (HTML / "cover.html").as_uri()], check=True, capture_output=True)

from PIL import Image
ims = [Image.open(OUT / f"carousel-{i:02d}.png").convert("RGB") for i in range(1, TOTAL + 1)]
ims[0].save(OUT / "carousel-conceptbrief.pdf", save_all=True, append_images=ims[1:], resolution=144, quality=92)
print("ok")
