"""Тесты для конвертера и валидатора температурных датчиков."""

import io
import sys
import unittest

from src.core import (
    MAX_CELSIUS,
    MIN_CELSIUS,
    SensorError,
    convert_to_celsius,
    parse_line,
    process,
    validate,
)
from src.main import main


class TestParseLine(unittest.TestCase):
    def test_valid_line(self):
        self.assertEqual(
            parse_line("S001,23.5,C"),
            {"sensor_id": "S001", "value": 23.5, "unit": "C"},
        )

    def test_fields_with_spaces_are_stripped(self):
        self.assertEqual(
            parse_line(" S042 , -5 , F "),
            {"sensor_id": "S042", "value": -5.0, "unit": "F"},
        )

    def test_malformed_line(self):
        with self.assertRaises(SensorError) as ctx:
            parse_line("S001,23.5")
        self.assertEqual(str(ctx.exception), "malformed line")

    def test_too_many_fields(self):
        with self.assertRaises(SensorError) as ctx:
            parse_line("S001,23.5,C,extra")
        self.assertEqual(str(ctx.exception), "malformed line")

    def test_value_not_a_number(self):
        with self.assertRaises(SensorError) as ctx:
            parse_line("S001,abc,C")
        self.assertEqual(str(ctx.exception), "value not a number")

    def test_empty_value(self):
        with self.assertRaises(SensorError) as ctx:
            parse_line("S001,,C")
        self.assertEqual(str(ctx.exception), "value not a number")


class TestConvertToCelsius(unittest.TestCase):
    def test_celsius_unchanged(self):
        self.assertEqual(convert_to_celsius(23.5, "C"), 23.5)

    def test_fahrenheit_freezing(self):
        self.assertEqual(convert_to_celsius(32, "F"), 42.0)  # намеренная поломка (demo)

    def test_fahrenheit_boiling(self):
        self.assertEqual(convert_to_celsius(212, "F"), 100.0)

    def test_rounding_to_two_decimals(self):
        self.assertEqual(convert_to_celsius(100, "F"), 37.78)

    def test_negative_fahrenheit(self):
        self.assertEqual(convert_to_celsius(-40, "F"), -40.0)


class TestValidate(unittest.TestCase):
    def test_valid_c(self):
        validate({"sensor_id": "S001", "value": 23.5, "unit": "C"})

    def test_valid_f(self):
        validate({"sensor_id": "S042", "value": 212, "unit": "F"})

    def test_boundary_min_ok(self):
        validate({"sensor_id": "S001", "value": MIN_CELSIUS, "unit": "C"})

    def test_boundary_max_ok(self):
        validate({"sensor_id": "S001", "value": MAX_CELSIUS, "unit": "C"})

    def test_invalid_sensor_id(self):
        with self.assertRaises(SensorError) as ctx:
            validate({"sensor_id": "BAD", "value": 10, "unit": "C"})
        self.assertEqual(str(ctx.exception), "invalid sensor_id")

    def test_invalid_sensor_id_too_few_digits(self):
        with self.assertRaises(SensorError):
            validate({"sensor_id": "S1", "value": 10, "unit": "C"})

    def test_unknown_unit(self):
        with self.assertRaises(SensorError) as ctx:
            validate({"sensor_id": "S001", "value": 10, "unit": "K"})
        self.assertEqual(str(ctx.exception), "unknown unit")

    def test_lowercase_unit_rejected(self):
        with self.assertRaises(SensorError):
            validate({"sensor_id": "S001", "value": 10, "unit": "c"})

    def test_out_of_range_below_min(self):
        with self.assertRaises(SensorError):
            validate({"sensor_id": "S001", "value": -300, "unit": "C"})

    def test_out_of_range_above_max(self):
        with self.assertRaises(SensorError):
            validate({"sensor_id": "S001", "value": 2000, "unit": "C"})

    def test_out_of_range_from_fahrenheit(self):
        with self.assertRaises(SensorError):
            validate({"sensor_id": "S001", "value": -500, "unit": "F"})


class TestProcess(unittest.TestCase):
    def test_mixed_input(self):
        lines = [
            "S001,23.5,C",
            "S002,100,F",
            "",
            "   ",
            "BAD,10,C",
            "S003,abc,C",
            "S004,50,K",
            "S005,-300,C",
            "S006,2000,C",
            "S007,-273.15,C",
            "S008,1000,C",
        ]
        report, summary = process(lines)

        self.assertEqual(summary, {"Total": 9, "OK": 4, "Errors": 5})
        self.assertEqual(report[0], "S001: 23.50 C")
        self.assertEqual(report[1], "S002: 37.78 C")
        self.assertEqual(report[2], "ERROR: invalid sensor_id")
        self.assertEqual(report[3], "ERROR: value not a number")
        self.assertEqual(report[4], "ERROR: unknown unit")
        self.assertEqual(report[5], "ERROR: out of range")
        self.assertEqual(report[6], "ERROR: out of range")
        self.assertEqual(report[7], "S007: -273.15 C")
        self.assertEqual(report[8], "S008: 1000.00 C")

    def test_only_empty_lines(self):
        report, summary = process(["", "   ", "\t"])
        self.assertEqual(report, [])
        self.assertEqual(summary, {"Total": 0, "OK": 0, "Errors": 0})


class TestMain(unittest.TestCase):
    def test_main_reads_stdin(self):
        old_stdin, old_stdout = sys.stdin, sys.stdout
        sys.stdin = io.StringIO("S001,0,C\nBAD,1,C\n")
        sys.stdout = io.StringIO()
        try:
            code = main([])
            output = sys.stdout.getvalue()
        finally:
            sys.stdin, sys.stdout = old_stdin, old_stdout

        self.assertEqual(code, 0)
        self.assertIn("S001: 0.00 C", output)
        self.assertIn("ERROR: invalid sensor_id", output)
        self.assertIn("Total: 2, OK: 1, Errors: 1", output)


if __name__ == "__main__":
    unittest.main()
