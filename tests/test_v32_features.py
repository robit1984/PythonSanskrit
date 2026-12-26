"""Tests for PythonSanskrit v3.2: Latin keywords, fmt converter, explain and REPL."""

import io
import subprocess
import sys
from pathlib import Path

import pytest

from python_sanskrit import __version__, convert_script, transpile
from python_sanskrit.cli import main as cli_main
from python_sanskrit.explain import explain_rows, format_explain
from python_sanskrit.lexer import Lexer
from python_sanskrit.repl import ReplSession, run_repl
from python_sanskrit.script_convert import detect_script
from python_sanskrit.tokens import KEYWORDS, LATIN_ALIASES, LATIN_CANONICAL

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
SRC = ROOT / "src"


def test_version_is_3_2():
    assert __version__ == "3.2.0"


def test_every_devanagari_keyword_has_latin_spelling():
    for kw in KEYWORDS:
        assert kw in LATIN_CANONICAL, kw
        assert LATIN_ALIASES[LATIN_CANONICAL[kw]] == kw


@pytest.mark.parametrize("path", sorted(EXAMPLES.glob("*.pai")), ids=lambda p: p.name)
def test_latin_version_of_examples_gives_same_python(path):
    source = path.read_text(encoding="utf-8")
    latin = convert_script(source, "latin")
    assert latin != source
    assert transpile(latin) == transpile(source)
    assert convert_script(latin, "devanagari") == source


def test_latin_aliases_in_lexer():
    tokens = Lexer("bhavatu x = 5\nyadi (x adhikam 2) { asti x iti udghoshaya }").tokenize()
    types = [t.type for t in tokens if t.type not in ("NEWLINE", "EOF")]
    assert types[:2] == ["ASSIGN", "IDENT"]
    assert "IF" in types and "GT" in types and "PRINT" in types and "PRINT_END" in types


@pytest.mark.parametrize(
    "latin, devanagari",
    [
        ("anyathayadi", "अन्यथायदि"),
        ("punaḥ", "पुनः"),
        ("kāryam", "कार्यम्"),
        ("śūnyam", "शून्यम्"),
        ("antaḥ", "अन्तः"),
        ("ānaya", "आनय"),
        ("cha", "च"),
        ("ca", "च"),
        ("va", "वा"),
        ("na", "न"),
    ],
)
def test_iast_and_variant_aliases(latin, devanagari):
    assert convert_script(latin, "devanagari") == devanagari


def test_latin_program_with_logic_and_loops():
    src = """
    karyam check(n) {
        yadi (n samam 0 va n nyunam 0) {
            pratyavartaya asatyam
        }
        pratyavartaya satyam
    }
    punahparyantam (i = 0, 3) {
        asti check(i)
    }
    """
    py = transpile(src)
    assert "def check(n):" in py
    assert "or" in py
    assert "return False" in py and "return True" in py
    assert "for i in range(0, 3):" in py


def test_latin_alias_does_not_match_inside_identifier():
    tokens = Lexer("bhavatu yadi2 = 1\nbhavatu nastik = 2").tokenize()
    idents = [t.value for t in tokens if t.type == "IDENT"]
    assert "yadi2" in idents and "nastik" in idents


def test_convert_script_keeps_strings_and_comments():
    src = (
        "# टिप्पणी: यदि और asti остаются\n"
        "भवतु text = \"यदि asti yadi bhavatu\"  # यदि yadi\n"
        "अस्ति text\n"
        "भवतु q = 'escaped \\\" यदि' \n"
    )
    latin = convert_script(src, "latin")
    assert latin.splitlines()[0] == "# टिप्पणी: यदि और asti остаются"
    assert '\"यदि asti yadi bhavatu\"' in latin
    assert "# यदि yadi" in latin
    assert "'escaped \\\" यदि'" in latin
    assert latin.splitlines()[1].startswith("bhavatu text")
    assert latin.splitlines()[2].startswith("asti text")
    dev = convert_script(latin, "devanagari")
    assert dev == src


def test_convert_is_idempotent_and_detects_script():
    src = (EXAMPLES / "basics_v2.pai").read_text(encoding="utf-8")
    latin = convert_script(src, "latin")
    assert convert_script(latin, "latin") == latin
    assert convert_script(src, "devanagari") == src
    assert detect_script(src) == "devanagari"
    assert detect_script(latin) == "latin"
    with pytest.raises(ValueError):
        convert_script(src, "klingon")


def test_convert_preserves_bom_and_crlf():
    src = "\ufeffभवतु x = 1\r\nअस्ति x\r\n"
    assert convert_script(src, "latin") == "\ufeffbhavatu x = 1\r\nasti x\r\n"


def test_cli_fmt_stdout_and_in_place(tmp_path, capsys):
    f = tmp_path / "prog.pai"
    original = (EXAMPLES / "fibonacci.pai").read_text(encoding="utf-8")
    f.write_text(original, encoding="utf-8")

    assert cli_main(["fmt", str(f), "--to-latin"]) == 0
    out = capsys.readouterr().out
    assert "karyam fib(n)" in out
    assert f.read_text(encoding="utf-8") == original  # stdout mode does not modify the file

    assert cli_main(["fmt", str(f), "--to-latin", "--in-place"]) == 0
    capsys.readouterr()
    assert "karyam fib(n)" in f.read_text(encoding="utf-8")
    assert cli_main(["run", str(f)]) == 0
    assert "[0, 1, 1, 2, 3, 5, 8, 13]" in capsys.readouterr().out

    assert cli_main(["fmt", str(f), "--to-devanagari", "--in-place"]) == 0
    capsys.readouterr()
    assert f.read_text(encoding="utf-8") == original


def test_cli_fmt_requires_direction(tmp_path):
    f = tmp_path / "a.pai"
    f.write_text("अस्ति 1\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        cli_main(["fmt", str(f)])
    with pytest.raises(SystemExit):
        cli_main(["fmt", str(f), "--to-latin", "--to-devanagari"])


def test_cli_fmt_missing_file(capsys):
    assert cli_main(["fmt", "no_such_file.pai", "--to-latin"]) == 2


def test_explain_maps_lines_to_python():
    src = (EXAMPLES / "basics_v2.pai").read_text(encoding="utf-8")
    rows = {start: py for start, _, py in explain_rows(src)}
    assert rows[2] == "x = 5"
    assert rows[4] == "if (x > 0):"
    assert rows[6] == "elif (x == 0):"
    assert rows[8] == "else:"
    assert rows[13] == "while (x > 0):"
    assert rows[20] == "for i in range(1, 6):"
    assert rows[1] is None  # comment


def test_cli_explain(capsys):
    assert cli_main(["explain", str(EXAMPLES / "fibonacci.pai")]) == 0
    out = capsys.readouterr().out
    assert "Python" in out
    assert "def fib(n):" in out
    assert "कार्यम् fib(n)" in out
    latin = convert_script((EXAMPLES / "fibonacci.pai").read_text(encoding="utf-8"), "latin")
    assert "return n" in format_explain(latin)


def test_cli_explain_reports_syntax_error(tmp_path):
    bad = tmp_path / "bad.pai"
    bad.write_text("यदि (सत्यम्) { अस्ति 1\n", encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-m", "python_sanskrit.cli", "explain", str(bad)],
        capture_output=True, text=True, encoding="utf-8",
        env={"PYTHONPATH": str(SRC), "PYTHONIOENCODING": "utf-8"},
    )
    assert proc.returncode == 1
    assert "ParserError" in proc.stderr
    assert "Traceback" not in proc.stderr


def _repl(text):
    out, err = io.StringIO(), io.StringIO()
    rc = run_repl(stdin=io.StringIO(text), stdout=out, stderr=err, interactive=False)
    return rc, out.getvalue(), err.getvalue()


def test_repl_keeps_state_and_supports_latin():
    rc, out, err = _repl(
        "भवतु x = 6\n"
        "x * 7\n"
        "bhavatu y = x + 1\n"
        "asti y\n"
        "yadi (y adhikam 2) {\n"
        "asti \"block ok\"\n"
        "}\n"
        ":py\n"
        ":quit\n"
    )
    assert rc == 0
    assert err == ""
    lines = out.splitlines()
    assert lines[0] == "42"
    assert lines[1] == "7"
    assert lines[2] == "block ok"
    assert 'print("block ok")' in out or "print('block ok')" in out


def test_repl_commands_and_errors():
    rc, out, err = _repl(":help\n:unknown\nयदि (1) {\n:py\nasti (\n:reset\n:exit\nअस्ति 1\n")
    assert rc == 0
    assert ":py" in out
    assert "Неизвестная команда" in out
    assert "ParserError" in err or "LexerError" in err
    assert "1" not in out.splitlines()[-1:]  # nothing executed after :exit
    rc2, out2, _ = _repl(":exit\nअस्ति 1\n")
    assert rc2 == 0 and out2 == ""


def test_repl_sandbox_blocks_imports_and_dunder():
    rc, out, err = _repl("आनय os\nअस्ति (1).__class__\n:exit\n")
    assert rc == 0
    assert "запрещён" in err


def test_repl_session_direct():
    s = ReplSession()
    assert s.run("bhavatu a = 2") == ""
    assert s.run("a * 21") == "42\n"
    s.reset()
    with pytest.raises(Exception):
        s.run("asti a")
