"""Tests for JSON assembly parsing and intermediate representation."""

import json
from pathlib import Path
import tempfile
import unittest

from src.ir import format_program_ir
from src.parser import (
    AssemblyError,
    parse_program_file,
    parse_program_text,
)

SPEC_TESTS_PATH = (
    Path(__file__).resolve().parent.parent / "examples" / "spec_tests.json"
)
SPEC_COUNT = 4
FIRST_INDEX = 0
SECOND_INDEX = 1
THIRD_INDEX = 2
FOURTH_INDEX = 3


class ParserTests(unittest.TestCase):
    """Verify translation of JSON commands into IR field dictionaries."""

    def test_spec_program_fields(self) -> None:
        """All four specification test commands decode to expected fields."""
        instructions = parse_program_file(SPEC_TESTS_PATH)
        self.assertEqual(len(instructions), SPEC_COUNT)
        self.assertEqual(
            instructions[FIRST_INDEX].fields,
            {"A": 53, "B": 101, "C": 14},
        )
        self.assertEqual(
            instructions[SECOND_INDEX].fields,
            {"A": 6, "B": 660, "C": 383},
        )
        self.assertEqual(
            instructions[THIRD_INDEX].fields,
            {"A": 41, "B": 160, "C": 18},
        )
        self.assertEqual(
            instructions[FOURTH_INDEX].fields,
            {"A": 29, "B": 287, "C": 66, "D": 809},
        )

    def test_format_program_ir(self) -> None:
        """Formatted IR matches the specification field-value notation."""
        instructions = parse_program_file(SPEC_TESTS_PATH)
        expected = "\n".join(
            [
                "A=53, B=101, C=14",
                "A=6, B=660, C=383",
                "A=41, B=160, C=18",
                "A=29, B=287, C=66, D=809",
            ]
        )
        self.assertEqual(format_program_ir(instructions), expected)

    def test_invalid_json_raises(self) -> None:
        """Malformed JSON input raises AssemblyError."""
        with self.assertRaises(AssemblyError):
            parse_program_text("{invalid")

    def test_non_list_root_raises(self) -> None:
        """Non-list JSON root raises AssemblyError."""
        with self.assertRaises(AssemblyError):
            parse_program_text('{"op": "load_const"}')

    def test_non_dict_command_raises(self) -> None:
        """Non-object command entry raises AssemblyError."""
        with self.assertRaises(AssemblyError):
            parse_program_text("[42]")

    def test_unknown_command_raises(self) -> None:
        """Unknown mnemonic raises AssemblyError."""
        payload = json.dumps([{"op": "unknown"}])
        with self.assertRaises(AssemblyError):
            parse_program_text(payload)

    def test_missing_and_extra_keys_raise(self) -> None:
        """Missing or unexpected operand keys raise AssemblyError."""
        missing_payload = json.dumps([{"op": "load_const", "const": 1}])
        extra_payload = json.dumps(
            [{"op": "read_mem", "dst": 1, "src": 2, "extra": 3}]
        )
        with self.assertRaises(AssemblyError):
            parse_program_text(missing_payload)
        with self.assertRaises(AssemblyError):
            parse_program_text(extra_payload)

    def test_invalid_operand_types_and_ranges_raise(self) -> None:
        """Non-integer, boolean, negative, or overflowing values fail."""
        bad_cases = [
            [{"op": "load_const", "const": True, "dst": 1}],
            [{"op": "load_const", "const": "10", "dst": 1}],
            [{"op": "load_const", "const": -1, "dst": 1}],
            [{"op": "load_const", "const": 524288, "dst": 1}],
            [{"op": "load_const", "const": 1, "dst": 2048}],
        ]
        for case in bad_cases:
            with self.subTest(case=case):
                with self.assertRaises(AssemblyError):
                    parse_program_text(json.dumps(case))

    def test_missing_file_raises(self) -> None:
        """Unreadable source file raises AssemblyError."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing = Path(tmp_dir) / "absent.json"
            with self.assertRaises(AssemblyError):
                parse_program_file(missing)
