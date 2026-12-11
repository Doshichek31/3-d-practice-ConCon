"""Parser translating JSON assembly programs into IR instructions."""

import json
from pathlib import Path

from src.ir import Instruction
from src.specs import (
    COMMAND_SPECS,
    MIN_UNSIGNED_VALUE,
    OPCODE_FIELD_NAME,
    CommandSpec,
    FieldSpec,
)

OP_KEY = "op"


class AssemblyError(Exception):
    """Raised when source assembly input is invalid or unreadable."""


def validate_instruction_keys(
    raw_item: dict[object, object],
    spec: CommandSpec,
    index: int,
) -> None:
    """Ensure the instruction dictionary contains only expected keys."""
    expected_keys = {OP_KEY} | {
        field.operand_key
        for field in spec.operand_fields
        if field.operand_key is not None
    }
    actual_keys = set(raw_item.keys())
    missing = sorted(str(key) for key in expected_keys - actual_keys)
    extra = sorted(str(key) for key in actual_keys - expected_keys)
    if missing:
        keys_text = ", ".join(missing)
        raise AssemblyError(
            f"Command #{index} ({spec.mnemonic}) missing keys: {keys_text}"
        )
    if extra:
        keys_text = ", ".join(extra)
        raise AssemblyError(
            f"Command #{index} ({spec.mnemonic}) unknown keys: {keys_text}"
        )


def extract_field_value(
    raw_item: dict[object, object],
    field: FieldSpec,
    index: int,
) -> int:
    """Validate and extract an integer operand value for a field."""
    operand_key = field.operand_key
    value = raw_item[operand_key]
    if isinstance(value, bool) or not isinstance(value, int):
        raise AssemblyError(
            f"Command #{index} field '{operand_key}' must be an integer"
        )
    if value < MIN_UNSIGNED_VALUE or value > field.max_value:
        raise AssemblyError(
            f"Command #{index} field '{operand_key}'={value} "
            f"out of range [{MIN_UNSIGNED_VALUE}, {field.max_value}]"
        )
    return value


def parse_instruction(raw_item: object, index: int) -> Instruction:
    """Parse a single raw JSON object into an Instruction instance."""
    if not isinstance(raw_item, dict):
        raise AssemblyError(f"Command #{index} must be a JSON object")
    mnemonic = raw_item.get(OP_KEY)
    if not isinstance(mnemonic, str) or mnemonic not in COMMAND_SPECS:
        raise AssemblyError(
            f"Command #{index} has unknown or missing '{OP_KEY}'"
        )
    spec = COMMAND_SPECS[mnemonic]
    validate_instruction_keys(raw_item, spec, index)
    fields: dict[str, int] = {OPCODE_FIELD_NAME: spec.opcode}
    for field in spec.operand_fields:
        fields[field.name] = extract_field_value(raw_item, field, index)
    return Instruction(
        mnemonic=spec.mnemonic,
        size_bytes=spec.size_bytes,
        fields=fields,
    )


def parse_program_text(source_text: str) -> list[Instruction]:
    """Parse JSON assembly text into a list of IR instructions."""
    try:
        raw_program = json.loads(source_text)
    except json.JSONDecodeError as exc:
        raise AssemblyError(f"Invalid JSON syntax: {exc}") from exc
    if not isinstance(raw_program, list):
        raise AssemblyError("Program root in JSON must be a list of commands")
    return [
        parse_instruction(item, index)
        for index, item in enumerate(raw_program)
    ]


def parse_program_file(source_path: Path) -> list[Instruction]:
    """Read and parse a JSON assembly file into IR instructions."""
    try:
        content = source_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise AssemblyError(
            f"Failed to read source file '{source_path}': {exc}"
        ) from exc
    return parse_program_text(content)
