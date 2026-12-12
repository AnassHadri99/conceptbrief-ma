#!/usr/bin/env python3
"""Generate ConceptBrief-MA visuals as HTML, then render with headless Chrome."""
import pathlib, subprocess, sys

OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "/home/user/build/out")
OUT.mkdir(parents=True, exist_ok=True)
HTML = OUT / "html"; HTML.mkdir(exist_ok=True)

NAME = "Anass Hadri"
ROLE = "Élève ingénieur IA · INE"
REPO = "github.com/AnassHadri99/conceptbrief-ma"

CSS = r"""
:root{
  --bg:#080C17; --bg2:#0E1424; --panel:#121A2E; --line:rgba(255,255,255,.09);
  --text:#EEF2F8; --muted:#8C96AD; --dim:#5A647C;
  --amber:#F6B93B; --amber2:#FF8A3D; --fr:#7EA6FF; --zi:#FF7A9A; --ar:#3FD8C4;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{background:var(--bg)}
body{font-family:"Inter","Inter Display","Noto Sans Arabic",sans-serif;color:var(--text);-webkit-font-smoothing:antialiased}
.ar{font-family:"Noto Sans Arabic","Inter",sans-serif;direction:rtl;unicode-bidi:isolate}
.mono{font-family:"JetBrains Mono",monospace}
.disp{font-family:"Inter Display","Inter",sans-serif;letter-spacing:-.025em}
.page{position:relative;overflow:hidden;background:
  radial-gradient(1200px 700px at 85% -10%, rgba(246,185,59,.13), transparent 60%),
  radial-gradient(900px 700px at -10% 110%, rgba(63,216,196,.10), transparent 60%),
  radial-gradient(140% 120% at 90% 0%, transparent 0%, rgba(8,12,23,.55) 45%, var(--bg) 80%),
  url("data:image/svg+xml;utf8,PATTERN"),
  var(--bg);}
.zellige{display:none}
.amber{color:var(--amber)}
.grad{background:linear-gradient(92deg,var(--amber),var(--amber2));-webkit-background-clip:text;background-clip:text;color:transparent}
.orb{border-radius:50%;background:radial-gradient(circle at 32% 30%,#FFE3A1 0%,var(--amber) 38%,var(--amber2) 78%,#B34A12 100%);
  box-shadow:0 0 40px rgba(246,185,59,.45),0 0 120px rgba(255,138,61,.25), inset 0 -6px 14px rgba(0,0,0,.25)}
.tok{display:inline-block;font-family:"JetBrains Mono",monospace;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.04);
  color:#AEB6C8;border-radius:8px;padding:6px 10px;margin:4px;font-size:22px}
.chip{display:inline-flex;align-items:center;gap:10px;font-family:"JetBrains Mono",monospace;font-size:20px;letter-spacing:.08em;
  text-transform:uppercase;padding:8px 16px;border-radius:999px;border:1px solid var(--line);color:var(--muted)}
.dot{width:10px;height:10px;border-radius:50%;display:inline-block}

/* slide chrome */
.slide{width:1080px;height:1350px;padding:84px 88px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;font-family:"JetBrains Mono",monospace;font-size:20px;letter-spacing:.14em;color:var(--muted);text-transform:uppercase;position:relative;z-index:2}
.top .brand{display:flex;align-items:center;gap:14px;color:var(--text)}
.top .brand i{width:16px;height:16px}
.bottom{margin-top:auto;display:flex;justify-content:space-between;align-items:center;position:relative;z-index:2;
  padding-top:28px;border-top:1px solid var(--line);font-size:22px;color:var(--muted)}
.bottom b{color:var(--text);font-weight:600}
.swipe{font-family:"JetBrains Mono",monospace;font-size:20px;letter-spacing:.12em;color:var(--amber)}
.body{position:relative;z-index:2;flex:1;display:flex;flex-direction:column}
.kicker{font-family:"JetBrains Mono",monospace;font-size:22px;letter-spacing:.16em;text-transform:uppercase;color:var(--amber);margin-bottom:26px}
h1{font-family:"Inter Display","Inter";font-weight:700;letter-spacing:-.035em;line-height:1.02}
h2{font-family:"Inter Display","Inter";font-weight:700;letter-spacing:-.03em;line-height:1.06;font-size:76px}
.card{background:linear-gradient(180deg,rgba(255,255,255,.055),rgba(255,255,255,.02));border:1px solid var(--line);border-radius:28px}
.cap{font-family:"JetBrains Mono",monospace;font-size:18px;letter-spacing:.06em;color:var(--dim)}
"""

import math
def _pattern(s=120, color="#F6B93B", op=0.10):
    c=s/2; r=s*0.34
    def sq(rot):
        return " ".join(f"{c+r*math.cos(math.radians(rot+45+90*k)):.1f},{c+r*math.sin(math.radians(rot+45+90*k)):.1f}" for k in range(4))
    svg=(f"<svg xmlns='http://www.w3.org/2000/svg' width='{s}' height='{s}'><g fill='none' stroke='{color}' stroke-opacity='{op}' stroke-width='1.3'>"
         f"<polygon points='{sq(0)}'/><polygon points='{sq(45)}'/><circle cx='{c}' cy='{c}' r='{r*0.42:.1f}'/>"
         f"<path d='M0 0 L{s*.16:.1f} {s*.16:.1f} M{s} 0 L{s*.84:.1f} {s*.16:.1f} M0 {s} L{s*.16:.1f} {s*.84:.1f} M{s} {s} L{s*.84:.1f} {s*.84:.1f}'/></g></svg>")
    return svg.replace("<","%3C").replace(">","%3E").replace("#","%23")
CSS = CSS.replace("PATTERN", _pattern())

def zellige(opacity=.07, size=120, color="#F6B93B"):
    # original geometric pattern: interlaced 8-point stars (two rotated squares) + octagon grid
    s = size; c = s/2; r = s*0.34
    import math
    def sq(rot):
        pts = []
        for k in range(4):
            a = math.radians(rot + 45 + 90*k)
            pts.append(f"{c + r*math.cos(a):.1f},{c + r*math.sin(a):.1f}")
        return " ".join(pts)
    return ""
    return f'''<svg class="zellige" style="opacity:{opacity}" xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
<defs><pattern id="z" width="{s}" height="{s}" patternUnits="userSpaceOnUse">
<g fill="none" stroke="{color}" stroke-width="1.3">
<polygon points="{sq(0)}"/><polygon points="{sq(45)}"/>
<circle cx="{c}" cy="{c}" r="{r*0.42:.1f}"/>
<path d="M0 0 L{s*0.16:.1f} {s*0.16:.1f} M{s} 0 L{s*0.84:.1f} {s*0.16:.1f} M0 {s} L{s*0.16:.1f} {s*0.84:.1f} M{s} {s} L{s*0.84:.1f} {s*0.84:.1f}"/>
</g></pattern>
<radialGradient id="fade" cx="80%" cy="15%" r="90%"><stop offset="0" stop-color="#fff"/><stop offset=".75" stop-color="#fff" stop-opacity="0"/></radialGradient>
<mask id="m"><rect width="100%" height="100%" fill="url(#fade)"/></mask></defs>
<rect width="100%" height="100%" fill="url(#z)" mask="url(#m)"/></svg>'''

def doc(body, w, h, extra=""):
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{CSS}
@page{{size:{w}px {h}px;margin:0}} .page{{width:{w}px;height:{h}px}} {extra}</style></head><body>{body}</body></html>"""

def slide(n, total, inner, swipe=True, zop=.06):
    right = '<span class="swipe">GLISSEZ →</span>' if swipe else '<span class="swipe">● CONCEPTBRIEF-MA</span>'
    return f"""<section class="page slide">{zellige(zop)}
<div class="top"><div class="brand"><i class="orb"></i>ConceptBrief-MA</div><div>{n:02d} / {total:02d}</div></div>
<div class="body">{inner}</div>
<div class="bottom"><div><b>{NAME}</b> · {ROLE}</div>{right}</div></section>"""

TOTAL = 8
S = []

# 1 HOOK -------------------------------------------------------------------
toks = "La ▁sert isse use ▁wa 9 fa ▁45 ▁d 9 i 9 a ▁ب دل نا".split()
S.append(slide(1, TOTAL, f"""
<div style="margin-top:70px" class="kicker">Next-Concept Modeling</div>
<h1 style="font-size:84px;color:var(--muted);font-weight:600">Les LLM prédisent<br>le prochain <span style="text-decoration:line-through;text-decoration-thickness:5px;text-decoration-color:rgba(255,255,255,.35)">mot</span>.</h1>
<h1 style="font-size:112px;margin-top:34px">Mon modèle<br>prédit la prochaine <span class="grad">idée.</span></h1>
<div style="margin-top:auto;margin-bottom:56px;display:flex;align-items:center;gap:26px">
  <div style="width:430px;line-height:1.1">{''.join(f'<span class="tok" style="font-size:19px;opacity:{0.35+0.04*i:.2f}">{t}</span>' for i,t in enumerate(toks))}</div>
  <svg width="110" height="40" viewBox="0 0 110 40"><path d="M0 20 H96 M84 8 L100 20 L84 32" stroke="#F6B93B" stroke-width="3" fill="none" stroke-linecap="round"/></svg>
  <div style="display:flex;align-items:center;gap:22px">
    <i class="orb" style="width:70px;height:70px"></i><i class="orb" style="width:92px;height:92px"></i><i class="orb" style="width:62px;height:62px"></i>
  </div>
</div>
<div style="font-size:34px;line-height:1.35;color:var(--muted);max-width:820px;margin-bottom:20px">
  Appliqué aux rapports d'usine marocains écrits en <span style="color:var(--text)">darija, arabizi et français.</span></div>
"""))

# 2 PROBLEM ----------------------------------------------------------------
S.append(slide(2, TOTAL, f"""
<div style="margin-top:40px" class="kicker">Le terrain</div>
<h2>À l'usine, on écrit<br>comme on parle.</h2>
<div class="card" style="margin-top:60px;padding:46px 48px;transform:rotate(-1.2deg);box-shadow:0 30px 80px rgba(0,0,0,.45)">
  <div class="cap" style="margin-bottom:22px">RAPPORT ÉQUIPE NUIT · LIGNE 2 · 03:40</div>
  <div style="font-size:40px;line-height:1.55;font-weight:500">
    <span style="color:var(--fr)">Rapport équipe nuit, L2.</span>
    <span style="color:var(--fr)">La sertisseuse</span> <span style="color:var(--zi)">wa9fa.</span>
    <span style="color:var(--zi)">wa9fna 45 d9i9a.</span>
    <span class="ar" style="color:var(--ar);font-size:42px">بدلنا البييس.</span>
    <span style="color:var(--zi)">Lmochkil mazal, kantsennaw</span> <span style="color:var(--fr)">lpiece de rechange.</span>
  </div>
</div>
<div style="display:flex;gap:16px;margin-top:56px;flex-wrap:wrap">
  <span class="chip"><i class="dot" style="background:var(--fr)"></i>Français</span>
  <span class="chip"><i class="dot" style="background:var(--zi)"></i>Arabizi</span>
  <span class="chip"><i class="dot" style="background:var(--ar)"></i>Arabe</span>
</div>
<div style="display:flex;gap:0;margin-top:64px">
  {''.join(f'<div style="flex:1;border-left:1px solid var(--line);padding-left:26px"><div class="disp" style="font-size:96px;font-weight:700">{n}</div><div style="font-size:26px;color:var(--muted)">{l}</div></div>' for n,l in [("3","langues"),("2","alphabets"),("1","seul rapport")])}
</div>
"""))

# 3 TOKEN vs CONCEPT --------------------------------------------------------
tok3 = "Rap port ▁équipe ▁nuit , ▁L 2 . ▁La ▁sert isse use ▁wa 9 fa . ▁wa 9 f na ▁45 ▁d 9 i 9 a . ▁ب دل نا ▁ال بي يس . ▁L moch kil ▁ma zal , ▁kan ts enn aw ▁l piece ▁de ▁rech ange .".split()
concepts = ["Rapport de nuit, L2", "Sertisseuse à l'arrêt", "45 min d'arrêt", "Pièce remplacée", "Panne persistante, pièce attendue"]
S.append(slide(3, TOTAL, f"""
<div style="margin-top:40px" class="kicker">L'idée clé</div>
<h2>Penser en idées,<br><span class="grad">pas en mots.</span></h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:64px;flex:1;margin-bottom:40px">
  <div class="card" style="padding:36px 30px;display:flex;flex-direction:column">
    <div class="cap" style="color:var(--muted)">LLM CLASSIQUE</div>
    <div class="disp" style="font-size:60px;font-weight:700;margin:10px 0 4px;color:#AEB6C8">{len(tok3)} tokens</div>
    <div style="font-size:22px;color:var(--muted);margin-bottom:22px">prédits un par un</div>
    <div style="line-height:1;margin-left:-4px">{''.join(f'<span class="tok" style="font-size:20px;padding:7px 10px;margin:5px">{t}</span>' for t in tok3)}</div>
  </div>
  <div class="card" style="padding:36px 30px;display:flex;flex-direction:column;border-color:rgba(246,185,59,.35);background:linear-gradient(180deg,rgba(246,185,59,.10),rgba(246,185,59,.02))">
    <div class="cap" style="color:var(--amber)">CONCEPTBRIEF-MA</div>
    <div class="disp" style="font-size:60px;font-weight:700;margin:10px 0 4px">5 concepts</div>
    <div style="font-size:22px;color:var(--muted);margin-bottom:30px">1 phrase = 1 vecteur de sens</div>
    <div style="position:relative;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding-left:8px">
      <div style="position:absolute;left:33px;top:20px;bottom:20px;width:2px;background:linear-gradient(var(--amber),rgba(246,185,59,.1))"></div>
      {''.join(f'<div style="display:flex;align-items:center;gap:22px;position:relative"><i class="orb" style="width:52px;height:52px;flex:none"></i><span style="font-size:25px;font-weight:500">{c}</span></div>' for c in concepts)}
    </div>
  </div>
</div>
<div class="cap" style="margin-bottom:6px">Découpage en tokens illustratif · espace de concepts SONAR, 1024 dimensions, 200 langues</div>
"""))

# 4 PIPELINE ---------------------------------------------------------------
steps = [
  ("Normaliser", "arabizi → arabe · langue par phrase · glossaire usine", True),
  ("Segmenter", "1 phrase = 1 concept", False),
  ("Encoder", "SONAR · vecteur 1024-d par phrase", False),
  ("Planifier", "Large Concept Model ~115M · prochain concept", True),
  ("Décoder", "concepts → phrases en français", False),
  ("Tracer", "chaque ligne du résumé → sa source", True),
]
rows = ""
for i,(t,d,mine) in enumerate(steps,1):
    tag = ('<span class="chip" style="color:var(--amber);border-color:rgba(246,185,59,.45);font-size:16px;padding:6px 14px">construit</span>' if mine
           else '<span class="chip" style="font-size:16px;padding:6px 14px">réutilisé</span>')
    glow = "box-shadow:0 0 0 6px rgba(246,185,59,.12);" if mine else ""
    bg = "background:linear-gradient(135deg,#FFD27A,#FF8A3D);color:#1A1205;" if mine else "background:#1A2338;color:var(--muted);border:1px solid var(--line);"
    rows += f'''<div style="display:flex;align-items:center;gap:30px;position:relative">
<div class="disp" style="width:72px;height:72px;border-radius:22px;flex:none;display:flex;align-items:center;justify-content:center;font-size:30px;font-weight:700;{bg}{glow}">{i}</div>
<div style="flex:1"><div class="disp" style="font-size:44px;font-weight:700">{t}</div><div class="mono" style="font-size:20px;color:var(--muted);margin-top:4px">{d}</div></div>{tag}</div>'''
S.append(slide(4, TOTAL, f"""
<div style="margin-top:40px" class="kicker">Le pipeline</div>
<h2>Du rapport brut<br>au résumé <span class="grad">traçable.</span></h2>
<div style="position:relative;margin-top:64px;display:flex;flex-direction:column;gap:38px">
  <div style="position:absolute;left:35px;top:40px;bottom:40px;width:2px;background:var(--line)"></div>
  {rows}
</div>
<div class="cap" style="margin-top:auto;margin-bottom:6px">Réutilisé : SONAR et Large Concept Model (Meta FAIR, recherche) · SaT</div>
"""))

# 5 RESULT -----------------------------------------------------------------
res = [("Darija → Français","0,5 %"),("Darija → Arabe standard","0,4 %"),("Arabe standard → Français","0,0 %"),("Français → Anglais (réf.)","0,0 %")]
S.append(slide(5, TOTAL, f"""
<div style="margin-top:40px" class="kicker">Résultat · semaine 1</div>
<h2 style="font-size:64px">Le modèle comprend-il<br>la darija au niveau des idées ?</h2>
<div style="display:flex;align-items:flex-end;gap:30px;margin-top:40px">
  <div class="disp grad" style="font-size:240px;font-weight:800;line-height:.9;letter-spacing:-.06em">99,5</div>
  <div class="disp grad" style="font-size:100px;font-weight:800;line-height:1;margin-bottom:22px">%</div>
</div>
<div style="font-size:31px;line-height:1.35;margin-top:14px;max-width:880px">des phrases en darija retrouvent <b>leur traduction française exacte</b> parmi 997, rien qu'avec le vecteur de sens.</div>
<div class="card" style="margin-top:40px;padding:8px 34px">
  <div class="cap" style="display:flex;justify-content:space-between;padding:16px 0;border-bottom:1px solid var(--line)"><span>DIRECTION</span><span>ERREUR XSIM ↓</span></div>
  {''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:14px 0;{"border-bottom:1px solid var(--line);" if i<3 else ""}"><span style="font-size:27px;{"font-weight:600" if i==0 else "color:var(--muted)"}">{a}</span><span class="mono" style="font-size:30px;font-weight:700;{"color:var(--amber)" if i<2 else "color:var(--text)"}">{b}</span></div>' for i,(a,b) in enumerate(res))}
</div>
<div class="cap" style="margin-top:auto;margin-bottom:6px">FLORES+ dev · 997 phrases · encodeur texte SONAR · notebook public sur GitHub</div>
"""))

# 6 OUTPUT -----------------------------------------------------------------
src = [("Rapport équipe nuit, L2.","fr"),("La sertisseuse wa9fa.","zi"),("wa9fna 45 d9i9a.","zi"),("بدلنا البييس.","ar"),("Lmochkil mazal, kantsennaw lpiece de rechange.","zi")]
colors = {"fr":"var(--fr)","zi":"var(--zi)","ar":"var(--ar)"}
srcrows = "".join(f'<div style="display:flex;gap:16px;align-items:baseline;padding:9px 0"><span class="mono" style="font-size:18px;color:var(--dim);width:34px">[{i}]</span><span class="{"ar" if l=="ar" else ""}" style="font-size:27px;color:{colors[l]}">{t}</span></div>' for i,(t,l) in enumerate(src,1))
def ref(*ns): return "".join(f'<span class="mono" style="font-size:17px;color:#1A1205;background:var(--amber);border-radius:6px;padding:2px 8px;margin-left:8px">{n}</span>' for n in ns)
brief = [("Sertisseuse à l'arrêt 45 min, ligne 2, nuit.", ref(1,2,3)),("Pièce défectueuse remplacée.", ref(4)),("Panne toujours active : pièce de rechange en attente.", ref(5))]
S.append(slide(6, TOTAL, f"""
<div style="margin-top:40px" class="kicker">Le rendu</div>
<h2>Un résumé propre.<br><span class="grad">Chaque ligne prouvée.</span></h2>
<div class="card" style="margin-top:44px;padding:24px 36px">
  <div class="cap" style="margin-bottom:8px">ENTRÉE · NOTE DU TECHNICIEN</div>{srcrows}
</div>
<div style="display:flex;justify-content:center;margin:18px 0"><svg width="40" height="54" viewBox="0 0 40 54"><path d="M20 0 V46 M8 36 L20 50 L32 36" stroke="#F6B93B" stroke-width="3" fill="none" stroke-linecap="round"/></svg></div>
<div class="card" style="padding:30px 36px;border-color:rgba(246,185,59,.4);background:linear-gradient(180deg,rgba(246,185,59,.10),rgba(246,185,59,.02))">
  <div class="cap" style="margin-bottom:14px;color:var(--amber)">SORTIE · RÉSUMÉ EN FRANÇAIS</div>
  {''.join(f'<div style="display:flex;gap:16px;padding:10px 0;font-size:29px;line-height:1.35;font-weight:500"><span class="amber">●</span><span>{t}{r}</span></div>' for t,r in brief)}
</div>
<div class="cap" style="margin-top:auto;padding-top:20px;margin-bottom:6px">Aperçu du rendu visé · démo interactive prévue semaine 7</div>
"""))

# 7 ROADMAP ----------------------------------------------------------------
weeks = [("SONAR × darija","xsim 0,5 %"),("Pipeline de données","~1-2 M phrases"),("Entraîner le LCM","~115M paramètres"),("Résumé","fine-tuning"),
         ("Couche marocaine","arabizi · glossaire"),("Évaluation","vs LLM à tokens"),("Produit","Gradio · API"),("Lancement","démo · vidéo")]
wk = ""
for i,(t,d) in enumerate(weeks,1):
    done = i==1
    circ = ('<div style="width:58px;height:58px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#FFD27A,#FF8A3D);color:#1A1205;font-size:30px;font-weight:800;box-shadow:0 0 0 8px rgba(246,185,59,.14)">✓</div>' if done else
            f'<div class="mono" style="width:58px;height:58px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;background:var(--bg2);border:2px solid {"rgba(246,185,59,.6)" if i==2 else "var(--line)"};color:{"var(--amber)" if i==2 else "var(--dim)"};font-size:21px;font-weight:700">S{i}</div>')
    wk += f'<div style="display:flex;align-items:center;gap:28px;position:relative"><div>{circ}</div><div class="disp" style="font-size:36px;font-weight:{700 if i<=2 else 600};color:{"var(--text)" if i<=2 else "#B6BFD2"};flex:1">{t}</div><div class="mono" style="font-size:19px;color:{"var(--amber)" if done else "var(--dim)"}">{d}</div></div>'
S.append(slide(7, TOTAL, f"""
<div style="margin-top:40px" class="kicker">La suite</div>
<h2>8 semaines.<br><span class="grad">Un livrable par semaine.</span></h2>
<div style="height:10px;background:var(--panel);border-radius:99px;margin-top:46px;overflow:hidden"><div style="width:12.5%;height:100%;background:linear-gradient(90deg,var(--amber),var(--amber2))"></div></div>
<div class="mono" style="font-size:19px;color:var(--muted);margin-top:12px;letter-spacing:.08em">1 / 8 TERMINÉE</div>
<div style="position:relative;margin-top:40px;display:flex;flex-direction:column;gap:22px">
  <div style="position:absolute;left:28px;top:30px;bottom:30px;width:2px;background:var(--line)"></div>{wk}
</div>
"""))

# 8 CTA --------------------------------------------------------------------
S.append(slide(8, TOTAL, f"""
<div style="display:flex;justify-content:center;gap:34px;margin-top:110px;align-items:center">
  <i class="orb" style="width:80px;height:80px"></i><i class="orb" style="width:130px;height:130px"></i><i class="orb" style="width:96px;height:96px"></i>
</div>
<h2 style="text-align:center;font-size:88px;margin-top:80px">Suivez la construction<br><span class="grad">en open source.</span></h2>
<div class="card mono" style="margin:70px auto 0;padding:28px 40px;font-size:30px;display:flex;gap:18px;align-items:center">
  <span style="color:var(--amber)">→</span>{REPO}</div>
<div style="display:flex;gap:16px;justify-content:center;margin-top:40px;flex-wrap:wrap">
  <span class="chip">Python</span><span class="chip">PyTorch</span><span class="chip">NLP</span><span class="chip">LCM</span><span class="chip">SONAR</span><span class="chip">Darija</span>
</div>
<div style="text-align:center;font-size:30px;color:var(--muted);margin-top:auto;margin-bottom:40px;line-height:1.4">
  Ingénieur·e, manager d'usine, chercheur·se :<br><span style="color:var(--text)">quel cas d'usage tester ensuite ?</span></div>
""", swipe=False, zop=.09))

# ---- write carousel ------------------------------------------------------
(HTML / "carousel.html").write_text(doc("".join(S), 1080, 1350, ".page{page-break-after:always}"))
for i, s in enumerate(S, 1):
    (HTML / f"slide{i:02d}.html").write_text(doc(s, 1080, 1350))

# ---- cover 1200x627 ------------------------------------------------------
cover = f"""<section class="page" style="padding:64px 70px;display:flex;flex-direction:column">{zellige(.08,100)}
<div class="top"><div class="brand"><i class="orb"></i>ConceptBrief-MA</div><div>Next-Concept Modeling</div></div>
<div style="display:flex;flex:1;align-items:center;position:relative;z-index:2;gap:40px">
 <div style="flex:1.35">
  <h1 style="font-size:36px;color:var(--muted);font-weight:600;white-space:nowrap">Les LLM prédisent le prochain mot.</h1>
  <h1 style="font-size:66px;margin-top:14px">Mon modèle prédit<br>la prochaine <span class="grad">idée.</span></h1>
  <div style="font-size:22px;color:var(--muted);margin-top:24px">Rapports d'usine en <span style="color:var(--zi)">darija</span>, <span style="color:var(--zi)">arabizi</span> et <span style="color:var(--fr)">français</span> → résumé traçable.</div>
 </div>
 <div class="card" style="flex:1;padding:34px 34px;text-align:left;border-color:rgba(246,185,59,.35)">
  <div class="cap" style="color:var(--amber)">DARIJA → FRANÇAIS</div>
  <div class="disp grad" style="font-size:132px;font-weight:800;line-height:1;letter-spacing:-.05em;margin-top:8px">99,5%</div>
  <div style="font-size:20px;color:var(--muted);margin-top:10px;line-height:1.35">de phrases appariées à leur traduction exacte, au niveau du sens</div>
  <div class="cap" style="margin-top:16px">FLORES+ dev · 997 phrases</div>
 </div>
</div>
<div style="display:flex;justify-content:space-between;font-size:19px;color:var(--muted);position:relative;z-index:2"><span><b style="color:var(--text)">{NAME}</b> · {ROLE}</span><span class="mono">{REPO}</span></div>
</section>"""
(HTML / "cover.html").write_text(doc(cover, 1200, 627))

# ---- GitHub README banner 1280x320 ---------------------------------------
gh = f"""<section class="page" style="padding:0 64px;display:flex;align-items:center;gap:40px">{zellige(.09,90)}
<div style="position:relative;z-index:2;flex:none;width:560px">
 <div class="mono" style="font-size:15px;letter-spacing:.18em;color:var(--amber)">NEXT-CONCEPT MODELING</div>
 <div class="disp" style="font-size:64px;font-weight:800;margin-top:8px;letter-spacing:-.04em;white-space:nowrap">ConceptBrief<span class="grad">-MA</span></div>
 <div style="font-size:19px;line-height:1.45;color:var(--muted);margin-top:10px">Moroccan factory reports in <span style="color:var(--zi)">Darija</span>, <span style="color:var(--zi)">Arabizi</span> &amp; <span style="color:var(--fr)">French</span><br>→ a traceable French brief, planned one idea at a time.</div>
</div>
<div style="position:relative;z-index:2;flex:1;display:flex;align-items:center;justify-content:flex-end;gap:16px">
 <div class="card" style="padding:14px 16px;font-size:15px;line-height:1.6;width:210px;border-radius:16px">
  <span style="color:var(--fr)">La sertisseuse</span> <span style="color:var(--zi)">wa9fa.</span> <span class="ar" style="color:var(--ar)">بدلنا البييس.</span> <span style="color:var(--zi)">Lmochkil mazal…</span></div>
 <svg width="44" height="20"><path d="M0 10 H36 M28 3 L38 10 L28 17" stroke="#F6B93B" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>
 <div style="display:flex;flex-direction:column;gap:10px;align-items:center"><i class="orb" style="width:30px;height:30px"></i><i class="orb" style="width:40px;height:40px"></i><i class="orb" style="width:26px;height:26px"></i></div>
 <svg width="44" height="20"><path d="M0 10 H36 M28 3 L38 10 L28 17" stroke="#F6B93B" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>
 <div class="card" style="padding:14px 16px;font-size:15px;line-height:1.55;width:190px;border-radius:16px;border-color:rgba(246,185,59,.4)">
  <div class="mono" style="font-size:11px;color:var(--amber);letter-spacing:.12em">BRIEF · FR</div>Arrêt sertisseuse L2, 45 min <span class="amber mono" style="font-size:12px">[2][3]</span><br>Pièce remplacée <span class="amber mono" style="font-size:12px">[4]</span></div>
</div></section>"""
(HTML / "github-banner.html").write_text(doc(gh, 1280, 320))

# ---- LinkedIn profile banner 1584x396 (photo sits bottom-left) -----------
li = f"""<section class="page" style="display:flex;align-items:center;justify-content:flex-end;padding:0 90px 0 0">{zellige(.09,96)}
<div style="position:relative;display:flex;align-items:center;gap:22px;z-index:2;margin-right:60px">
 <div style="line-height:1">{''.join(f'<span class="tok" style="font-size:15px;padding:4px 8px;opacity:{0.3+0.05*i:.2f}">{t}</span>' for i,t in enumerate("La ▁sert isse use ▁wa 9 fa".split()))}</div>
 <svg width="60" height="24"><path d="M0 12 H50 M40 4 L52 12 L40 20" stroke="#F6B93B" stroke-width="2.5" fill="none" stroke-linecap="round"/></svg>
 <i class="orb" style="width:40px;height:40px"></i><i class="orb" style="width:56px;height:56px"></i><i class="orb" style="width:34px;height:34px"></i>
</div>
<div style="position:relative;z-index:2;text-align:right">
 <div class="mono" style="font-size:17px;letter-spacing:.2em;color:var(--amber)">INGÉNIERIE IA · NLP · NEXT-CONCEPT MODELING</div>
 <div class="disp" style="font-size:54px;font-weight:800;margin-top:12px;letter-spacing:-.035em;line-height:1.08">Des modèles qui pensent<br>en <span class="grad">idées</span>, pas en mots.</div>
 <div style="font-size:21px;color:var(--muted);margin-top:14px">Projet en cours : <span style="color:var(--text)">ConceptBrief-MA</span> · darija · arabizi · français</div>
</div></section>"""
(HTML / "linkedin-banner.html").write_text(doc(li, 1584, 396))

# ---- render --------------------------------------------------------------
CHROME = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
          "--force-device-scale-factor=2", "--virtual-time-budget=3000"]
def shot(name, w, h, out):
    subprocess.run(CHROME + [f"--window-size={w},{h}", f"--screenshot={out}", (HTML / name).as_uri()],
                   check=True, capture_output=True)
for i in range(1, TOTAL + 1):
    shot(f"slide{i:02d}.html", 1080, 1350, OUT / f"carousel-{i:02d}.png")
shot("cover.html", 1200, 627, OUT / "cover-linkedin.png")
shot("github-banner.html", 1280, 320, OUT / "banner-github.png")
shot("linkedin-banner.html", 1584, 396, OUT / "banner-linkedin-profile.png")
subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                "--virtual-time-budget=3000", f"--print-to-pdf={OUT/'carousel-conceptbrief-ma.pdf'}",
                (HTML / "carousel.html").as_uri()], check=True, capture_output=True)
print("done", OUT)
