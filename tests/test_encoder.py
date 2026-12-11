"""Tests for IR-to-machine-code encoding according to UVM variant 21."""

from pathlib import Path
import unittest

from src.encoder import (
    encode_instruction,
    encode_program,
    format_program_bytes,
)
from src.ir import Instruction
from src.parser import AssemblyError, parse_program_file

SPEC_TESTS_PATH = (
    Path(__file__).resolve().parent.parent / "examples" / "spec_tests.json"
)
EXPECTED_SPEC_BYTES = bytes(
    [
        0x75,
        0x19,
        0x00,
        0x1C,
        0x00,
        0x06,
        0xA5,
        0xFE,
        0x02,
        0x29,
        0x28,
        0x24,
        0x00,
        0xDD,
        0x47,
        0x84,
        0x90,
        0x32,
    ]
)
SPEC_TOTAL_BYTES = 18


class EncoderTests(unittest.TestCase):
    """Verify binary encoding for all UVM variant 21 instructions."""

    def test_encode_load_const(self) -> None:
        """Encode load_const matches specification test bytes."""
        instruction = Instruction(
            mnemonic="load_const",
            size_bytes=5,
            fields={"A": 53, "B": 101, "C": 14},
        )
        self.assertEqual(
            encode_instruction(instruction),
            bytes([0x75, 0x19, 0x00, 0x1C, 0x00]),
        )

    def test_encode_read_mem(self) -> None:
        """Encode read_mem matches specification test bytes."""
        instruction = Instruction(
            mnemonic="read_mem",
            size_bytes=4,
            fields={"A": 6, "B": 660, "C": 383},
        )
        self.assertEqual(
            encode_instruction(instruction),
            bytes([0x06, 0xA5, 0xFE, 0x02]),
        )

    def test_encode_write_mem(self) -> None:
        """Encode write_mem matches specification test bytes."""
        instruction = Instruction(
            mnemonic="write_mem",
            size_bytes=4,
            fields={"A": 41, "B": 160, "C": 18},
        )
        self.assertEqual(
            encode_instruction(instruction),
            bytes([0x29, 0x28, 0x24, 0x00]),
        )

    def test_encode_gt(self) -> None:
        """Encode gt matches specification test bytes."""
        instruction = Instruction(
            mnemonic="gt",
            size_bytes=5,
            fields={"A": 29, "B": 287, "C": 66, "D": 809},
        )
        self.assertEqual(
            encode_instruction(instruction),
            bytes([0xDD, 0x47, 0x84, 0x90, 0x32]),
        )

    def test_encode_full_spec_program(self) -> None:
        """Whole specification test program encodes to exact 18 bytes."""
        instructions = parse_program_file(SPEC_TESTS_PATH)
        encoded = encode_program(instructions)
        self.assertEqual(len(encoded), SPEC_TOTAL_BYTES)
        self.assertEqual(encoded, EXPECTED_SPEC_BYTES)

    def test_format_program_bytes(self) -> None:
        """Formatted byte dump matches specification hex format."""
        instructions = parse_program_file(SPEC_TESTS_PATH)
        expected = "\n".join(
            [
                "0x75, 0x19, 0x00, 0x1C, 0x00",
                "0x06, 0xA5, 0xFE, 0x02",
                "0x29, 0x28, 0x24, 0x00",
                "0xDD, 0x47, 0x84, 0x90, 0x32",
            ]
        )
        self.assertEqual(format_program_bytes(instructions), expected)

    def test_encode_empty_program(self) -> None:
        """Empty program produces zero bytes."""
        self.assertEqual(encode_program([]), b"")

    def test_invalid_ir_raises(self) -> None:
        """Invalid IR mnemonic, missing fields, or bad values raise errors."""
        bad_cases = [
            Instruction("unknown", 4, {"A": 0}),
            Instruction("read_mem", 4, {"A": 6, "B": 1}),
            Instruction("read_mem", 4, {"A": 6, "B": True, "C": 1}),
            Instruction("read_mem", 4, {"A": 6, "B": -1, "C": 1}),
            Instruction("read_mem", 4, {"A": 6, "B": 2048, "C": 1}),
        ]
        for bad_instr in bad_cases:
            with self.subTest(bad_instr=bad_instr):
                with self.assertRaises(AssemblyError):
                    encode_instruction(bad_instr)
