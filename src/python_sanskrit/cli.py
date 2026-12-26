"""Command-line interface for PythonSanskrit (.pai)."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__
from .lexer import LexerError
from .parser import ParserError
from .telegram_runtime import format_keywords_table
from .transpiler import transpile
from .explain import format_explain
from .script_convert import convert_script


def run_file(path: Path, *, extra_globals: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Read, transpile, and execute a .pai file."""
    source = path.read_text(encoding="utf-8")
    py_code = transpile(source, filename=str(path))
    env: Dict[str, Any] = {"__name__": "__main__", "__file__": str(path)}
    if extra_globals:
        env.update(extra_globals)
    exec(compile(py_code, str(path), "exec"), env, env)  # noqa: S102
    return env


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="python-sanskrit",
        description="PythonSanskrit — транспайлер санскритского диалекта Python (.pai)",
    )
    p.add_argument("--version", action="version", version=f"PythonSanskrit {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="Выполнить .pai файл")
    p_run.add_argument("file", type=Path, help="Путь к .pai файлу")

    p_tr = sub.add_parser("transpile", help="Показать сгенерированный Python-код")
    p_tr.add_argument("file", type=Path, help="Путь к .pai файлу")
    p_tr.add_argument("-o", "--output", type=Path, default=None, help="Сохранить .py в файл")

    p_bot = sub.add_parser("bot", help="Запустить Telegram-бота на санскрите (.pai)")
    p_bot.add_argument(
        "file",
        type=Path,
        nargs="?",
        default=Path("examples/telegram_bot.pai"),
        help="Путь к .pai файлу бота (по умолчанию examples/telegram_bot.pai)",
    )

    sub.add_parser("keywords", help="Показать таблицу санскритских ключевых слов")

    p_fmt = sub.add_parser(
        "fmt",
        help="Переписать ключевые слова в деванагари или латиницу (строки и комментарии не меняются)",
    )
    p_fmt.add_argument("file", type=Path, help="Путь к .pai файлу")
    direction = p_fmt.add_mutually_exclusive_group(required=True)
    direction.add_argument("--to-devanagari", action="store_true", help="Латинские ключевые слова -> деванагари")
    direction.add_argument("--to-latin", action="store_true", help="Ключевые слова деванагари -> латиница (ASCII)")
    p_fmt.add_argument("--in-place", action="store_true", help="Записать результат в тот же файл")

    sub.add_parser("repl", help="Интерактивная оболочка (деванагари и латиница)")

    p_ex = sub.add_parser("explain", help="Построчный разбор: строка .pai -> сгенерированный Python")
    p_ex.add_argument("file", type=Path, help="Путь к .pai файлу")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "keywords":
        print(format_keywords_table())
        return 0

    if args.command == "repl":
        from .repl import run_repl
        return run_repl()

    file_path: Path = args.file
    if not file_path.is_file():
        print(f"Файл не найден: {file_path}", file=sys.stderr)
        return 2

    try:
        if args.command == "fmt":
            source = file_path.read_text(encoding="utf-8")
            target = "devanagari" if args.to_devanagari else "latin"
            result = convert_script(source, target)
            if args.in_place:
                if result != source:
                    file_path.write_text(result, encoding="utf-8", newline="")
                print(f"Готово: {file_path} -> {target}")
            else:
                sys.stdout.write(result)
            return 0

        if args.command == "explain":
            print(format_explain(file_path.read_text(encoding="utf-8"), filename=str(file_path)))
            return 0

        if args.command == "transpile":
            py_code = transpile(file_path.read_text(encoding="utf-8"), filename=str(file_path))
            if args.output:
                args.output.write_text(py_code + "\n", encoding="utf-8")
                print(f"Сохранено в {args.output}")
            else:
                print(py_code)
            return 0

        if args.command in ("run", "bot"):
            run_file(file_path)
            return 0
    except (LexerError, ParserError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
