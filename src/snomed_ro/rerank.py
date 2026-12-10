"""Nivelul 1, partea de decizie (STUB).

Contract de implementat:
    score_pairs(clauses, candidates) -> list[dict]   # pentru fiecare (clauza, concept): probabilitati peste {nu, present, absent, possible, family}

Idei: cross-encoder (ex. bert-base-romanian-cased) antrenat pe perechi (clauza + context, descriere concept) cu negative hard din retrieval;
etichetele din dev nu au pozitii -> clauza pozitiva se alege prin supervizare slaba (cel mai bun scor de retrieval pentru conceptul etichetat).
Apoi un model mic (logistic/GBM) combina scorurile lexicon + retrieval + cross-encoder si se calibreaza in confidence.py.
"""
from __future__ import annotations


def score_pairs(*args, **kwargs):
    raise NotImplementedError("Nivelul 1 (reranker) nu e implementat inca.")
