"""CLI tests for stage 1 of the UVM assembler."""

from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from src.cli import EXIT_ERROR, EXIT_SUCCESS, main

SPEC_TESTS_PATH = (
    Path(__file__).resolve().parent.parent / "examples" / "spec_tests.json"
)


class CliTests(unittest.TestCase):
    """Verify CLI argument handling and stage 1 output formats."""

    def test_cli_test_mode_prints_ir(self) -> None:
        """Test mode prints intermediate representation in spec format."""
        stdout_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "out.bin"
            with redirect_stdout(stdout_buf):
                code = main([str(SPEC_TESTS_PATH), str(output_path), "--test"])
            self.assertEqual(code, EXIT_SUCCESS)
            self.assertFalse(output_path.exists())
        expected = "\n".join(
            [
                "A=53, B=101, C=14",
                "A=6, B=660, C=383",
                "A=41, B=160, C=18",
                "A=29, B=287, C=66, D=809",
            ]
        )
        self.assertEqual(stdout_buf.getvalue().strip(), expected)

    def test_cli_normal_mode_prints_count(self) -> None:
        """Normal mode parses commands and prints the parsed command count."""
        stdout_buf = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp_dir:
            output_path = Path(tmp_dir) / "out.bin"
            with redirect_stdout(stdout_buf):
                code = main([str(SPEC_TESTS_PATH), str(output_path)])
            self.assertEqual(code, EXIT_SUCCESS)
        self.assertIn("4", stdout_buf.getvalue())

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
