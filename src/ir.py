"""Intermediate representation structures for the UVM assembler."""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class Instruction:
    """Parsed UVM command stored as named integer fields."""

    mnemonic: str
    size_bytes: int
    fields: dict[str, int]

    def format_fields(self) -> str:
        """Return fields formatted as comma-separated key=value pairs."""
        parts = [f"{name}={value}" for name, value in self.fields.items()]
        return ", ".join(parts)


def format_program_ir(instructions: Sequence[Instruction]) -> str:
    """Format an intermediate program representation for test output."""
    return "\n".join(item.format_fields() for item in instructions)
