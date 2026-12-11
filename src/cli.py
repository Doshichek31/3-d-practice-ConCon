"""Command-line interface for the UVM assembler (stage 2)."""

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from src.encoder import (
    encode_program,
    format_program_bytes,
    write_binary_file,
)
from src.parser import AssemblyError, parse_program_file

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the assembler."""
    parser = argparse.ArgumentParser(
        description="UVM assembler: JSON source to binary machine code"
    )
    parser.add_argument(
        "source",
        help="Path to input JSON assembly file",
    )
    parser.add_argument(
        "output",
        help="Path to binary output file",
    )
    parser.add_argument(
        "-t",
        "--test",
        action="store_true",
        help="Print encoded machine bytes in specification test format",
    )
    return parser


def run_assembler(
    source_path: Path,
    output_path: Path,
    test_mode: bool,
) -> None:
    """Translate JSON assembly to binary code and save the output file."""
    instructions = parse_program_file(source_path)
    binary_data = encode_program(instructions)
    written_bytes = write_binary_file(output_path, binary_data)
    print(f"Размер двоичного файла: {written_bytes} байт")
    if test_mode and instructions:
        print(format_program_bytes(instructions))


def main(argv: Sequence[str] | None = None) -> int:
    """Run the assembler CLI and return a process exit code."""
    parser = build_argument_parser()
    args = parser.parse_args(argv)
    try:
        run_assembler(Path(args.source), Path(args.output), args.test)
    except AssemblyError as exc:
        print(f"Ошибка ассемблирования: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
