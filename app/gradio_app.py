"""Gradio demo (week 7). Deploy on Hugging Face Spaces (ZeroGPU or T4)."""

from __future__ import annotations

import gradio as gr

from conceptbrief.encode import ConceptCodec
from conceptbrief.pipeline import ConceptBrief

EXAMPLE = (
    "Rapport équipe nuit, L2. La sertisseuse wa9fa. wa9fna 45 d9i9a. "
    "بدلنا البييس. Lmochkil mazal, kantsennaw lpiece de rechange."
)

engine = ConceptBrief(ConceptCodec(backend="sonar"))


def run(report: str, target: str, k: int) -> str:
    lang = {"Français": "fra_Latn", "العربية": "arb_Arab", "English": "eng_Latn"}[target]
    return engine.summarize(report, target_lang=lang, max_concepts=int(k)).to_markdown()


demo = gr.Interface(
    fn=run,
    inputs=[
        gr.Textbox(lines=8, label="Rapport (français, darija, arabizi, arabe)", value=EXAMPLE),
        gr.Radio(["Français", "العربية", "English"], value="Français", label="Langue de sortie"),
        gr.Slider(1, 8, value=3, step=1, label="Nombre d'idées"),
    ],
    outputs=gr.Markdown(),
    title="ConceptBrief-MA",
    description="Résumé au niveau des concepts (Next-Concept Modeling) pour les rapports d'usine marocains. Démo de recherche.",
)

if __name__ == "__main__":
    demo.launch()
