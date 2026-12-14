"""ConceptBrief-MA demo: factory report (fr / darija / arabizi / arabic) -> traceable French brief.

Runs on CPU. Default stack (research demo, non-commercial weights):
  SONAR text encoder (HF port) for concepts + extractive concept planner (MMR)
  + NLLB-200 to decode the chosen concepts + factory glossary.
Set CB_BACKEND=sonar to use the official SONAR decoder instead (needs fairseq2).
"""

from __future__ import annotations

import html
import os
import time

import gradio as gr
import numpy as np

from conceptbrief.encode import ConceptCodec
from conceptbrief.pipeline import ConceptBrief

EXAMPLES = {
    "Équipe nuit · L2": (
        "Rapport équipe nuit, L2. La sertisseuse wa9fa. wa9fna 45 d9i9a. "
        "بدلنا البييس. Lmochkil mazal, kantsennaw lpiece de rechange."
    ),
    "Maintenance · L4": (
        "Shift matin, ligne 4. Lmachine kats5en. التيكنيسيان جا وبدل الفونتيلاتور. "
        "Lligne rje3at tkhdem. Le capteur de température reste à surveiller."
    ),
    "Qualité · lot 2381": (
        "Contrôle qualité, lot 2381. Sertissage khayb f 12 pièces. الكونيكتور مهرس ف جوج ديال الكابلات. "
        "Les pièces sont mises en quarantaine. Kayn na9s f stock dyal terminals."
    ),
}

LANG_LABEL = {"fra": "Français", "eng": "English", "arb": "Arabe", "ary": "Darija", "arabizi": "Arabizi"}
LANG_CLASS = {"fra": "fr", "eng": "fr", "arb": "ar", "ary": "ar", "arabizi": "zi"}
TARGETS = {"Français": "fra_Latn", "English": "eng_Latn", "العربية": "arb_Arab"}

_engine: ConceptBrief | None = None


def engine() -> ConceptBrief:
    global _engine
    if _engine is None:
        backend = os.environ.get("CB_BACKEND", "hf")
        translator = None
        if backend == "hf":
            from conceptbrief.translate import NLLBTranslator

            translator = NLLBTranslator()
        _engine = ConceptBrief(ConceptCodec(backend=backend), use_sat=False, translator=translator)
    return _engine


def _concept_map(src_emb: np.ndarray, out_emb: np.ndarray, selected: list[int], langs: list[str]) -> str:
    """2-D PCA of the real SONAR vectors: source sentences and summary lines."""
    allv = np.vstack([src_emb, out_emb])
    allv = allv / np.linalg.norm(allv, axis=1, keepdims=True)
    c = allv - allv.mean(0)
    _, _, vt = np.linalg.svd(c, full_matrices=False)
    xy = c @ vt[:2].T
    lo, hi = xy.min(0), xy.max(0)
    xy = (xy - lo) / np.where(hi - lo == 0, 1, hi - lo)
    W, H, P = 520, 300, 34
    pts = [(P + x * (W - 2 * P), P + y * (H - 2 * P)) for x, y in xy]
    n = len(src_emb)
    svg = [f'<svg viewBox="0 0 {W} {H}" class="cmap">']
    for j in range(len(out_emb)):  # summary line -> its source concept
        if j < len(selected):
            (x1, y1), (x2, y2) = pts[n + j], pts[selected[j]]
            svg.append(f'<line x1="{x1:.0f}" y1="{y1:.0f}" x2="{x2:.0f}" y2="{y2:.0f}" class="lk"/>')
    for j in range(len(out_emb)):
        x, y = pts[n + j]
        svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="17" class="orb"/>')
    for i in range(n):
        x, y = pts[i]
        cls = LANG_CLASS.get(langs[i], "fr")
        svg.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" class="src {cls}"/>'
                   f'<text x="{x + 13:.0f}" y="{y + 5:.0f}" class="lb">{i + 1}</text>')
    svg.append("</svg>")
    return "".join(svg)


def run(report: str, target: str, k: int, use_glossary: bool) -> str:
    eng = engine()
    eng.glossary = use_glossary
    t0 = time.time()
    brief = eng.summarize(report, target_lang=TARGETS[target], max_concepts=int(k))
    dt = time.time() - t0
    codes = [l for l in brief.source_langs]
    from conceptbrief.normalize.langid import sonar_code

    src_emb = eng.codec.encode(brief.source_sentences, [sonar_code(l) for l in codes])
    out_emb = eng.codec.encode(brief.summary, TARGETS[target])

    shown = brief.raw_langs or codes
    n_lang = len({LANG_LABEL.get(l, l) for l in shown})
    n_gloss = sum(bool(h) for h in brief.glossary_hits)
    kpis = [(len(brief.source_sentences), "phrases lues"), (n_lang, "langues détectées"),
            (len(brief.summary), "idées retenues"), (f"{dt:.1f}s", "sur CPU")]
    kpi_html = "".join(f'<div class="kpi"><b>{v}</b><span>{l}</span></div>' for v, l in kpis)

    lines = []
    for link, sent in zip(brief.links, brief.summary):
        refs = "".join(f'<span class="ref">{j + 1}</span>' for j in link.source_indices) or '<span class="ref none">?</span>'
        score = f'<span class="sim">{max(link.scores) * 100:.0f}% sim.</span>' if link.scores else ""
        sent = sent[:1].upper() + sent[1:]
        lines.append(f'<li><span class="txt">{html.escape(sent)}</span>{refs}{score}</li>')

    src_rows = []
    for i, (raw, lang, hits) in enumerate(zip(brief.raw_sentences, shown, brief.glossary_hits)):
        sel = " sel" if i in brief.selected else ""
        cls = LANG_CLASS.get(lang, "fr")
        tag = f'<span class="tag {cls}">{LANG_LABEL.get(lang, lang)}</span>'
        g = f'<span class="gl">glossaire · {html.escape(hits[0])}</span>' if hits else ""
        src_rows.append(f'<div class="srow{sel}"><span class="num">{i + 1}</span>'
                        f'<span class="raw" dir="auto">{html.escape(raw)}</span>{tag}{g}</div>')

    cmap = _concept_map(src_emb, out_emb, brief.selected, shown)
    return f"""
<div class="kpis">{kpi_html}</div>
<div class="panel brief"><div class="ph"><span class="dot"></span>Synthèse · {target}</div><ul>{''.join(lines)}</ul></div>
<div class="grid2">
  <div class="panel"><div class="ph">Phrases source <em>{n_gloss} via glossaire</em></div>{''.join(src_rows)}</div>
  <div class="panel"><div class="ph">Carte des concepts <em>SONAR · 1024-d → 2-d</em></div>{cmap}
    <div class="legend"><span><i class="lg fr"></i>FR</span><span><i class="lg zi"></i>Arabizi</span><span><i class="lg ar"></i>Darija</span><span><i class="lg orb"></i>Synthèse</span></div></div>
</div>"""


CSS = """
:root, .dark { --body-background-fill:#080C17; --block-background-fill:#0F1626; --block-border-color:rgba(255,255,255,.08);
  --input-background-fill:#0B1120; --body-text-color:#EEF2F8; --block-label-text-color:#8C96AD; }
body, gradio-app { background:#080C17 !important; }
.gradio-container { max-width:1360px !important; font-family:Inter, sans-serif !important; }
#hdr { display:flex; align-items:center; gap:16px; padding:10px 4px 18px; border-bottom:1px solid rgba(255,255,255,.08); margin-bottom:6px }
#hdr .logo { width:30px; height:30px; border-radius:50%; background:radial-gradient(circle at 32% 30%,#FFE3A1,#F6B93B 40%,#FF8A3D 80%); box-shadow:0 0 24px rgba(246,185,59,.5) }
#hdr h1 { font-size:24px; font-weight:800; letter-spacing:-.02em; margin:0; color:#EEF2F8 }
#hdr p { margin:0; color:#8C96AD; font-size:14px }
#hdr .badge { margin-left:auto; font:12px 'JetBrains Mono',monospace; letter-spacing:.06em; color:#F6B93B; border:1px solid rgba(246,185,59,.4); border-radius:99px; padding:6px 12px }
#go { border-radius:12px !important; width:100% !important; min-height:52px; font-size:17px !important; background:linear-gradient(135deg,#FFD27A,#FF8A3D) !important; color:#1A1205 !important; font-weight:700 !important; border:none !important }
.kpis { display:grid; grid-template-columns:repeat(4,1fr); gap:12px; margin-bottom:14px }
.kpi { background:#0F1626; border:1px solid rgba(255,255,255,.08); border-radius:14px; padding:14px 16px }
.kpi b { display:block; font-size:28px; font-weight:800; color:#EEF2F8; letter-spacing:-.02em }
.kpi span { font:12px 'JetBrains Mono',monospace; color:#8C96AD; text-transform:uppercase; letter-spacing:.06em }
.panel { background:#0F1626; border:1px solid rgba(255,255,255,.08); border-radius:16px; padding:16px 18px; margin-bottom:14px }
.panel.brief { border-color:rgba(246,185,59,.45); background:linear-gradient(180deg,rgba(246,185,59,.10),rgba(246,185,59,.02)) }
.ph { font:12px 'JetBrains Mono',monospace; letter-spacing:.1em; text-transform:uppercase; color:#8C96AD; margin-bottom:10px; display:flex; align-items:center; gap:8px }
.brief .ph { color:#F6B93B }
.ph em { font-style:normal; margin-left:auto; color:#5A647C; text-transform:none; letter-spacing:0 }
.ph .dot { width:8px; height:8px; border-radius:50%; background:#F6B93B; box-shadow:0 0 10px #F6B93B }
.brief ul { list-style:none; padding:0; margin:0 }
.brief li { display:flex; align-items:center; gap:8px; padding:9px 0; border-top:1px solid rgba(255,255,255,.06); font-size:17px; color:#EEF2F8 }
.brief li:first-child { border-top:none }
.brief li::before { content:''; width:8px; height:8px; border-radius:50%; background:#F6B93B; flex:none; margin-right:6px }
.brief .txt { flex:1 }
.ref { font:12px 'JetBrains Mono',monospace; background:#F6B93B; color:#1A1205; border-radius:6px; padding:2px 7px; font-weight:700 }
.ref.none { background:#2A3350; color:#8C96AD }
.sim { font:12px 'JetBrains Mono',monospace; color:#8C96AD; width:70px; text-align:right }
.grid2 { display:grid; grid-template-columns:1.1fr 1fr; gap:14px }
.srow { display:flex; align-items:center; gap:10px; padding:8px 8px; border-radius:10px; flex-wrap:wrap; color:#AEB6C8; font-size:15px }
.srow.sel { background:rgba(246,185,59,.08); color:#EEF2F8 }
.srow .num { font:12px 'JetBrains Mono',monospace; color:#5A647C; width:18px }
.srow.sel .num { color:#F6B93B }
.srow .raw { flex:1; min-width:200px }
.tag { font:11px 'JetBrains Mono',monospace; padding:3px 8px; border-radius:99px; border:1px solid }
.tag.fr { color:#7EA6FF; border-color:rgba(126,166,255,.4) } .tag.zi { color:#FF7A9A; border-color:rgba(255,122,154,.4) } .tag.ar { color:#3FD8C4; border-color:rgba(63,216,196,.4) }
.gl { font:11px 'JetBrains Mono',monospace; color:#F6B93B; width:100%; padding-left:28px }
.cmap { width:100%; height:auto }
.cmap .lk { stroke:rgba(246,185,59,.45); stroke-width:1.5; stroke-dasharray:4 4 }
.cmap .src { stroke:#080C17; stroke-width:2 } .cmap .src.fr { fill:#7EA6FF } .cmap .src.zi { fill:#FF7A9A } .cmap .src.ar { fill:#3FD8C4 }
.cmap .orb { fill:rgba(246,185,59,.35); stroke:#F6B93B; stroke-width:2; filter:drop-shadow(0 0 8px rgba(246,185,59,.7)) }
.cmap .lb { fill:#8C96AD; font:12px 'JetBrains Mono',monospace }
.legend { display:flex; gap:14px; font:11px 'JetBrains Mono',monospace; color:#8C96AD; margin-top:6px }
.lg { display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:5px }
.lg.fr { background:#7EA6FF } .lg.zi { background:#FF7A9A } .lg.ar { background:#3FD8C4 } .lg.orb { background:#F6B93B }
footer { display:none !important }
.exbtn { background:#141C30 !important; color:#C9D1E3 !important; border:1px solid rgba(255,255,255,.12) !important }
"""

HEADER = """<div id="hdr"><div class="logo"></div><div><h1>ConceptBrief-MA</h1>
<p>Rapports d'usine en darija, arabizi ou français → synthèse en français, chaque ligne reliée à sa source</p></div>
<span class="badge">NEXT-CONCEPT MODELING · DÉMO DE RECHERCHE</span></div>"""

with gr.Blocks(title="ConceptBrief-MA") as demo:
    gr.HTML(HEADER)
    with gr.Row(equal_height=False):
        with gr.Column(scale=4):
            report = gr.Textbox(lines=9, label="Rapport du technicien", value=EXAMPLES["Équipe nuit · L2"], rtl=False)
            with gr.Row():
                for name, text in EXAMPLES.items():
                    gr.Button(name, size="sm", elem_classes="exbtn").click(lambda t=text: t, outputs=report)
            target = gr.Radio(list(TARGETS), value="Français", label="Langue de la synthèse")
            k = gr.Slider(1, 6, value=4, step=1, label="Nombre d'idées à retenir")
            gloss = gr.Checkbox(value=True, label="Glossaire usine (termes darija → français)")
            go = gr.Button("Générer la synthèse", elem_id="go", size="lg")
        with gr.Column(scale=7):
            out = gr.HTML()
    go.click(run, [report, target, k, gloss], out)
    demo.load(run, [report, target, k, gloss], out)

if __name__ == "__main__":
    demo.launch(css=CSS, theme=gr.themes.Base(), server_name=os.environ.get("HOST", "127.0.0.1"))
