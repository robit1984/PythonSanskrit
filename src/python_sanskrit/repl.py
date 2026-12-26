"""Interactive REPL for PythonSanskrit (v3.2).

Accepts Devanagari and Latin keyword spellings and keeps variables, functions
between inputs. Every snippet is checked by the same AST rules as the sandbox
(no imports, no dunder attributes) and runs with a restricted set of builtins.
"""

from __future__ import annotations

import ast
import sys
from typing import Any, Callable, Dict, List, Optional, TextIO

from .lexer import Lexer, LexerError
from .sandbox import SAFE_BUILTINS, SandboxError, _validate_python_ast
from .transpiler import transpile

PROMPT = "pai> "
CONT_PROMPT = "...  "

HELP_TEXT = """Команды REPL / REPL commands:
  :help          показать эту справку / show this help
  :py            показать Python, полученный из последнего ввода / show Python from the last input
  :keywords      таблица ключевых слов / keyword table
  :reset         очистить переменные сессии / clear session variables
  :exit, :quit   выход / exit (также Ctrl+D / Ctrl+Z)

Можно писать на деванагари (भवतु x = 2) или латиницей (bhavatu x = 2).
Блок, открытый скобкой { , продолжается на следующих строках до закрытия.
You can type in Devanagari or Latin transliteration. An open { block continues
on the next lines until it is closed."""


def _bracket_balance(source: str) -> int:
    """Open minus closed brackets, ignoring strings and comments. Unlexable input counts as balanced."""
    try:
        tokens = Lexer(source).tokenize()
    except LexerError:
        return 0
    depth = 0
    for tok in tokens:
        if tok.type in ("LBRACE", "LPAREN", "LBRACKET"):
            depth += 1
        elif tok.type in ("RBRACE", "RPAREN", "RBRACKET"):
            depth -= 1
    return depth


class ReplSession:
    """Stateful, sandboxed evaluation of REPL inputs."""

    def __init__(self) -> None:
        self.env: Dict[str, Any] = {}
        self.last_python: str = ""
        self.reset()

    def reset(self) -> None:
        self.env = {"__builtins__": dict(SAFE_BUILTINS)}

    def run(self, source: str) -> str:
        """Transpile and execute source; return captured stdout (plus a trailing expression value)."""
        import io
        from contextlib import redirect_stdout

        python_code = transpile(source, filename="<repl>")
        self.last_python = python_code
        tree = _validate_python_ast(python_code)
        assert isinstance(tree, ast.Module)

        tail_expr: Optional[ast.Expression] = None
        if tree.body and isinstance(tree.body[-1], ast.Expr):
            tail = tree.body.pop()
            tail_expr = ast.Expression(tail.value)

        buf = io.StringIO()
        with redirect_stdout(buf):
            exec(compile(tree, "<repl>", "exec"), self.env, self.env)  # noqa: S102
            if tail_expr is not None:
                value = eval(compile(tail_expr, "<repl>", "eval"), self.env, self.env)  # noqa: S307
                if value is not None:
                    print(repr(value))
        return buf.getvalue()


def run_repl(
    stdin: Optional[TextIO] = None,
    stdout: Optional[TextIO] = None,
    stderr: Optional[TextIO] = None,
    interactive: Optional[bool] = None,
) -> int:
    """Run the REPL loop. Streams default to sys.stdin/stdout/stderr."""
    stdin = stdin or sys.stdin
    stdout = stdout or sys.stdout
    stderr = stderr or sys.stderr
    if interactive is None:
        interactive = bool(getattr(stdin, "isatty", lambda: False)())

    from .telegram_runtime import format_keywords_table

    session = ReplSession()

    def write(text: str, stream: TextIO) -> None:
        stream.write(text)
        stream.flush()

    if interactive:
        write("PythonSanskrit REPL. Введите :help для справки, :exit для выхода.\n", stdout)

    buffer: List[str] = []
    while True:
        if interactive:
            write(CONT_PROMPT if buffer else PROMPT, stdout)
        line = stdin.readline()
        if line == "":
            if interactive:
                write("\n", stdout)
            if buffer and "\n".join(buffer).strip():
                pending, buffer = "\n".join(buffer), []
                try:
                    output = session.run(pending)
                    if output:
                        write(output if output.endswith("\n") else output + "\n", stdout)
                except Exception as exc:
                    write(str(exc) + "\n", stderr)
            break
        line = line.rstrip("\r\n")
        command = line.strip()

        if not buffer and command.startswith(":"):
            if command in (":exit", ":quit"):
                break
            if command == ":help":
                write(HELP_TEXT + "\n", stdout)
            elif command == ":py":
                write((session.last_python or "(пока ничего не выполнялось)") + "\n", stdout)
            elif command == ":keywords":
                write(format_keywords_table() + "\n", stdout)
            elif command == ":reset":
                session.reset()
                write("Сессия очищена.\n", stdout)
            else:
                write("Неизвестная команда " + command + ". Введите :help.\n", stdout)
            continue

        buffer.append(line)
        source = "\n".join(buffer)
        if _bracket_balance(source) > 0:
            continue
        buffer = []
        if not source.strip():
            continue
        try:
            output = session.run(source)
            if output:
                write(output if output.endswith("\n") else output + "\n", stdout)
        except SandboxError as exc:
            write(str(exc) + "\n", stderr)
        except Exception as exc:  # syntax errors carry friendly diagnostics
            write(str(exc) + "\n", stderr)
    return 0
