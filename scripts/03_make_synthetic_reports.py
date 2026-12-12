"""Week 5: generate synthetic Moroccan factory reports with a reference French summary.

Template-based seed set (no LLM needed). Each report mixes French, Darija in
Arabic script and Darija in Arabizi, like real shift notes. Use it to bootstrap
fine-tuning and the demo, then enrich it with LLM paraphrases and have ~100
examples reviewed by someone who works on a production line.

All data produced here is SYNTHETIC; say so in the dataset card.

    python scripts/03_make_synthetic_reports.py --n 3000 --out data/synthetic/reports.jsonl
"""

from __future__ import annotations

import argparse
import json
import os
import random

LINES = ["L1", "L2", "L3", "L4", "ligne de sertissage", "ligne d'assemblage"]
MACHINES = ["la presse", "la sertisseuse", "le robot de soudure", "le banc de test", "le convoyeur", "la machine de coupe"]
SHIFTS = ["matin", "après-midi", "nuit"]

# (category, French fact for the summary, ways a technician writes it)
FAULTS = [
    ("panne", "{m} à l'arrêt",
     ["{m} wa9fa", "{m} tay7a, ma bghatch tkhdem", "{m} واقفة من الصباح", "{m} à l'arrêt depuis le début du poste"]),
    ("defaut", "fils coupés détectés",
     ["lfil m9tou3 f bzaf dyal les pièces", "كاين الفيل مقطوع ف بزاف ديال البييسات", "Plusieurs fils coupés"]),
    ("qualite", "sertissage non conforme",
     ["sertissage khayb f {n} pièces", "{n} pièces avec un mauvais sertissage", "السيرتيساج خايب ف {n} بييسات"]),
    ("panne", "{m} surchauffe",
     ["{m} kats5en bzaf", "{m} كتسخن بزاف", "Surchauffe sur {m}"]),
    ("logistique", "rupture de stock de connecteurs",
     ["kayn na9s f stock dyal connecteurs", "ماكاينش الكونيكتورات ف الستوك", "Manque de connecteurs en stock"]),
]
ACTIONS = [
    ("pièce remplacée", ["beddelna lpiece", "بدلنا البييس", "Pièce remplacée par le technicien"]),
    ("machine réglée", ["drna réglage l {m}", "درنا ريڭلاج", "Réglage effectué"]),
    ("maintenance appelée", ["3iyetna 3la maintenance", "عيطنا على الصيانة", "Maintenance prévenue"]),
]
STATUS = [
    ("résolu", ["daba khdama mzyan", "دابا خدامة مزيان", "Problème résolu, production relancée"]),
    ("en attente de pièce", ["kantsennaw lpiece de rechange", "كنتسناو البييس دو روشونج", "En attente de la pièce de rechange"]),
    ("persistant", ["lmochkil mazal", "المشكل مازال", "Le problème persiste"]),
]


def make_report(rng: random.Random) -> dict:
    line, shift = rng.choice(LINES), rng.choice(SHIFTS)
    m = rng.choice(MACHINES)
    n = rng.randint(3, 60)
    downtime = rng.choice([15, 20, 30, 45, 60, 90, 120])
    cat, fact, variants = rng.choice(FAULTS)
    act_fact, act_variants = rng.choice(ACTIONS)
    st_fact, st_variants = rng.choice(STATUS)

    fill = lambda s: s.format(m=m, n=n)
    sentences = [
        f"Rapport équipe {shift}, {line}.",
        fill(rng.choice(variants)).capitalize() + ".",
        rng.choice([f"Arrêt de {downtime} min.", f"wa9fna {downtime} d9i9a.", f"توقفنا {downtime} دقيقة."]),
        fill(rng.choice(act_variants)).capitalize() + ".",
        fill(rng.choice(st_variants)).capitalize() + ".",
    ]
    if rng.random() < 0.4:
        sentences.insert(1, rng.choice(["Rien à signaler au démarrage.", "lbdya kanet normale.", "البداية كانت عادية."]))

    summary = [
        f"Incident ({cat}) sur {line}, équipe {shift} : {fill(fact)}.",
        f"Arrêt de production : {downtime} min.",
        f"Action : {act_fact}. Statut : {st_fact}.",
    ]
    return {"report": " ".join(sentences), "summary": " ".join(summary), "category": cat, "synthetic": True}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=3000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", default="data/synthetic/reports.jsonl")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for _ in range(args.n):
            f.write(json.dumps(make_report(rng), ensure_ascii=False) + "\n")
    print(f"wrote {args.n} synthetic reports to {args.out}")


if __name__ == "__main__":
    main()
