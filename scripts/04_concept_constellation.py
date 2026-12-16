"""Same factory sentence in 6 languages -> SONAR vectors -> 2-D map (PCA).

Writes results/04_constellation.json: one point per (concept, language) plus the
mean cosine similarity inside each concept and between concepts. Used for the
"concept space" visual. Encoder: SONAR text encoder (HF port, CPU is fine).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from conceptbrief.encode import ConceptCodec  # noqa: E402

LANGS = {"fr": "fra_Latn", "en": "eng_Latn", "es": "spa_Latn", "de": "deu_Latn", "it": "ita_Latn", "pt": "por_Latn"}
CONCEPTS = {
    "Machine down": {
        "fr": "La machine est en panne.", "en": "The machine is down.", "es": "La máquina está averiada.",
        "de": "Die Maschine ist ausgefallen.", "it": "La macchina è guasta.", "pt": "A máquina está avariada."},
    "Part replaced": {
        "fr": "Nous avons remplacé la pièce.", "en": "We replaced the part.", "es": "Hemos cambiado la pieza.",
        "de": "Wir haben das Teil ersetzt.", "it": "Abbiamo sostituito il pezzo.", "pt": "Substituímos a peça."},
    "Waiting for spare part": {
        "fr": "Nous attendons la pièce de rechange.", "en": "We are waiting for the spare part.",
        "es": "Estamos esperando el repuesto.", "de": "Wir warten auf das Ersatzteil.",
        "it": "Stiamo aspettando il pezzo di ricambio.", "pt": "Estamos à espera da peça de reposição."},
    "Line restarted": {
        "fr": "La ligne a redémarré.", "en": "The line has restarted.", "es": "La línea ha vuelto a arrancar.",
        "de": "Die Linie läuft wieder.", "it": "La linea è ripartita.", "pt": "A linha voltou a funcionar."},
    "Overheating": {
        "fr": "Le moteur chauffe trop.", "en": "The motor is overheating.", "es": "El motor se está sobrecalentando.",
        "de": "Der Motor überhitzt.", "it": "Il motore si surriscalda.", "pt": "O motor está a sobreaquecer."},
    "Parts in quarantine": {
        "fr": "Les pièces sont en quarantaine.", "en": "The parts are in quarantine.",
        "es": "Las piezas están en cuarentena.", "de": "Die Teile sind in Quarantäne.",
        "it": "I pezzi sono in quarantena.", "pt": "As peças estão em quarentena."},
    "Stock shortage": {
        "fr": "Il manque des connecteurs en stock.", "en": "We are short of connectors in stock.",
        "es": "Faltan conectores en el almacén.", "de": "Im Lager fehlen Steckverbinder.",
        "it": "Mancano connettori in magazzino.", "pt": "Faltam conectores no armazém."},
    "Production lost": {
        "fr": "Nous avons perdu 45 minutes de production.", "en": "We lost 45 minutes of production.",
        "es": "Hemos perdido 45 minutos de producción.", "de": "Wir haben 45 Minuten Produktion verloren.",
        "it": "Abbiamo perso 45 minuti di produzione.", "pt": "Perdemos 45 minutos de produção."},
}


def main(out: str = "results/04_constellation.json") -> None:
    codec = ConceptCodec(backend="hf")
    rows = [(c, l, s) for c, d in CONCEPTS.items() for l, s in d.items()]
    emb = codec.encode([r[2] for r in rows], [LANGS[r[1]] for r in rows])
    v = emb / np.linalg.norm(emb, axis=1, keepdims=True)
    names = list(CONCEPTS)
    idx = {n: [i for i, r in enumerate(rows) if r[0] == n] for n in names}
    # Layout for the figure: PCA of the 8 concept centroids (the map), each translation drawn at its
    # real offset from its centroid in that same basis (x3 so the spread stays visible).
    cent = np.stack([v[idx[n]].mean(0) for n in names])
    cc = cent - cent.mean(0)
    _, _, vt = np.linalg.svd(cc, full_matrices=False)
    base = cc @ vt[:2].T
    xy = np.zeros((len(rows), 3))
    for k, n in enumerate(names):
        for i in idx[n]:
            xy[i, :2] = base[k] + 3 * ((v[i] - cent[k]) @ vt[:2].T)
    xy[:, :2] = (xy[:, :2] - xy[:, :2].min(0)) / (xy[:, :2].max(0) - xy[:, :2].min(0))
    sims = v @ v.T
    within = float(np.mean([sims[np.ix_(ix, ix)][np.triu_indices(len(ix), 1)].mean() for ix in idx.values()]))
    between = float(np.mean([sims[np.ix_(idx[a], idx[b])].mean() for a in names for b in names if a < b]))
    # retrieval: is the nearest other point always the same concept?
    s2 = sims.copy()
    np.fill_diagonal(s2, -1)
    nn_ok = float(np.mean([rows[int(np.argmax(s2[i]))][0] == rows[i][0] for i in range(len(rows))]))
    res = {
        "points": [{"concept": r[0], "lang": r[1], "text": r[2], "xyz": xy[i].round(4).tolist()} for i, r in enumerate(rows)],
        "mean_cos_same_concept": round(within, 3),
        "mean_cos_other_concepts": round(between, 3),
        "nearest_neighbour_same_concept": round(nn_ok, 3),
    }
    Path(out).parent.mkdir(exist_ok=True)
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print({k: v for k, v in res.items() if k != "points"})


if __name__ == "__main__":
    main(*sys.argv[1:])
