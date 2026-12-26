"""Line-by-line explanation of a .pai program: source line -> generated Python (v3.2)."""

from __future__ import annotations

import unicodedata
from typing import List, Optional, Tuple

from .lexer import Lexer
from .parser import Parser
from .transpiler import Transpiler, transpile

Row = Tuple[int, str, Optional[str]]

_OPEN = ("LPAREN", "LBRACKET")
_CLOSE = ("RPAREN", "RBRACKET")


def _logical_lines(source: str) -> List[Tuple[int, int]]:
    """Return (first_line, last_line) ranges of logical lines.

    Physical lines are joined while brackets or braces are still open, and when
    the next physical line continues an else-if / else chain.
    """
    tokens = Lexer(source).tokenize()
    lines = source.lstrip("\ufeff").splitlines()
    total = len(lines)
    per_line: dict[int, list] = {}
    for tok in tokens:
        if tok.type != "EOF":
            per_line.setdefault(tok.line, []).append(tok)
    depth_after = [0] * (total + 2)
    depth = 0
    for ln in range(1, total + 1):
        for tok in per_line.get(ln, []):
            if tok.type in _OPEN:
                depth += 1
            elif tok.type in _CLOSE:
                depth -= 1
        depth_after[ln] = depth

    def extend(ln: int) -> int:
        while ln < total and depth_after[ln] > 0:
            ln += 1
        return ln

    ranges: List[Tuple[int, int]] = []
    ln = 1
    while ln <= total:
        start = ln
        ln = extend(ln)
        ranges.append((start, ln))
        ln += 1
    return ranges


def _transpile_fragment(fragment: str) -> Optional[str]:
    try:
        program = Parser(Lexer(fragment).tokenize()).parse()
    except Exception:
        return None
    return Transpiler().transpile(program)


def _fragment_python(text: str) -> Optional[str]:
    attempts = [text]
    trimmed = text.lstrip()
    while trimmed.startswith("}"):
        trimmed = trimmed[1:].lstrip()
        attempts.append(trimmed)
    # '} अन्यथायदि (усл.) {' / '} अन्यथा {' cannot stand alone: show them as if-headers.
    rewritten = []
    for attempt in attempts:
        head = attempt.lstrip()
        try:
            first = [t for t in Lexer(head).tokenize() if t.type != "NEWLINE"]
        except Exception:
            first = []
        if first and first[0].type == "ELIF":
            rewritten.append("यदि" + head[len(str(first[0].value)):])
        elif first and first[0].type == "ELSE":
            rewritten.append(None)
        rewritten.append(attempt)
    for attempt in rewritten:
        if attempt is None:
            return "else:"
        if not attempt.strip() or all(
            (not l.strip()) or l.strip().startswith("#") for l in attempt.splitlines()
        ):
            return ""
        got = _transpile_fragment(attempt)
        if got is None and not attempt.rstrip().endswith("}"):
            got = _transpile_fragment(attempt + "\n}")
            if got is not None:
                gl = got.splitlines()
                if gl and gl[-1].strip() == "pass":
                    gl = gl[:-1]
                got = "\n".join(gl)
        if got is not None:
            if attempt is not rewritten[0] and got.startswith("if "):
                got = "elif " + got[3:]
            elif attempt is not rewritten[0] and got.startswith("if("):
                got = "elif(" + got[3:]
            return got
    return None


def explain_rows(source: str) -> List[Row]:
    """Return rows (line_number, source_text, python_text or None for comments/blank).

    Raises LexerError / ParserError if the whole program is invalid.
    """
    transpile(source)
    lines = source.lstrip("\ufeff").splitlines()
    rows: List[Row] = []
    for start, end in _logical_lines(source):
        chunk = lines[start - 1 : end]
        text = "\n".join(chunk)
        if all((not l.strip()) or l.strip().startswith("#") for l in chunk):
            rows.append((start, text, None))
            continue
        rows.append((start, text, _fragment_python(text)))
    return rows


def _width(text: str) -> int:
    return sum(
        0 if unicodedata.combining(c) or unicodedata.category(c) in ("Mn", "Me") else 1
        for c in text
    )


def format_explain(source: str, filename: str | None = None) -> str:
    """Render the explanation as an aligned two-column table."""
    rows = explain_rows(source)
    left_header = ".pai" + ((" (" + filename + ")") if filename else "")
    right_header = "Python"
    num_w = max(2, len(str(max((r[0] for r in rows), default=1))))
    cells = []
    for start, text, py in rows:
        cells.append((str(start), text.split("\n"), [] if py is None else py.splitlines()))
    left_w = max([_width(left_header)] + [_width(l) for _, s, _ in cells for l in s] + [4])
    left_w = min(left_w, 64)
    sep_l = "-" * left_w
    out = [
        " " * num_w + " | " + left_header + " " * max(0, left_w - _width(left_header)) + " | " + right_header,
        "-" * num_w + "-+-" + sep_l + "-+-" + "-" * max(6, len(right_header)),
    ]
    for num, src_lines, py_lines in cells:
        count = max(len(src_lines), len(py_lines))
        for k in range(count):
            src = src_lines[k] if k < len(src_lines) else ""
            py = py_lines[k] if k < len(py_lines) else ""
            label = num if k == 0 else ""
            pad = " " * max(0, left_w - _width(src))
            line = label.rjust(num_w) + " | " + src + pad + " | " + py
            out.append(line.rstrip())
    return "\n".join(out)
