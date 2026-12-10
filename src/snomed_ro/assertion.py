"""Assertion pe baza cue-urilor si a sectiunii (stil NegEx/ConText, minimal).

Ordinea de prioritate: family > possible > absent > present.
Toate cue-urile sunt in forma normalizata (fara diacritice, litere mici).
TODO: scope (cue-ul sa afecteze doar mentiunea din apropiere, nu toata clauza), cue-uri suplimentare, evaluare separata.
"""
from __future__ import annotations

import re

from .preprocess import Clause

FAMILY_SECTIONS = ("ahc", "antecedente heredo")
FAMILY_CUES = ("tatal", "mama", "bunic", "bunica", "frate", "sora", "fiul", "fiica", "unchi", "matusa", "rude")
POSSIBLE_CUES = ("suspiciune", "posibil", "prezumtiv", "probabil", "nu se poate exclude", "de exclus", "suspect", "?")
ABSENT_CUES = ("neaga", "se exclude", "exclus", "exclusa", "fara ", "absent", "nu prezinta", "nu are ")


def _has(cues, text: str) -> bool:
    return any(re.search(r"(?<![a-z])" + re.escape(c), text) if c.isalpha() or c[0].isalpha() else c in text for c in cues)


def classify(clause: Clause) -> tuple[str, float]:
    """Intoarce (assertion, incredere in assertion). Increderile sunt PLACEHOLDER (necalibrate)."""
    t = clause.text
    if any(clause.section.startswith(s) for s in FAMILY_SECTIONS) or _has(FAMILY_CUES, t):
        return "family", 0.9
    if _has(POSSIBLE_CUES, t) or "prezumtiv" in clause.section:
        return "possible", 0.85
    if _has(ABSENT_CUES, t):
        return "absent", 0.85
    return "present", 0.9
