"""Evaluare pe triple (id, concept_id, assertion) + raport pentru ruta `auto`.

Corectitudine stricta: o predictie e corecta daca SI conceptul SI assertion-ul coincid cu eticheta.
TODO: CV pe grupuri de sabloane, leave-concept-out, bootstrap pe fragmente (vezi notebook 05/06).
"""
from __future__ import annotations

import argparse
import json

import pandas as pd

from .confidence import wilson_interval


def _triples(df: pd.DataFrame) -> set[tuple]:
    return set(zip(df["id"], df["concept_id"].astype(int), df["assertion"]))


def _pairs(df: pd.DataFrame) -> set[tuple]:
    return set(zip(df["id"], df["concept_id"].astype(int)))


def _prf(tp: int, n_pred: int, n_gold: int) -> dict:
    p = tp / n_pred if n_pred else 0.0
    r = tp / n_gold if n_gold else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": round(p, 4), "recall": round(r, 4), "f1": round(f, 4), "tp": tp, "n_pred": n_pred, "n_gold": n_gold}


def evaluate(pred: pd.DataFrame, gold: pd.DataFrame) -> dict:
    pt, gt = _triples(pred), _triples(gold)
    pp, gp = _pairs(pred), _pairs(gold)
    res = {"triple": _prf(len(pt & gt), len(pt), len(gt)), "concept_only": _prf(len(pp & gp), len(pp), len(gp))}
    gold_assert = {(i, c): a for i, c, a in gt}
    matched = [(i, c, a) for i, c, a in pt if (i, c) in gold_assert]
    res["assertion_accuracy_on_matched_concepts"] = round(sum(gold_assert[(i, c)] == a for i, c, a in matched) / len(matched), 4) if matched else None

    auto = pred[pred["route"] == "auto"]
    at = _triples(auto)
    n, k = len(at), len(at & gt)
    lo, hi = wilson_interval(n - k, n)
    res["auto"] = {
        "n_auto": n,
        "n_review": int((pred["route"] == "review").sum()),
        "precision_auto": round(k / n, 4) if n else None,
        "error_auto": round((n - k) / n, 4) if n else None,
        "error_auto_wilson_upper": round(hi, 4) if n else None,
        "gold_covered_by_auto": round(k / len(gt), 4),
        "target_error_max": 0.05,
    }
    return res


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="evaluate")
    ap.add_argument("pred"); ap.add_argument("gold"); ap.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    res = evaluate(pd.read_csv(a.pred), pd.read_csv(a.gold))
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
