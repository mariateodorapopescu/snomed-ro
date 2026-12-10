"""Nivelul 1, partea de retrieval (STUB).

Contract de implementat:
    build_index(concept_texts: dict[int, list[str]]) -> Index        # EN + sinonime RO per concept
    top_k(index, clause_texts: list[str], k: int = 8) -> list[list[tuple[int, float]]]   # (concept_id, cosine) per clauza

Idei: bi-encoder multilingv (multilingual-e5-base cu prefixele "query: "/"passage: ", bge-m3, SapBERT).
La 126 de concepte ajunge cosine in numpy; la 350.000 ar fi un index ANN (HNSW/FAISS).
Rulare OFFLINE: ponderile se aduc cu scripts/fetch_models.sh, iar la rulare se seteaza HF_HUB_OFFLINE=1.
"""
from __future__ import annotations


def build_index(*args, **kwargs):
    raise NotImplementedError("Nivelul 1 (retrieval) nu e implementat inca.")


def top_k(*args, **kwargs):
    raise NotImplementedError("Nivelul 1 (retrieval) nu e implementat inca.")
