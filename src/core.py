"""Чистая логика конвертера и валидатора температурных датчиков.

Не содержит I/O (нет print/input/открытия файлов). Только функции,
структуры данных и исключения.
"""

from __future__ import annotations

import re
from typing import Any

SENSOR_ID_RE = re.compile(r"^S\d{3}$")
MIN_CELSIUS = -273.15
MAX_CELSIUS = 1000.0
VALID_UNITS = ("C", "F")


class SensorError(Exception):
    """Исключение ошибки валидации одной строки датчика."""

    pass


def parse_line(line: str) -> dict[str, Any]:
    """Разбирает строку ввода на датчик, значение и единицу.

    Args:
        line: Строка формата ``sensor_id,value,unit``.

    Returns:
        Словарь с ключами ``sensor_id``, ``value``, ``unit``.

    Raises:
        SensorError: Если строка не имеет трёх полей или ``value`` не число.
    """
    parts = line.split(",")
    if len(parts) != 3:
        raise SensorError("malformed line")
    sensor_id, value_str, unit = (part.strip() for part in parts)
    try:
        value = float(value_str)
    except ValueError:
        raise SensorError("value not a number") from None
    return {"sensor_id": sensor_id, "value": value, "unit": unit}


def validate(parsed: dict[str, Any]) -> None:
    """Проверяет разобранную строку на соответствие правилам.

    Args:
        parsed: Результат :func:`parse_line`.

    Raises:
        SensorError: При неверном ``sensor_id``, единице или выходе за
            диапазон температур в Цельсиях.
    """
    sensor_id = parsed["sensor_id"]
    if not SENSOR_ID_RE.match(sensor_id):
        raise SensorError("invalid sensor_id")

    unit = parsed["unit"]
    if unit not in VALID_UNITS:
        raise SensorError("unknown unit")

    celsius = convert_to_celsius(parsed["value"], unit)
    if celsius < MIN_CELSIUS or celsius > MAX_CELSIUS:
        raise SensorError("out of range")


def convert_to_celsius(value: float, unit: str) -> float:
    """Конвертирует температуру в Цельсий.

    Args:
        value: Температура.
        unit: ``"C"`` или ``"F"``.

    Returns:
        Температура в Цельсиях, округлённая до двух знаков после запятой.
    """
    if unit == "C":
        return round(value, 2)
    return round((value - 32) * 5 / 9, 2)


def process(lines: list[str]) -> tuple[list[str], dict[str, int]]:
    """Обрабатывает строки ввода и формирует отчёт со сводкой.

    Пустые строки и строки из пробелов игнорируются и не попадают в сводку.

    Args:
        lines: Список строк ввода.

    Returns:
        Кортеж ``(строки_отчёта, сводка)``, где сводка — словарь с ключами
        ``Total``, ``OK``, ``Errors``.
    """
    report: list[str] = []
    total = 0
    ok = 0
    errors = 0

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        total += 1
        try:
            parsed = parse_line(stripped)
            validate(parsed)
            celsius = convert_to_celsius(parsed["value"], parsed["unit"])
            report.append(f"{parsed['sensor_id']}: {celsius:.2f} C")
            ok += 1
        except SensorError as exc:
            report.append(f"ERROR: {exc}")
            errors += 1

    summary: dict[str, int] = {"Total": total, "OK": ok, "Errors": errors}
    return report, summary
