"""Record the exact driver, SQLAlchemy, Python and CUBRID versions of a test lane (#486).

Prints one ``name: version`` line per component and, when ``GITHUB_STEP_SUMMARY``
is set, appends the same data as a Markdown table. The CUBRID server version is
queried through each driver from ``CUBRID_TEST_URL``; credentials are never
printed. This script only reports: the required lane's pass/fail decision stays
with the pytest guard in ``test/conftest.py``.
"""

from __future__ import annotations

import importlib
import os
import platform
import sys
from importlib.metadata import PackageNotFoundError, version

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

# (label, distribution name) — CUBRIDdb is distributed as ``cubrid_python``.
_PACKAGES = (
    ("sqlalchemy-cubrid", "sqlalchemy-cubrid"),
    ("SQLAlchemy", "SQLAlchemy"),
    ("pycubrid", "pycubrid"),
    ("CUBRIDdb (cubrid_python)", "cubrid_python"),
)
_DRIVERS = (("pycubrid", "cubrid+pycubrid"), ("CUBRIDdb", "cubrid"))


def _package_version(dist: str) -> str:
    try:
        return version(dist)
    except PackageNotFoundError:
        return "not installed"


def _cubrid_build_version() -> str:
    """Return the compiled-in CUBRIDdb version, ``_cubrid.__version__`` (#1146).

    The distribution version alone does not tell the driver lines apart: the PyPI
    9.3.0 release installs as ``9.3.0.1`` with ``b'9.3.0.0001'`` compiled in, and a
    v11.3.0.51 source build reports ``b'11.3.0.0001'``.
    """
    try:
        raw = importlib.import_module("_cubrid").__version__
    except ImportError:
        return "not installed"
    except AttributeError:
        return "unknown"
    return raw.decode("ascii", "replace") if isinstance(raw, bytes) else str(raw)


def _server_version(url: str, drivername: str) -> str:
    try:
        engine = create_engine(make_url(url).set(drivername=drivername))
    except Exception as exc:
        return f"unavailable ({type(exc).__name__})"
    query_failed = False
    try:
        with engine.connect() as conn:
            result = str(conn.execute(text("SELECT VERSION()")).scalar_one())
    except Exception as exc:
        query_failed = True
        result = f"unavailable ({type(exc).__name__})"
    finally:
        try:
            engine.dispose()
        except Exception as exc:
            if not query_failed:
                result = f"unavailable ({type(exc).__name__} during cleanup)"
    return result


def collect() -> list[tuple[str, str]]:
    rows = [("Python", f"{platform.python_version()} ({platform.python_implementation()})")]
    rows += [(label, _package_version(dist)) for label, dist in _PACKAGES]
    rows.append(("CUBRIDdb _cubrid.__version__", _cubrid_build_version()))
    source_ref = os.environ.get("CUBRIDDB_SOURCE_REF")
    if source_ref:  # the cubrid-python git tag CI built CUBRIDdb from
        rows.append(("CUBRIDdb source ref", source_ref))
    url = os.environ.get("CUBRID_TEST_URL")
    for label, drivername in _DRIVERS:
        server = _server_version(url, drivername) if url else "CUBRID_TEST_URL not set"
        rows.append((f"CUBRID server via {label}", server))
    return rows


def _collapse_line_breaks(value: str) -> str:
    """Collapse CR/LF into spaces so Markdown headings and table rows stay on one line."""
    return str(value).replace("\r\n", " ").replace("\r", " ").replace("\n", " ")


def _normalize_cell(value: str) -> str:
    """Collapse CR/LF into spaces and escape pipes so Markdown table rows stay intact."""
    return _collapse_line_breaks(value).replace("|", "\\|")


def _md_code_cell(value: str) -> str:
    """Format a value as a CommonMark inline code span safe for Markdown table cells."""
    import re

    escaped = _normalize_cell(value)
    runs = [len(m.group(0)) for m in re.finditer(r"`+", escaped)]
    fence = "`" * (max(runs, default=0) + 1)
    if escaped.startswith("`") or escaped.endswith("`"):
        return f"{fence} {escaped} {fence}"
    return f"{fence}{escaped}{fence}"


def main() -> int:
    rows = collect()
    for name, value in rows:
        print(f"{name}: {value}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        title = _collapse_line_breaks(os.environ.get("VERSION_REPORT_TITLE", "Tested versions"))
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"### {title}\n\n| Component | Version |\n|---|---|\n")
            fh.writelines(
                f"| {_normalize_cell(name)} | {_md_code_cell(value)} |\n" for name, value in rows
            )
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
