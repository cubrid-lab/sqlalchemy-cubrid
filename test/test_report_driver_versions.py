"""Offline unit tests for scripts/report_driver_versions.py Markdown escaping."""

from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from pathlib import Path
from unittest import mock

from scripts import report_driver_versions


class ReportDriverVersionsMarkdownTests(unittest.TestCase):
    def test_normalize_cell_escapes_pipes_and_crlf(self) -> None:
        self.assertEqual(
            report_driver_versions._normalize_cell("a|b\r\nc\nd\re"),
            "a\\|b c d e",
        )
        self.assertEqual(report_driver_versions._normalize_cell("1.2.3"), "1.2.3")

    def test_md_code_cell_handles_backticks_and_ordinary_values(self) -> None:
        self.assertEqual(report_driver_versions._md_code_cell("3.12.1"), "`3.12.1`")
        self.assertEqual(
            report_driver_versions._md_code_cell("v1`bad|line\nnext"),
            "``v1`bad\\|line next``",
        )
        self.assertEqual(
            report_driver_versions._md_code_cell("`edge`"),
            "`` `edge` ``",
        )

    def test_main_escapes_markdown_table_while_preserving_console_output(self) -> None:
        fake_rows = [
            ("Python", "3.12.1 (CPython)"),
            ("CUBRIDdb source ref", "tag|with`backtick\r\nand-newline"),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            summary_path = Path(tmpdir) / "summary.md"
            stdout = StringIO()
            env = {
                "GITHUB_STEP_SUMMARY": str(summary_path),
                "VERSION_REPORT_TITLE": "Report | v1\nSummary",
            }
            with (
                mock.patch.object(report_driver_versions, "collect", return_value=fake_rows),
                mock.patch.dict(os.environ, env, clear=False),
                mock.patch("sys.stdout", stdout),
            ):
                rc = report_driver_versions.main()

            self.assertEqual(rc, 0)
            console = stdout.getvalue()
            self.assertIn("CUBRIDdb source ref: tag|with`backtick\r\nand-newline\n", console)

            md = summary_path.read_text(encoding="utf-8")
            self.assertIn("### Report \\| v1 Summary\n", md)
            self.assertIn("| Python | `3.12.1 (CPython)` |\n", md)
            self.assertIn(
                "| CUBRIDdb source ref | ``tag\\|with`backtick and-newline`` |\n",
                md,
            )

    def test_main_regression_multi_backtick_padding_and_pipe_names(self) -> None:
        fake_rows = [
            ("Comp|Name\r\nTwo", "``padded``"),
            ("Driver", "v2``inner\nline"),
        ]
        with tempfile.TemporaryDirectory() as tmpdir:
            summary_path = Path(tmpdir) / "summary.md"
            stdout = StringIO()
            env = {
                "GITHUB_STEP_SUMMARY": str(summary_path),
                "VERSION_REPORT_TITLE": "Tested\r\nVersions",
            }
            with (
                mock.patch.object(report_driver_versions, "collect", return_value=fake_rows),
                mock.patch.dict(os.environ, env, clear=False),
                mock.patch("sys.stdout", stdout),
            ):
                rc = report_driver_versions.main()

            self.assertEqual(rc, 0)
            console = stdout.getvalue()
            self.assertIn("Comp|Name\r\nTwo: ``padded``\n", console)
            self.assertIn("Driver: v2``inner\nline\n", console)

            md = summary_path.read_text(encoding="utf-8")
            self.assertIn("### Tested Versions\n", md)
            self.assertIn("| Comp\\|Name Two | ``` ``padded`` ``` |\n", md)
            self.assertIn("| Driver | ```v2``inner line``` |\n", md)


if __name__ == "__main__":
    unittest.main()
