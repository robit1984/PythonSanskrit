"""Two-way converter between Devanagari and Latin keyword spellings (v3.2).

The conversion works on the raw source text, token by token, using the same
lexical rules as the lexer. Only keyword spellings are rewritten: string
literals, comments, identifiers, numbers, operators and whitespace are copied
unchanged, so the layout of the file is preserved.
"""

from __future__ import annotations

from typing import List, Literal, Tuple

from .lexer import _is_ident_part, _is_ident_start
from .tokens import KEYWORDS, LATIN_ALIASES, LATIN_CANONICAL

Target = Literal["devanagari", "latin"]

# (start, end, kind) where kind is "kw" for a keyword spelling, otherwise "raw".
Span = Tuple[int, int, str]

_MULTI_DEV = sorted((k for k in KEYWORDS if " " in k), key=len, reverse=True)
_MULTI_LATIN = sorted((k for k in LATIN_ALIASES if " " in k), key=len, reverse=True)


def _scan(source: str) -> List[Span]:
    """Split source into spans, marking keyword spellings (Devanagari or Latin)."""
    spans: List[Span] = []
    i, n = 0, len(source)
    raw_start = 0

    def flush(until: int) -> None:
        if until > raw_start:
            spans.append((raw_start, until, "raw"))

    while i < n:
        ch = source[i]
        if ch == "#":
            j = source.find("\n", i)
            i = n if j == -1 else j
            continue
        if ch in ('"', "'"):
            j = i + 1
            while j < n:
                if source[j] == "\\":
                    j += 2
                    continue
                if source[j] == ch or source[j] == "\n":
                    j += 1
                    break
                j += 1
            i = min(j, n)
            continue

        matched = None
        for kw in _MULTI_DEV + _MULTI_LATIN:
            if source.startswith(kw, i):
                after = source[i + len(kw)] if i + len(kw) < n else ""
                before_ok = i == 0 or not _is_ident_part(source[i - 1])
                if before_ok and (not after or not _is_ident_part(after)):
                    matched = kw
                    break
        if matched:
            flush(i)
            spans.append((i, i + len(matched), "kw"))
            i += len(matched)
            raw_start = i
            continue

        if _is_ident_start(ch) and (i == 0 or not _is_ident_part(source[i - 1])):
            j = i + 1
            while j < n and _is_ident_part(source[j]):
                j += 1
            word = source[i:j]
            if word in KEYWORDS or word in LATIN_ALIASES:
                flush(i)
                spans.append((i, j, "kw"))
                raw_start = j
            i = j
            continue
        if _is_ident_part(ch):
            j = i + 1
            while j < n and _is_ident_part(source[j]):
                j += 1
            i = j
            continue
        i += 1
    flush(n)
    return spans


def _rewrite(word: str, target: str) -> str:
    if target == "devanagari":
        return LATIN_ALIASES.get(word, word)
    if word in LATIN_CANONICAL:
        return LATIN_CANONICAL[word]
    if word in LATIN_ALIASES:  # non-canonical Latin spelling -> canonical ASCII
        return LATIN_CANONICAL[LATIN_ALIASES[word]]
    return word


def convert_script(source: str, target: Target = "devanagari") -> str:
    """Rewrite keyword spellings in source to target ('devanagari' or 'latin').

    Strings and comments are never modified. The conversion is idempotent.
    """
    if target not in ("devanagari", "latin"):
        raise ValueError("target must be 'devanagari' or 'latin'")
    bom = ""
    if source.startswith("\ufeff"):
        bom, source = "\ufeff", source[1:]
    out: List[str] = []
    for start, end, kind in _scan(source):
        piece = source[start:end]
        out.append(_rewrite(piece, target) if kind == "kw" else piece)
    return bom + "".join(out)


def detect_script(source: str) -> str:
    """Return 'latin' if the source mostly uses Latin keyword spellings, else 'devanagari'."""
    body = source.lstrip("\ufeff")
    latin = dev = 0
    for start, end, kind in _scan(body):
        if kind != "kw":
            continue
        if body[start:end] in KEYWORDS:
            dev += 1
        else:
            latin += 1
    return "latin" if latin > dev else "devanagari"
