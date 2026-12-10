"""Lexicon romanesc: potrivire exacta, pe prefix (stem) si fuzzy (greseli de tastare).

CSV: `concept_id,term,type,sursa`, unde `type` in {stem, abbr, exact}.
  * abbr  : abreviere, potrivire exacta pe cuvant intreg (ex. BPOC, FiA)
  * exact : expresie, potrivire exacta pe cuvinte intregi
  * stem  : expresie, potrivire exacta pe inceput de cuvant (acopera flexiuni: 'hipertensiunea arteriala")
Fuzzy: doar pentru termeni lungi, fara cifre si care nu sunt abrevieri.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from rapidfuzz import fuzz

from .preprocess import normalize

FUZZY_MIN_LEN = 8
FUZZY_THRESHOLD = 88  # scala rapidfuzz: 0-100


@dataclass(frozen=True)
class Entry:
    concept_id: int
    term: str   # normalizat
    kind: str   # stem | abbr | exact
    pattern: re.Pattern


@dataclass(frozen=True)
class Match:
    concept_id: int
    term: str
    how: str      # "exact" | "fuzzy"
    score: float  # 0..1


def _compile(term: str, kind: str) -> re.Pattern:
    t = re.escape(term)
    tail = "" if kind == "stem" else r"(?![a-z0-9])"
    return re.compile(r"(?<![a-z0-9])" + t + tail)


def load_lexicon(path: str | Path, valid_ids: set[int] | None = None) -> list[Entry]:
    df = pd.read_csv(path, dtype={"concept_id": "int64"})
    entries = []
    for r in df.itertuples():
        cid = int(r.concept_id)
        if valid_ids is not None and cid not in valid_ids:
            raise ValueError(f"concept_id {cid} din lexicon nu e in concepts.csv")
        term = normalize(str(r.term))
        kind = str(r.type).strip().lower()
        if kind not in {"stem", "abbr", "exact"}:
            raise ValueError(f"type necunoscut: {kind!r}")
        entries.append(Entry(cid, term, kind, _compile(term, kind)))
    return entries


def match_clause(clause_text: str, lexicon: list[Entry]) -> list[Match]:
    """Toate potrivirile unei clauze (text deja normalizat). Un singur rezultat per concept (cel mai bun)."""
    best: dict[int, Match] = {}
    for e in lexicon:
        if e.pattern.search(clause_text):
            m = Match(e.concept_id, e.term, "exact", 1.0)
        elif (e.kind != "abbr" and len(e.term) >= FUZZY_MIN_LEN and not any(ch.isdigit() for ch in e.term)):
            s = fuzz.partial_ratio(e.term, clause_text)
            if s < FUZZY_THRESHOLD:
                continue
            m = Match(e.concept_id, e.term, "fuzzy", s / 100.0)
        else:
            continue
        cur = best.get(e.concept_id)
        if cur is None or (m.how == "exact" and cur.how != "exact") or (m.how == cur.how and m.score > cur.score):
            best[e.concept_id] = m
    return list(best.values())
