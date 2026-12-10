"""Incredere si rutare auto/review.

PLACEHOLDER: `match_confidence` da valori constante. Pasul real (de facut):
  1. increderi out-of-fold,  2. calibrare (Platt / isotonic),  3. `pick_threshold` pe limita Wilson,
  4. marja de siguranta pentru shift (praguri alese pe evaluarea cea mai pesimista).
"""
from __future__ import annotations

import math
from typing import Sequence

DEFAULT_AUTO_THRESHOLD = 0.95


def match_confidence(how: str, score: float) -> float:
    """Incredere (placeholder) in concept, din tipul potrivirii."""
    if how == "exact":
        return 0.9
    return 0.5 + 0.4 * max(0.0, (score - 0.88) / 0.12)  # fuzzy: 0.5 .. 0.9


def combine(concept_conf: float, assertion_conf: float) -> float:
    """Increderea perechii (concept, assertion) = minimul celor doua."""
    return min(concept_conf, assertion_conf)


def wilson_interval(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Interval Wilson pentru o proportie k/n."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def pick_threshold(confidences: Sequence[float], correct: Sequence[bool], max_error: float = 0.05) -> float | None:
    """Cel mai mic prag t astfel incat limita superioara Wilson a erorii predictiilor cu incredere >= t sa fie <= max_error.

    `confidences`/`correct` trebuie sa vina din predictii out-of-fold. Intoarce None daca niciun prag nu respecta conditia.
    """
    pairs = sorted(zip(confidences, correct), reverse=True)
    best = None
    wrong = 0
    for i, (c, ok) in enumerate(pairs, start=1):
        wrong += (not ok)
        if i < len(pairs) and pairs[i][0] == c:
            continue  # evalueaza doar la granite de prag
        _, hi = wilson_interval(wrong, i)
        if hi <= max_error:
            best = c
    return best
