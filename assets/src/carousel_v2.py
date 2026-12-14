#!/usr/bin/env python3
"""Carousel v2: enterprise angle, built around real screenshots of the ConceptBrief-MA demo.

usage: slides_v2.py OUT_DIR SHOTS_DIR
Reuses the design system (CSS, slide chrome) from build_visuals.py.
"""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "build_visuals.py").read_text() if (HERE / "build_visuals.py").exists() else (HERE / "build.py").read_text()
prefix = src.split("# 1 HOOK")[0]
OUTDIR = sys.argv[1]
SHOTS = pathlib.Path(sys.argv[2]).resolve()
sys.argv = [sys.argv[0], OUTDIR]
exec(prefix)  # defines CSS, NAME, ROLE, REPO, doc, slide, zellige, OUT, HTML

EXTRA = """
.win{border-radius:22px;overflow:hidden;border:1px solid rgba(255,255,255,.14);background:#0B1120;
  box-shadow:0 40px 120px rgba(0,0,0,.6),0 0 0 1px rgba(246,185,59,.08),0 0 80px rgba(246,185,59,.10)}
.win .bar{height:38px;display:flex;align-items:center;gap:9px;padding:0 16px;background:#10172A;border-bottom:1px solid rgba(255,255,255,.08)}
.win .bar i{width:12px;height:12px;border-radius:50%;background:#2A3350}
.win .bar span{margin-left:14px;font:15px 'JetBrains Mono',monospace;color:#5A647C}
.win img{display:block;width:100%}
.shot{display:block;width:100%;border-radius:20px;box-shadow:0 30px 90px rgba(0,0,0,.55)}
.slide .body{overflow:hidden;margin:0 -88px;padding:0 88px}
.label{display:inline-flex;align-items:center;gap:10px;font:18px 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;
  padding:8px 16px;border-radius:999px}
.bad{color:#FF7A9A;border:1px solid rgba(255,122,154,.45);background:rgba(255,122,154,.08)}
.good{color:var(--amber);border:1px solid rgba(246,185,59,.5);background:rgba(246,185,59,.08)}
.real{font:16px 'JetBrains Mono',monospace;color:var(--muted);letter-spacing:.04em}
.real b{color:var(--amber);font-weight:500}
"""

def img(name):
    return (SHOTS / name).as_uri()

def win(name, title="localhost · ConceptBrief-MA", style=""):
    return f'<div class="win" style="{style}"><div class="bar"><i></i><i></i><i></i><span>{title}</span></div><img src="{img(name)}"></div>'

TOTAL = 8
S = []

# 1 HOOK: the product, straight away -------------------------------------------
S.append(slide(1, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Next-Concept Modeling · IA industrielle</div>
<h1 style="font-size:80px">Vos techniciens écrivent en <span style="color:var(--zi)">darija</span>.<br>Votre audit lit du <span class="grad">français.</span></h1>
<div style="font-size:30px;color:var(--muted);margin-top:26px">J'ai construit l'outil qui fait le pont.</div>
<div style="position:relative;margin-top:54px;margin-right:-150px;height:560px;overflow:visible"><div style="transform:rotate(-2deg);transform-origin:top left">{win("app-qual.png")}</div></div>
"""))

# 2 PROBLEM (enterprise) ----------------------------------------------------------
pains = [("⏱", "Traduction et ressaisie à la main", "à chaque fin de poste"),
         ("⚠", "Informations perdues", "pannes, pièces, durées d'arrêt"),
         ("🔍", "Rien de vérifiable", "pour la qualité ou l'audit client")]
S.append(slide(2, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Le problème en usine</div>
<h2>Une note de fin de poste,<br>trois langues.</h2>
<div class="card" style="margin-top:46px;padding:36px 40px;transform:rotate(-1deg)">
  <div class="cap" style="margin-bottom:16px">NOTE DU TECHNICIEN · LIGNE 2 · NUIT</div>
  <div style="font-size:36px;line-height:1.55;font-weight:500">
    <span style="color:var(--fr)">Rapport équipe nuit, L2. La sertisseuse</span> <span style="color:var(--zi)">wa9fa. wa9fna 45 d9i9a.</span>
    <span class="ar" style="color:var(--ar)">بدلنا البييس.</span> <span style="color:var(--zi)">Lmochkil mazal, kantsennaw</span> <span style="color:var(--fr)">lpiece de rechange.</span>
  </div>
</div>
<div style="display:flex;flex-direction:column;gap:22px;margin-top:56px">
 {''.join(f'<div style="display:flex;align-items:center;gap:26px"><div style="width:64px;height:64px;border-radius:18px;background:var(--panel);border:1px solid var(--line);display:flex;align-items:center;justify-content:center;font-size:30px">{e}</div><div><div style="font-size:34px;font-weight:700" class="disp">{t}</div><div style="font-size:24px;color:var(--muted)">{d}</div></div></div>' for e,t,d in pains)}
</div>
"""))

# 3 THE SOLUTION: full UI ------------------------------------------------------
S.append(slide(3, TOTAL, f"""
<div style="margin-top:34px" class="kicker">La solution · ConceptBrief-MA</div>
<h2 style="font-size:68px">Note brute en entrée.<br><span class="grad">Synthèse en français</span> en sortie.</h2>
<div style="margin-top:40px">{win("app-l2.png")}</div>
<div style="display:flex;gap:0;margin-top:36px;margin-bottom:20px">
 {''.join(f'<div style="flex:1;border-left:1px solid var(--line);padding-left:24px"><div class="disp" style="font-size:64px;font-weight:800">{n}</div><div style="font-size:22px;color:var(--muted)">{l}</div></div>' for n,l in [("3","langues en entrée"),("< 6 s","sur un simple CPU"),("4/4","lignes reliées à leur source")])}
</div>
<div class="real" style="margin-top:auto;margin-bottom:4px"><b>●</b> Capture réelle de la démo · rapport « Équipe nuit · L2 »</div>
"""))

# 4 TRACEABILITY: brief crop ----------------------------------------------------
S.append(slide(4, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Traçabilité</div>
<h2>Chaque ligne<br>renvoie à <span class="grad">sa source.</span></h2>
<div style="margin-top:56px;margin-left:-30px;margin-right:-30px"><img class="shot" src="{img('app-qual_brief.png')}"></div>
<div style="display:flex;justify-content:center;margin:16px 0"><svg width="40" height="50"><path d="M20 46 V4 M8 16 L20 2 L32 16" stroke="#F6B93B" stroke-width="3" fill="none" stroke-linecap="round"/></svg></div>
<div style="margin-left:-30px;margin-right:-30px;height:560px;overflow:hidden;border-radius:20px;-webkit-mask-image:linear-gradient(#000 80%,transparent)"><img class="shot" src="{img('app-qual_src.png')}"></div>
<div class="real" style="margin-top:auto;margin-bottom:4px"><b>●</b> Capture réelle · rapport qualité « lot 2381 » · un auditeur vérifie chaque phrase</div>
"""))

# 5 NCM: how it thinks ----------------------------------------------------------
concepts = ["Contrôle qualité, lot 2381", "Sertissage mauvais", "Connecteur cassé", "Pièces en quarantaine", "Manque de terminaux"]
toks = "Con trôle ▁qualité , ▁lot ▁23 81 . ▁Sert iss age ▁kh ay b ▁f ▁12 ▁pièces . ▁ال كون يك تور ▁مه رس ▁ف ▁جوج ▁ديال ▁ال كا بلات . ▁Les ▁pièces ▁sont ▁mises ▁en ▁quar anta ine . ▁Kay n ▁na 9 s ▁f ▁stock ▁dy al ▁termin als .".split()
S.append(slide(5, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Sous le capot · Next-Concept Modeling</div>
<h2>Il ne lit pas des mots.<br><span class="grad">Il lit des idées.</span></h2>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:26px;margin-top:54px">
  <div class="card" style="padding:32px 28px">
    <div class="cap" style="color:var(--muted)">LLM CLASSIQUE</div>
    <div class="disp" style="font-size:56px;font-weight:700;margin:8px 0 18px;color:#AEB6C8">{len(toks)} tokens</div>
    <div style="line-height:1;margin-left:-4px">{''.join(f'<span class="tok" style="font-size:17px;padding:5px 8px;margin:3px">{t}</span>' for t in toks)}</div>
  </div>
  <div class="card" style="padding:32px 28px;border-color:rgba(246,185,59,.35);background:linear-gradient(180deg,rgba(246,185,59,.10),rgba(246,185,59,.02))">
    <div class="cap" style="color:var(--amber)">CONCEPTBRIEF-MA</div>
    <div class="disp" style="font-size:56px;font-weight:700;margin:8px 0 26px">5 concepts</div>
    <div style="display:flex;flex-direction:column;gap:30px;position:relative">
      <div style="position:absolute;left:25px;top:20px;bottom:20px;width:2px;background:linear-gradient(var(--amber),rgba(246,185,59,.1))"></div>
      {''.join(f'<div style="display:flex;align-items:center;gap:20px;position:relative"><i class="orb" style="width:50px;height:50px;flex:none"></i><span style="font-size:24px;font-weight:500">{c}</span></div>' for c in concepts)}
    </div>
  </div>
</div>
<div style="font-size:28px;line-height:1.4;color:var(--muted);margin-top:46px">Chaque phrase devient <span style="color:var(--text)">un vecteur de sens (SONAR, 1024 dimensions)</span>. Darija, arabizi ou français : <span style="color:var(--text)">même idée, même point.</span></div>
<div class="cap" style="margin-top:auto;margin-bottom:4px">Découpage en tokens illustratif</div>
"""))

# 6 GLOSSARY before/after: real outputs --------------------------------------------
S.append(slide(6, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Le détail qui change tout</div>
<h2 style="font-size:64px">Un modèle généraliste<br>ne connaît pas <span class="grad">l'usine.</span></h2>
<div style="margin-top:34px"><span class="label bad">✕ Sans glossaire usine</span></div>
<div style="margin:14px 20px 0"><img class="shot" src="{img('app-l2-nogloss_brief.png')}" style="filter:saturate(.6)"></div>
<div style="margin-top:26px"><span class="label good">✓ Avec glossaire usine</span></div>
<div style="margin:14px 20px 0"><img class="shot" src="{img('app-l2_brief.png')}"></div>
<div style="font-size:25px;color:var(--muted);margin-top:22px">« <span class="ar" style="color:var(--ar)">بدلنا البييس</span> » : <span style="color:#FF7A9A">« changé de vêtements »</span> → <span style="color:var(--text)">« on a changé la pièce ».</span></div>
<div class="real" style="margin-top:auto;margin-bottom:4px"><b>●</b> Deux captures réelles, même rapport, glossaire coupé puis activé</div>
"""))

# 7 RESULT ----------------------------------------------------------------------
res = [("Darija → Français","0,5 %"),("Darija → Arabe standard","0,4 %"),("Arabe standard → Français","0,0 %")]
S.append(slide(7, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Mesuré · benchmark FLORES+</div>
<h2 style="font-size:64px">La darija et le français<br>tombent sur le même concept.</h2>
<div style="display:flex;align-items:flex-end;gap:24px;margin-top:40px">
  <div class="disp grad" style="font-size:250px;font-weight:800;line-height:.9;letter-spacing:-.06em">99,5</div>
  <div class="disp grad" style="font-size:100px;font-weight:800;line-height:1;margin-bottom:22px">%</div>
</div>
<div style="font-size:31px;line-height:1.35;margin-top:14px;max-width:880px">des phrases en darija retrouvent <b>leur traduction française exacte</b> parmi 997, rien qu'avec le vecteur de sens.</div>
<div class="card" style="margin-top:40px;padding:8px 34px">
  <div class="cap" style="display:flex;justify-content:space-between;padding:16px 0;border-bottom:1px solid var(--line)"><span>DIRECTION</span><span>ERREUR XSIM ↓</span></div>
  {''.join(f'<div style="display:flex;justify-content:space-between;align-items:center;padding:14px 0;{"border-bottom:1px solid var(--line);" if i<2 else ""}"><span style="font-size:27px;{"font-weight:600" if i==0 else "color:var(--muted)"}">{a}</span><span class="mono" style="font-size:30px;font-weight:700;{"color:var(--amber)" if i<2 else "color:var(--text)"}">{b}</span></div>' for i,(a,b) in enumerate(res))}
</div>
<div class="cap" style="margin-top:auto;margin-bottom:4px">FLORES+ dev · 997 phrases · notebook public sur GitHub</div>
"""))

# 8 FOR WHOM + CTA ------------------------------------------------------------------
sectors = ["Câblage automobile", "Électronique", "Aéronautique", "Agroalimentaire", "Textile", "Centres de maintenance"]
S.append(slide(8, TOTAL, f"""
<div style="margin-top:34px" class="kicker">Pour qui</div>
<h2>Toute usine où l'on<br>écrit <span class="grad">comme on parle.</span></h2>
<div style="display:flex;flex-wrap:wrap;gap:14px;margin-top:46px">
  {''.join(f'<span class="chip" style="font-size:20px;color:var(--text);padding:12px 20px">{s}</span>' for s in sectors)}
</div>
<div style="display:flex;justify-content:center;gap:30px;margin-top:80px;align-items:center">
  <i class="orb" style="width:64px;height:64px"></i><i class="orb" style="width:104px;height:104px"></i><i class="orb" style="width:76px;height:76px"></i>
</div>
<div class="card mono" style="margin:70px auto 0;padding:26px 36px;font-size:28px;display:flex;gap:16px;align-items:center">
  <span style="color:var(--amber)">→</span>{REPO}</div>
<div style="text-align:center;font-size:30px;color:var(--muted);margin-top:auto;margin-bottom:24px;line-height:1.4">
  Vous dirigez une usine ou une équipe IA ?<br><span style="color:var(--text)">Parlons-en en commentaire ou en message.</span></div>
<div class="cap" style="text-align:center;margin-bottom:4px">Démo de recherche · modèles SONAR et NLLB sous licence non commerciale</div>
""", swipe=False, zop=.09))

DOC_CSS = EXTRA
(HTML / "carousel_v2.html").write_text(doc("".join(S), 1080, 1350, ".page{page-break-after:always}" + DOC_CSS))
CHROME = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
          "--force-device-scale-factor=2", "--virtual-time-budget=4000", "--allow-file-access-from-files"]
for i, s in enumerate(S, 1):
    f = HTML / f"v2_slide{i:02d}.html"
    f.write_text(doc(s, 1080, 1350, DOC_CSS))
    subprocess.run(CHROME + ["--window-size=1080,1350", f"--screenshot={OUT / f'carousel-{i:02d}.png'}", f.as_uri()],
                   check=True, capture_output=True)

# cover with the real UI
cover = f"""<section class="page" style="padding:56px 64px;display:flex;gap:44px;align-items:center">
<div style="flex:1;position:relative;z-index:2">
  <div class="kicker" style="font-size:16px;margin-bottom:16px">Next-Concept Modeling · IA industrielle</div>
  <h1 style="font-size:50px">Rapports d'usine en <span style="color:var(--zi)">darija</span> → synthèse <span class="grad">traçable</span> en français.</h1>
  <div style="font-size:20px;color:var(--muted);margin-top:20px">99,5 % d'appariement darija → français au niveau du sens</div>
  <div style="font-size:17px;color:var(--muted);margin-top:30px"><b style="color:var(--text)">{NAME}</b> · {ROLE}</div>
</div>
<div style="flex:1.25;margin-right:-130px;transform:rotate(-2deg)">{win("app-qual.png")}</div>
</section>"""
(HTML / "cover_v2.html").write_text(doc(cover, 1200, 627, DOC_CSS))
subprocess.run(CHROME + ["--window-size=1200,627", f"--screenshot={OUT / 'cover-linkedin.png'}", (HTML / "cover_v2.html").as_uri()],
               check=True, capture_output=True)

from PIL import Image
ims = [Image.open(OUT / f"carousel-{i:02d}.png").convert("RGB") for i in range(1, TOTAL + 1)]
ims[0].save(OUT / "carousel-conceptbrief-ma.pdf", save_all=True, append_images=ims[1:], resolution=144, quality=92)
print("ok", OUT)
