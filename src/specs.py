"""UVM variant 21 instruction set specifications."""

from dataclasses import dataclass

OPCODE_FIELD_NAME = "A"
BITS_INCLUSIVE_OFFSET = 1
MIN_UNSIGNED_VALUE = 0
BINARY_BASE = 2
MAX_VALUE_OFFSET = 1


@dataclass(frozen=True)
class FieldSpec:
    """Bit-field definition for an instruction opcode or operand."""

    name: str
    start_bit: int
    end_bit: int
    operand_key: str | None = None

    @property
    def bit_width(self) -> int:
        """Return field width in bits."""
        return self.end_bit - self.start_bit + BITS_INCLUSIVE_OFFSET

    @property
    def max_value(self) -> int:
        """Return maximum unsigned integer value fitting in the field."""
        return (BINARY_BASE ** self.bit_width) - MAX_VALUE_OFFSET


@dataclass(frozen=True)
class CommandSpec:
    """Layout and metadata of a single UVM command."""

    mnemonic: str
    opcode: int
    size_bytes: int
    fields: tuple[FieldSpec, ...]

    @property
    def operand_fields(self) -> tuple[FieldSpec, ...]:
        """Return fields populated from source JSON operands."""
        return tuple(
            field for field in self.fields if field.operand_key is not None
        )


COMMAND_SPECS: dict[str, CommandSpec] = {
    "load_const": CommandSpec(
        mnemonic="load_const",
        opcode=53,
        size_bytes=5,
        fields=(
            FieldSpec("A", 0, 5),
            FieldSpec("B", 6, 24, "const"),
            FieldSpec("C", 25, 35, "dst"),
        ),
    ),
    "read_mem": CommandSpec(
        mnemonic="read_mem",
        opcode=6,
        size_bytes=4,
        fields=(
            FieldSpec("A", 0, 5),
            FieldSpec("B", 6, 16, "dst"),
            FieldSpec("C", 17, 27, "src"),
        ),
    ),
    "write_mem": CommandSpec(
        mnemonic="write_mem",
        opcode=41,
        size_bytes=4,
        fields=(
            FieldSpec("A", 0, 5),
            FieldSpec("B", 6, 16, "src"),
            FieldSpec("C", 17, 27, "dst"),
        ),
    ),
    "gt": CommandSpec(
        mnemonic="gt",
        opcode=29,
        size_bytes=5,
        fields=(
            FieldSpec("A", 0, 5),
            FieldSpec("B", 6, 16, "left"),
            FieldSpec("C", 17, 27, "right"),
            FieldSpec("D", 28, 38, "dst"),
        ),
    ),
}
