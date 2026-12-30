# test/test_report_driver_versions.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Offline checks for the CI driver-version report (#851)."""

from __future__ import annotations

import os
import tempfile
import unittest
from io import StringIO
from unittest import mock
from pathlib import Path

import pytest

from scripts import report_driver_versions


def test_collect_reports_missing_package_and_unset_url_without_database(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    versions = {
        "sqlalchemy-cubrid": "1.2.3",
        "SQLAlchemy": "2.1.1",
        "cubrid_python": "11.3.0.51",
    }

    def package_version(dist: str) -> str:
        if dist == "pycubrid":
            raise report_driver_versions.PackageNotFoundError(dist)
        return versions[dist]

    def unexpected_create_engine(*args: object, **kwargs: object) -> None:
        pytest.fail(f"create_engine called with {args!r}, {kwargs!r}")

    monkeypatch.setattr(report_driver_versions, "version", package_version)
    monkeypatch.setattr(report_driver_versions, "create_engine", unexpected_create_engine)
    monkeypatch.setattr(report_driver_versions, "_cubrid_build_version", lambda: "11.3.0.0001")
    monkeypatch.delenv("CUBRID_TEST_URL", raising=False)
    monkeypatch.setenv("CUBRIDDB_SOURCE_REF", "v0.0.0-test")

    rows = report_driver_versions.collect()

    assert rows[1:] == [
        ("sqlalchemy-cubrid", "1.2.3"),
        ("SQLAlchemy", "2.1.1"),
        ("pycubrid", "not installed"),
        ("CUBRIDdb (cubrid_python)", "11.3.0.51"),
        ("CUBRIDdb _cubrid.__version__", "11.3.0.0001"),
        ("CUBRIDdb source ref", "v0.0.0-test"),
        ("CUBRID server via pycubrid", "CUBRID_TEST_URL not set"),
        ("CUBRID server via CUBRIDdb", "CUBRID_TEST_URL not set"),
    ]


def test_collect_probes_each_driver_with_a_configured_url(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A configured URL probes both drivers in label order, without a connection (#1375)."""
    url = "cubrid+pycubrid://dba@localhost:33000/testdb"
    server_versions = {"cubrid+pycubrid": "11.4.0.1234", "cubrid": "10.2.0.8797"}
    probes: list[tuple[str, str]] = []

    def fake_server_version(url_arg: str, drivername: str) -> str:
        probes.append((url_arg, drivername))
        return server_versions[drivername]

    def unexpected_create_engine(*args: object, **kwargs: object) -> None:
        pytest.fail(f"create_engine called with {args!r}, {kwargs!r}")

    versions = {
        "sqlalchemy-cubrid": "1.12.4",
        "SQLAlchemy": "2.1.9",
        "pycubrid": "0.5.1",
        "cubrid_python": "11.3.0.51",
    }

    monkeypatch.setattr(report_driver_versions, "version", lambda dist: versions[dist])
    monkeypatch.setattr(report_driver_versions, "create_engine", unexpected_create_engine)
    monkeypatch.setattr(report_driver_versions, "_cubrid_build_version", lambda: "11.3.0.0001")
    monkeypatch.setattr(report_driver_versions, "_server_version", fake_server_version)
    monkeypatch.setenv("CUBRID_TEST_URL", url)
    monkeypatch.delenv("CUBRIDDB_SOURCE_REF", raising=False)

    rows = report_driver_versions.collect()

    assert probes == [(url, "cubrid+pycubrid"), (url, "cubrid")]
    assert rows[-2:] == [
        ("CUBRID server via pycubrid", "11.4.0.1234"),
        ("CUBRID server via CUBRIDdb", "10.2.0.8797"),
    ]


def test_server_probe_failure_reports_only_exception_type(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    password = "never-print-this-password"

    class CredentialProbeError(RuntimeError):
        pass

    class FailingConnection:
        def __enter__(self) -> None:
            raise CredentialProbeError(f"failed for dba:{password}")

        def __exit__(self, *args: object) -> None:
            return None

    class FakeEngine:
        disposed = False

        def connect(self) -> FailingConnection:
            return FailingConnection()

        def dispose(self) -> None:
            self.disposed = True

    engine = FakeEngine()
    monkeypatch.setattr(report_driver_versions, "create_engine", lambda url: engine)

    result = report_driver_versions._server_version(
        f"cubrid+pycubrid://dba:{password}@localhost:33000/testdb", "cubrid+pycubrid"
    )

    assert result == "unavailable (CredentialProbeError)"
    assert password not in result
    assert engine.disposed is True


def test_server_probe_engine_creation_failure_reports_only_exception_type(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    password = "never-print-this-password"

    class CredentialSetupError(RuntimeError):
        pass

    def fail_create_engine(url: object) -> None:
        raise CredentialSetupError(f"failed for dba:{password} at {url!r}")

    monkeypatch.setattr(report_driver_versions, "create_engine", fail_create_engine)

    result = report_driver_versions._server_version(
        f"cubrid+pycubrid://dba:{password}@localhost:33000/testdb", "cubrid+pycubrid"
    )

    assert result == "unavailable (CredentialSetupError)"
    assert password not in result


@pytest.mark.parametrize("query_fails", [False, True])
def test_collect_continues_after_disposal_failure(
    monkeypatch: pytest.MonkeyPatch, query_fails: bool
) -> None:
    class ProbeError(RuntimeError):
        pass

    class CleanupError(RuntimeError):
        pass

    attempts: list[str] = []

    class Engine:
        def __init__(self, driver: str) -> None:
            self.driver = driver

        def connect(self):
            from contextlib import nullcontext

            return nullcontext(self)

        def execute(self, _statement):
            if query_fails and self.driver == "cubrid+pycubrid":
                raise ProbeError("private query detail")
            return self

        def scalar_one(self) -> str:
            return "11.4.0.1234"

        def dispose(self) -> None:
            attempts.append(self.driver)
            if self.driver == "cubrid+pycubrid":
                raise CleanupError("private cleanup detail")

    monkeypatch.setenv("CUBRID_TEST_URL", "cubrid://dba@localhost:33000/testdb")
    monkeypatch.setattr(report_driver_versions, "create_engine", lambda url: Engine(url.drivername))
    rows = report_driver_versions.collect()
    expected = (
        "unavailable (ProbeError)" if query_fails else "unavailable (CleanupError during cleanup)"
    )
    assert rows[-2:] == [
        ("CUBRID server via pycubrid", expected),
        ("CUBRID server via CUBRIDdb", "11.4.0.1234"),
    ]
    assert attempts == ["cubrid+pycubrid", "cubrid"]


def test_main_appends_readable_step_summary(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rows = [
        ("Python", "3.12.0 (CPython)"),
        ("CUBRID server via pycubrid", "unavailable (ProbeError)"),
    ]
    summary = tmp_path / "summary.md"
    summary.write_text("Existing summary\n\n", encoding="utf-8")
    monkeypatch.setattr(report_driver_versions, "collect", lambda: rows)
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(summary))
    monkeypatch.setenv("VERSION_REPORT_TITLE", "Driver provenance")

    assert report_driver_versions.main() == 0

    assert capsys.readouterr().out == (
        "Python: 3.12.0 (CPython)\nCUBRID server via pycubrid: unavailable (ProbeError)\n"
    )
    assert summary.read_text(encoding="utf-8") == (
        "Existing summary\n\n"
        "### Driver provenance\n\n"
        "| Component | Version |\n"
        "|---|---|\n"
        "| Python | `3.12.0 (CPython)` |\n"
        "| CUBRID server via pycubrid | `unavailable (ProbeError)` |\n\n"
    )


@pytest.mark.parametrize(
    ("module", "expected"),
    [
        (type("Ext", (), {"__version__": b"9.3.0.0001"}), "9.3.0.0001"),
        (type("Ext", (), {"__version__": "11.3.0.0001"}), "11.3.0.0001"),
        (type("Ext", (), {}), "unknown"),
        (None, "not installed"),
    ],
    ids=["pypi-bytes", "source-str", "no-version", "missing"],
)
def test_cubrid_build_version_tells_the_driver_lines_apart(
    monkeypatch: pytest.MonkeyPatch, module: object, expected: str
) -> None:
    """The PyPI 9.3.0 release and a v11.3.0.51 build differ in _cubrid.__version__ (#1146)."""

    def import_module(name: str) -> object:
        assert name == "_cubrid"
        if module is None:
            raise ImportError(name)
        return module

    monkeypatch.setattr(report_driver_versions.importlib, "import_module", import_module)
    assert report_driver_versions._cubrid_build_version() == expected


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
            self.assertIn("### Report | v1 Summary\n", md)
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
