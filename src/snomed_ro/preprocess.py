"""Preprocesare: normalizare, spargere in clauze, antete de sectiune.

Contract: `split_clauses(text)` intoarce o lista de `Clause` (text normalizat fara antet + antetul sectiunii in care se afla).
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass


def strip_diacritics(s: str) -> str:
    """Elimină diacriticele (inclusiv ş/ţ cu sedilă): ă→a, ș→s, ț→t etc."""
    s = unicodedata.normalize("NFD", s)
    return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def normalize(s: str) -> str:
    """lowercase + fara diacritice + spatii comprimate."""
    s = strip_diacritics(s).lower()
    return re.sub(r"[ \t]+", " ", s).strip()


_HEADER = re.compile(r"^\s*([^:\n]{2,60}?)\s*:\s*(.*)$", re.S)
_BULLET = re.compile(r"^\s*(?:[-\u2022*]|\d+[.)])\s*")
_SENT_SPLIT = re.compile(r";|\.\s+|\.$")
MAX_HEADER_WORDS = 6


@dataclass(frozen=True)
class Clause:
    text: str      # normalizat, fara antet si fara marcatori de lista
    section: str   # antetul normalizat al sectiunii ("" daca nu e)
    raw: str       # textul original al clauzei


def split_clauses(text: str) -> list[Clause]:
    """Sparge textul pe linii, apoi pe `;` si pe sfarsit de propozitie.

    Antetele de tipul `AHC:` sau `Diagnostic final:` seteaza sectiunea clauzelor urmatoare.
    Daca o linie contine DOAR antetul (ex. `Dg. la externare:`), sectiunea se pastreaza pe liniile urmatoare
    (liste cu `- ...`); altfel sectiunea se reseteaza la linie noua.
    """
    out: list[Clause] = []
    section, carry = "", False
    for line in text.split("\n"):
        if not carry:
            section = ""
        carry = False
        for piece in _SENT_SPLIT.split(line):
            piece = piece.strip()
            if not piece:
                continue
            body = piece
            m = _HEADER.match(piece)
            if m and len(m.group(1).split()) <= MAX_HEADER_WORDS:
                section = normalize(m.group(1))
                body = m.group(2).strip()
                if not body:
                    carry = True
                    continue
            body = _BULLET.sub("", body)
            if body:
                out.append(Clause(text=normalize(body), section=section, raw=piece))
    return out
