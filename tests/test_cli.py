"""CLI tests for stage 2 of the UVM assembler."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from src.cli import EXIT_ERROR, EXIT_SUCCESS, main
from tests.test_encoder import EXPECTED_SPEC_BYTES

SPEC_TESTS_PATH = (
    Path(__file__).resolve().parent.parent / "examples" / "spec_tests.json"
)


class CliTests(unittest.TestCase):
    """Verify CLI binary output, byte count reporting, and test mode."""

    def test_cli_test_mode_writes_binary_and_prints_bytes(self) -> None:
        """Test mode writes machine code and prints size and hex bytes."""
        stdout_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "out.bin"
            with redirect_stdout(stdout_buf):
                code = main([str(SPEC_TESTS_PATH), str(output_path), "--test"])
            self.assertEqual(code, EXIT_SUCCESS)
            self.assertEqual(output_path.read_bytes(), EXPECTED_SPEC_BYTES)
        expected = "\n".join(
            [
                "Размер двоичного файла: 18 байт",
                "0x75, 0x19, 0x00, 0x1C, 0x00",
                "0x06, 0xA5, 0xFE, 0x02",
                "0x29, 0x28, 0x24, 0x00",
                "0xDD, 0x47, 0x84, 0x90, 0x32",
            ]
        )
        self.assertEqual(stdout_buf.getvalue().strip(), expected)

    def test_cli_normal_mode_writes_binary_and_prints_size(self) -> None:
        """Normal mode writes binary file and prints only its byte size."""
        stdout_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "nested" / "out.bin"
            with redirect_stdout(stdout_buf):
                code = main([str(SPEC_TESTS_PATH), str(output_path)])
            self.assertEqual(code, EXIT_SUCCESS)
            self.assertEqual(output_path.read_bytes(), EXPECTED_SPEC_BYTES)
        self.assertEqual(
            stdout_buf.getvalue().strip(),
            "Размер двоичного файла: 18 байт",
        )

    def test_cli_missing_source_returns_error(self) -> None:
        """Missing input file returns non-zero exit code and stderr info."""
        stderr_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            missing_src = Path(tmp_dir) / "missing.json"
            output_path = Path(tmp_dir) / "out.bin"
            with redirect_stderr(stderr_buf):
                code = main([str(missing_src), str(output_path)])
        self.assertEqual(code, EXIT_ERROR)
        self.assertTrue(stderr_buf.getvalue().strip())
