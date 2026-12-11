"""Command-line interface for the UVM assembler (stage 1)."""

import argparse
from collections.abc import Sequence
from pathlib import Path
import sys

from src.ir import format_program_ir
from src.parser import AssemblyError, parse_program_file

EXIT_SUCCESS = 0
EXIT_ERROR = 1


def build_argument_parser() -> argparse.ArgumentParser:
    """Create the CLI argument parser for the assembler."""
    parser = argparse.ArgumentParser(
        description="UVM assembler: JSON source to intermediate representation"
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
        help="Print intermediate representation fields in test mode",
    )
    return parser


def run_assembler(
    source_path: Path,
    output_path: Path,
    test_mode: bool,
) -> None:
    """Translate source assembly into IR and print summary or test output."""
    _ = output_path
    instructions = parse_program_file(source_path)
    if test_mode:
        if instructions:
            print(format_program_ir(instructions))
        return
    print(f"Разобрано команд: {len(instructions)}")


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
