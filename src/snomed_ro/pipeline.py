"""Orchestrare: text -> clauze -> potriviri lexicon -> assertion -> specificitate -> incredere -> rutare.

(Fisier adaugat fata de schema din plan; leaga modulele intre ele si contine CLI-ul `predict`.)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from .assertion import classify
from .confidence import DEFAULT_AUTO_THRESHOLD, combine, match_confidence
from .lexicon import load_lexicon, match_clause
from .preprocess import split_clauses

ROOT = Path(__file__).resolve().parents[2]
OUT_COLUMNS = ["id", "concept_id", "assertion", "confidence", "route"]


def load_relations(path: str | Path) -> dict[int, set[int]]:
    """parent_id -> {child_id, ...}"""
    df = pd.read_csv(path, dtype={"parent_id": "int64", "child_id": "int64"})
    rel: dict[int, set[int]] = {}
    for p, c in zip(df.parent_id, df.child_id):
        rel.setdefault(int(p), set()).add(int(c))
    return rel


def apply_specificity(cands: dict[int, tuple[str, float]], relations: dict[int, set[int]]) -> dict[int, tuple[str, float]]:
    """Daca apar parinte si copil in acelasi fragment, ramane doar copilul (regula 'cel mai specific concept")."""
    drop = {p for p, children in relations.items() if p in cands and children & cands.keys()}
    return {c: v for c, v in cands.items() if c not in drop}


def predict_text(text: str, lexicon, relations) -> dict[int, tuple[str, float]]:
    """concept_id -> (assertion, incredere). Un concept apare cel mult o data per fragment (se pastreaza cel mai increzator)."""
    cands: dict[int, tuple[str, float]] = {}
    for clause in split_clauses(text):
        for m in match_clause(clause.text, lexicon):
            assertion, a_conf = classify(clause)
            conf = combine(match_confidence(m.how, m.score), a_conf)
            if m.concept_id not in cands or conf > cands[m.concept_id][1]:
                cands[m.concept_id] = (assertion, conf)
    return apply_specificity(cands, relations)


def predict_df(df: pd.DataFrame, lexicon, relations, auto_threshold: float) -> pd.DataFrame:
    rows = []
    for fid, text in zip(df["id"], df["text"]):
        for cid, (assertion, conf) in predict_text(str(text), lexicon, relations).items():
            rows.append((fid, cid, assertion, round(conf, 4), "auto" if conf >= auto_threshold else "review"))
    return pd.DataFrame(rows, columns=OUT_COLUMNS)


def default_threshold() -> float:
    f = ROOT / "models" / "auto_threshold.json"
    if f.exists():
        return float(json.loads(f.read_text())["threshold"])
    return DEFAULT_AUTO_THRESHOLD


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="predict", description="Propune coduri SNOMED pentru fragmente de text.")
    ap.add_argument("input", help="CSV cu coloanele id,text")
    ap.add_argument("output", help="CSV de iesire: id,concept_id,assertion,confidence,route")
    ap.add_argument("--lexicon", default=str(ROOT / "data" / "lexicon_ro.csv"))
    ap.add_argument("--relations", default=str(ROOT / "data" / "concept_relations.csv"))
    ap.add_argument("--concepts", default=str(ROOT / "data" / "raw" / "concepts.csv"))
    ap.add_argument("--threshold", type=float, default=None, help="prag auto (implicit: models/auto_threshold.json sau 0.95)")
    a = ap.parse_args(argv)

    concepts = pd.read_csv(a.concepts)
    lexicon = load_lexicon(a.lexicon, valid_ids=set(map(int, concepts.concept_id)))
    relations = load_relations(a.relations)
    df = pd.read_csv(a.input)
    missing = {"id", "text"} - set(df.columns)
    if missing:
        raise SystemExit(f"Lipsesc coloanele: {sorted(missing)}")
    out = predict_df(df, lexicon, relations, a.threshold if a.threshold is not None else default_threshold())
    Path(a.output).parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(a.output, index=False)
    print(f"{len(df)} fragmente -> {len(out)} coduri ({(out.route == 'auto').sum()} auto) -> {a.output}")


if __name__ == "__main__":
    main()
