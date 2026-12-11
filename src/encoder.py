"""Translator from intermediate representation to UVM machine code."""

from collections.abc import Sequence
from pathlib import Path

from src.ir import Instruction
from src.parser import AssemblyError
from src.specs import COMMAND_SPECS, MIN_UNSIGNED_VALUE, FieldSpec

LITTLE_ENDIAN = "little"
INITIAL_WORD = 0


def read_ir_field_value(
    instruction: Instruction,
    field: FieldSpec,
) -> int:
    """Read and validate an integer field value from an IR instruction."""
    if field.name not in instruction.fields:
        raise AssemblyError(
            f"Instruction '{instruction.mnemonic}' missing '{field.name}'"
        )
    value = instruction.fields[field.name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise AssemblyError(
            f"Field '{field.name}' of '{instruction.mnemonic}' must be int"
        )
    if value < MIN_UNSIGNED_VALUE or value > field.max_value:
        raise AssemblyError(
            f"Field '{field.name}'={value} out of range "
            f"[{MIN_UNSIGNED_VALUE}, {field.max_value}]"
        )
    return value


def encode_instruction(instruction: Instruction) -> bytes:
    """Encode a single IR instruction into little-endian machine bytes."""
    spec = COMMAND_SPECS.get(instruction.mnemonic)
    if spec is None:
        raise AssemblyError(f"Unknown instruction '{instruction.mnemonic}'")
    packed_word = INITIAL_WORD
    for field in spec.fields:
        value = read_ir_field_value(instruction, field)
        packed_word |= value << field.start_bit
    return packed_word.to_bytes(spec.size_bytes, byteorder=LITTLE_ENDIAN)


def encode_program(instructions: Sequence[Instruction]) -> bytes:
    """Encode a sequence of IR instructions into a single byte stream."""
    return b"".join(encode_instruction(item) for item in instructions)


def format_instruction_bytes(encoded: bytes) -> str:
    """Format instruction bytes as comma-separated 0xNN tokens."""
    return ", ".join(f"0x{byte_value:02X}" for byte_value in encoded)


def format_program_bytes(instructions: Sequence[Instruction]) -> str:
    """Format all encoded instructions one command per line."""
    lines = [
        format_instruction_bytes(encode_instruction(item))
        for item in instructions
    ]
    return "\n".join(lines)


def write_binary_file(output_path: Path, payload: bytes) -> int:
    """Write machine code bytes to disk and return written byte count."""
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_bytes(payload)
    except OSError as exc:
        raise AssemblyError(
            f"Failed to write output file '{output_path}': {exc}"
        ) from exc
    return len(payload)
