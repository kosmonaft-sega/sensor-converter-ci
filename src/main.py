"""Точка входа конвертера температурных датчиков.

Отвечает только за I/O: чтение stdin/файла, интерактивный ввод, графический
интерфейс и печать отчёта. Чистая логика вынесена в :mod:`src.core`.
"""

from __future__ import annotations

import argparse
import codecs
import sys

try:
    from src.core import process
except ImportError:  # запуск без пакета (python src/main.py)
    from core import process  # type: ignore[no-redef]


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки.

    Returns:
        Настроенный экземпляр :class:`argparse.ArgumentParser`.
    """
    parser = argparse.ArgumentParser(
        description="Конвертер и валидатор температурных датчиков",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "-i",
        "--interactive",
        action="store_true",
        help="интерактивный ввод строк с клавиатуры",
    )
    group.add_argument(
        "-g",
        "--gui",
        action="store_true",
        help="графический интерфейс (tkinter)",
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="путь к файлу со строками датчиков",
    )
    return parser


def read_file_lines(path: str) -> list[str]:
    """Читает строки из файла, учитывая BOM (UTF-8/UTF-16).

    Args:
        path: Путь к файлу.

    Returns:
        Список строк файла без символов перевода строки.
    """
    with open(path, "rb") as handle:
        raw = handle.read()
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        # "utf-16" автоматически определяет порядок байт по BOM и не включает
        # сам BOM в результат.
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig")
    return text.splitlines()


def read_interactive() -> list[str]:
    """Читает строки интерактивно с клавиатуры.

    Ввод завершается пустой строкой, командами ``exit``/``quit`` или EOF
    (Ctrl+D в Unix, Ctrl+Z в Windows).

    Returns:
        Список введённых строк.
    """
    print("Вводите строки датчиков (sensor_id,value,unit).")
    print("Завершить ввод: пустая строка, 'exit'/'quit' или EOF (Ctrl+D / Ctrl+Z).")
    lines: list[str] = []
    while True:
        try:
            line = input("> ")
        except EOFError:
            print()
            break
        stripped = line.strip()
        if stripped.lower() in ("exit", "quit") or stripped == "":
            break
        lines.append(line)
    return lines


def print_report(report: list[str], summary: dict[str, int]) -> None:
    """Печатает отчёт и сводку в stdout.

    Args:
        report: Список строк отчёта.
        summary: Словарь со ключами ``Total``, ``OK``, ``Errors``.
    """
    for entry in report:
        print(entry)
    print(
        f"Total: {summary['Total']}, OK: {summary['OK']}, Errors: {summary['Errors']}"
    )


def main(argv: list[str] | None = None) -> int:
    """Точка входа программы.

    Поддерживает три режима источника данных:
    * графический интерфейс (``--gui`` / ``-g``);
    * интерактивный ввод с клавиатуры (``--interactive`` / ``-i``);
    * файл из позиционного аргумента или stdin (если stdin не терминал).

    Args:
        argv: Аргументы командной строки без имени программы.

    Returns:
        Код завершения (всегда 0).
    """
    if argv is None:
        argv = sys.argv[1:]

    args = build_parser().parse_args(argv)

    if args.gui:
        # Ленивый импорт, чтобы tkinter не был обязателен для остальных режимов.
        from src.gui import run_gui  # noqa: PLC0415

        run_gui()
        return 0

    if args.interactive:
        lines = read_interactive()
    elif args.file:
        lines = read_file_lines(args.file)
    elif sys.stdin.isatty():
        # Нет файла и stdin — терминал: переходим в интерактивный режим.
        lines = read_interactive()
    else:
        lines = sys.stdin.readlines()

    report, summary = process(lines)
    print_report(report, summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
