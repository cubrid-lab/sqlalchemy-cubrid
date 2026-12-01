# scripts/report_test_results.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Write ``summary.json`` and a console summary from a pytest JUnit file (#1019).

``make test`` runs pytest with ``--junitxml`` and ``--cov-report=xml`` under
``test-results/test/`` and then calls this helper, which reads both files back and
writes ``summary.json``. The lane name and every path are arguments, so another lane
(for example a live-database one) can reuse it; coverage is optional.

Status:

* ``PASS``: pytest exited 0, nothing failed or errored, every expected file parsed
  and the coverage threshold (when given) is met.
* ``FAIL``: pytest exited non-zero, a test failed or errored, or coverage is below
  the threshold.
* ``INCOMPLETE``: pytest exited 0 but the JUnit file (or the coverage file, which is
  required whenever a threshold is given) is missing or unreadable, or holds no test case, 

With ``--require-executed`` (the live lane, #1020) a run in which no test passed,
failed, errored, xfailed or xpassed (every case skipped, as ``scripts/check_not_all_skipped.py``
judges a pytest log) is ``INCOMPLETE``, never ``PASS``; ``executed`` in ``summary.json``
says whether any test ran. ``--reason`` records why a run stopped early (a refused or
failed lifecycle) as a problem.

The exit status is 0 only for ``PASS``. A strict ``xpass`` is reported as a failure
by pytest and is counted as ``xpassed`` (not ``failed``); a non-strict ``xpass`` is a
plain pass in JUnit and counts as ``passed``.

Usage::

    python -m scripts.report_test_results --lane test --junit J.xml \
        --coverage C.xml --threshold 95 --pytest-exit 0 --output summary.json
    python -m scripts.report_test_results step-summary --summary summary.json \
        --title "Unit tests (Python 3.12)" >> "$GITHUB_STEP_SUMMARY"

``environment`` writes ``environment.json`` (Python, SQLAlchemy, driver and CUBRID
versions, platform, command; never credentials) next to a live lane's ``summary.json``.

``aggregate`` writes ``make verify``'s ``test-results/verify/summary.json`` (#1020) from
its phases, in order: ``--phase NAME=EXIT`` (or ``NAME=not-run``), optionally with
``:SUMMARY`` naming the phase's own ``summary.json``. A phase is ``PASS`` only when it
exited 0 and its summary (when it has one) is ``PASS``; ``verify`` is ``FAIL`` when a phase
failed, ``INCOMPLETE`` when one did not run or proved nothing, and ``PASS`` otherwise.
``--copy-junit NAME=PATH`` copies a lane's JUnit file to ``junit/NAME.xml`` and
``--environment PATH`` the live lane's ``environment.json``; the configured secrets
(``CUBRID_PASSWORD`` and URL passwords, also percent-encoded and XML-escaped) are replaced
with ``***`` in every copy, and a file that cannot be copied keeps the summary from ``PASS``.

``step-summary`` prints the one-line summary of a ``summary.json`` as Markdown for the
GitHub job summary (#1021). It always exits 0 and says so when the file is missing or
unreadable, so a publishing step never hides the failure of the test step before it.
"""

from __future__ import annotations

import argparse
import html
import json
import math
import os
import platform
import re
import sys
import urllib.parse
from collections.abc import Mapping
from importlib import metadata
from pathlib import Path
from xml.etree.ElementTree import ParseError

from defusedxml import ElementTree

SCHEMA_VERSION = 1
COUNT_KEYS = ("selected", "passed", "failed", "errors", "skipped", "xfailed", "xpassed")
# Outcomes that prove a test body ran (the same meaning as check_not_all_skipped.py).
EXECUTED_KEYS = ("passed", "failed", "errors", "xfailed", "xpassed")
# Distribution names a driver is installed under; the first one found is reported.
DRIVER_DISTRIBUTIONS = {
    "pycubrid": ("pycubrid",),
    "cubriddb": ("CUBRID-Python", "cubrid-python", "CUBRIDdb"),
}


def parse_junit(path: Path) -> dict[str, int]:
    """Count the outcomes of the ``<testcase>`` records in a pytest JUnit file.

    pytest writes one record per failing phase, so a test whose call and teardown both
    fail has two records. ``selected`` counts each test once (by class name and name);
    every failure and error is still counted. A test with a failure or error is never
    also counted as passed, skipped or xfailed.
    """
    counts = dict.fromkeys(COUNT_KEYS, 0)
    clean: dict[tuple[str, str], str] = {}
    bad: set[tuple[str, str]] = set()
    root = ElementTree.parse(path).getroot()
    for case in root.iter("testcase"):
        key = (case.get("classname") or "", case.get("name") or "")
        clean.setdefault(key, "passed")
        if case.find("error") is not None:
            counts["errors"] += 1
            bad.add(key)
        elif (failure := case.find("failure")) is not None:
            if "XPASS(strict)" in (failure.get("message") or ""):
                counts["xpassed"] += 1
            else:
                counts["failed"] += 1
            bad.add(key)
        elif (skipped := case.find("skipped")) is not None:
            clean[key] = "xfailed" if skipped.get("type") == "pytest.xfail" else "skipped"
    counts["selected"] = len(clean)
    for key, outcome in clean.items():
        if key not in bad:
            counts[outcome] += 1
    return counts


def parse_coverage(path: Path) -> float:
    """Total line coverage, in percent, from a Cobertura ``coverage.xml``."""
    root = ElementTree.parse(path).getroot()
    raw = root.attrib["line-rate"]
    rate = float(raw)
    if not math.isfinite(rate) or not 0.0 <= rate <= 1.0:
        raise ValueError(f"invalid line-rate {raw!r}: expected a finite value in [0, 1]")
    return round(rate * 100, 2) + 0.0


def build_summary(
    *,
    lane: str,
    junit: Path,
    coverage: Path | None,
    threshold: float | None,
    pytest_exit: int,
    require_executed: bool = False,
    reason: str = "",
) -> dict[str, object]:
    """Read the result files and return the ``summary.json`` document."""
    problems: list[str] = [reason] if reason else []
    counts: dict[str, int] | None = None
    try:
        counts = parse_junit(junit)
    except (OSError, ParseError) as exc:
        problems.append(f"cannot read JUnit file {junit}: {exc}")
    percent: float | None = None
    if coverage is None and threshold is not None:
        problems.append("a coverage threshold was given without a coverage file")
    if coverage is not None:
        try:
            percent = parse_coverage(coverage)
        except (OSError, ParseError, KeyError, ValueError) as exc:
            problems.append(f"cannot read coverage file {coverage}: {exc}")
    threshold_met: bool | None = None
    if threshold is not None and percent is not None:
        threshold_met = percent >= threshold

    failing = pytest_exit != 0 or threshold_met is False
    if counts is not None and (counts["failed"] or counts["errors"] or counts["xpassed"]):
        failing = True
    executed = None if counts is None else any(counts[key] for key in EXECUTED_KEYS)
    if failing:
        status = "FAIL"
    elif problems or (counts is not None and counts["selected"] == 0):
        status = "INCOMPLETE"
        if not problems:
            problems.append("the JUnit file has no test cases")
    elif require_executed and not executed:
        status = "INCOMPLETE"
        problems.append("every selected test was skipped; the lane proved nothing")
    else:
        status = "PASS"
    return {
        "schema_version": SCHEMA_VERSION,
        "lane": lane,
        "status": status,
        "pytest_exit_code": pytest_exit,
        "executed": executed,
        "counts": counts,
        "coverage": {"percent": percent, "threshold": threshold, "threshold_met": threshold_met},
        "problems": problems,
    }


def format_line(summary: dict[str, object]) -> str:
    """The one-line console summary; always derived from *summary*."""
    if "phases" in summary:
        return format_aggregate_line(summary)
    counts = summary["counts"]
    coverage = summary["coverage"]
    assert isinstance(coverage, dict)
    parts = [f"{summary['lane']}: {summary['status']}"]
    if isinstance(counts, dict):
        parts.append(", ".join(f"{counts[key]} {key}" for key in COUNT_KEYS))
    if coverage["percent"] is not None:
        text = f"coverage {coverage['percent']:.2f}%"
        if coverage["threshold"] is not None:
            met = "met" if coverage["threshold_met"] else "NOT met"
            text += f" (threshold {coverage['threshold']:g}% {met})"
        parts.append(text)
    line = "; ".join(parts)
    problems = summary["problems"]
    if isinstance(problems, list) and problems:
        line += " [" + "; ".join(str(p) for p in problems) + "]"
    return line


def _phase_summary(path: Path) -> tuple[str | None, str]:
    """The ``status`` of a phase's ``summary.json`` and a problem when it is unusable."""
    try:
        status = json.loads(path.read_text(encoding="utf-8"))["status"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return None, f"cannot read {path}: {exc}"
    if not isinstance(status, str) or status not in {"PASS", "FAIL", "INCOMPLETE"}:
        return None, f"{path} has an unknown status {status!r}"
    return status, ""


def build_aggregate(
    phases: list[tuple[str, int | None, Path | None]], problems: list[str] | None = None
) -> dict[str, object]:
    """``make verify``'s summary: one entry per phase, in the order they were given.

    *problems* (for example a result file that could not be copied) keep an otherwise
    passing summary ``INCOMPLETE``.
    """
    entries: list[dict[str, object]] = []
    problems = list(problems or [])
    copy_problems = bool(problems)
    for name, exit_code, summary_path in phases:
        lane_status: str | None = None
        if exit_code is None:
            status = "NOT_RUN"
            problems.append(f"{name} did not run")
        else:
            if summary_path is not None:
                lane_status, problem = _phase_summary(summary_path)
                if problem:
                    problems.append(f"{name}: {problem}")
            if exit_code != 0 or lane_status == "FAIL":
                status = "FAIL"
            elif summary_path is not None and lane_status != "PASS":
                status = "INCOMPLETE"
                if lane_status == "INCOMPLETE":
                    problems.append(f"{name} is INCOMPLETE")
            else:
                status = "PASS"
        entries.append(
            {
                "name": name,
                "status": status,
                "exit_code": exit_code,
                "summary": None if summary_path is None else str(summary_path),
                "summary_status": lane_status,
            }
        )
    statuses = {entry["status"] for entry in entries}
    if not entries:
        overall = "INCOMPLETE"
        problems.append("no phase was given")
    elif "FAIL" in statuses:
        overall = "FAIL"
    elif statuses == {"PASS"} and not copy_problems:
        overall = "PASS"
    else:
        overall = "INCOMPLETE"
    return {
        "schema_version": SCHEMA_VERSION,
        "lane": "verify",
        "status": overall,
        "phases": entries,
        "problems": problems,
    }


def format_aggregate_line(summary: dict[str, object]) -> str:
    phases = summary["phases"]
    assert isinstance(phases, list)
    line = f"{summary['lane']}: {summary['status']}; " + ", ".join(
        f"{phase['name']} {phase['status']}" for phase in phases
    )
    problems = summary["problems"]
    if isinstance(problems, list) and problems:
        line += " [" + "; ".join(str(p) for p in problems) + "]"
    return line


def _parse_phase(text: str) -> tuple[str, int | None, Path | None]:
    name, sep, rest = text.partition("=")
    if not name or not sep:
        raise argparse.ArgumentTypeError(f"expected NAME=EXIT[:SUMMARY], got {text!r}")
    code, _, path = rest.partition(":")
    if code == "not-run":
        exit_code = None
    else:
        try:
            exit_code = int(code)
        except ValueError:
            raise argparse.ArgumentTypeError(f"bad exit status in {text!r}") from None
    return name, exit_code, Path(path) if path else None


def _parse_pair(text: str) -> tuple[str, Path]:
    name, sep, path = text.partition("=")
    if not name or not sep or not path:
        raise argparse.ArgumentTypeError(f"expected NAME=PATH, got {text!r}")
    return name, Path(path)


def aggregate_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="report_test_results aggregate")
    parser.add_argument("--phase", action="append", default=[], type=_parse_phase)
    parser.add_argument("--copy-junit", action="append", default=[], type=_parse_pair)
    parser.add_argument("--environment", type=Path, default=None)
    parser.add_argument("--output", required=True, type=Path, help="summary.json to write")
    args = parser.parse_args(argv)
    directory = args.output.parent
    directory.mkdir(parents=True, exist_ok=True)
    secrets = configured_secrets(os.environ)
    copies = [(junit, directory / "junit" / f"{name}.xml") for name, junit in args.copy_junit]
    if args.environment is not None:
        copies.append((args.environment, directory / "environment.json"))
    problems = []
    for source, target in copies:
        if not source.exists():
            continue
        try:
            target.parent.mkdir(exist_ok=True)
            target.write_bytes(scrub(source.read_bytes(), secrets))
        except OSError as exc:
            target.unlink(missing_ok=True)
            problems.append(f"could not copy {source}: {exc}")
    summary = build_aggregate(args.phase, problems)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"{format_aggregate_line(summary)} -> {args.output}")
    return 0 if summary["status"] == "PASS" else 1


# Environment variables that may carry a database URL with a password.
URL_VARIABLES = ("CUBRID_TEST_URL", "CUBRID_TEST_AURL", "CUBRID_URL")


def configured_secrets(environ: Mapping[str, str]) -> list[str]:
    """``CUBRID_PASSWORD`` and URL passwords in every written form, longest first.

    The same forms ``scripts/run_integration.py`` (``_secrets``) masks in the live lane's
    own files; kept in step with it.
    """
    raw = [environ.get("CUBRID_PASSWORD", "")]
    for name in URL_VARIABLES:
        try:
            raw.append(urllib.parse.urlsplit(environ.get(name, "")).password or "")
        except ValueError:
            continue
    forms: set[str] = set()
    for secret in filter(None, raw):
        for form in (secret, urllib.parse.unquote(secret), urllib.parse.quote(secret, safe="")):
            forms.add(form)
            forms.add(html.escape(form))
            forms.add(html.escape(form, quote=False))
    return sorted(filter(None, forms), key=len, reverse=True)


def scrub(data: bytes, secrets: list[str]) -> bytes:
    """Replace every form of the configured secrets in *data* with ``***``."""
    for secret in secrets:
        data = data.replace(secret.encode(), b"***")
    return data


def _version(*names: str) -> str | None:
    for name in names:
        try:
            return metadata.version(name)
        except metadata.PackageNotFoundError:
            continue
    return None


# Credential assignments (NAME=value, quoted or not) and authenticated URLs.
_ASSIGNMENT = re.compile(
    r"""(\b\w*(?:PASSWORD|PASSWD|PWD|TOKEN|SECRET|CREDENTIAL|API_?KEY)\w*=)"""
    r"""("[^"]*"|'[^']*'|\S*)""",
    re.IGNORECASE,
)
_URL_PASSWORD = re.compile(r"(\b[A-Za-z][\w+.-]*://[^\s:/@]*:)[^\s@]*(@)")


def redact(text: str) -> str:
    """Mask credential assignments and URL passwords in *text* with ``***``."""
    text = _ASSIGNMENT.sub(r"\1***", text)
    return _URL_PASSWORD.sub(r"\1***\2", text)


def build_environment(
    *, lane: str, command: str, cubrid_version: str, driver: str
) -> dict[str, object]:
    """The ``environment.json`` document: fixed, non-secret facts only (#1020)."""
    return {
        "schema_version": SCHEMA_VERSION,
        "lane": lane,
        "command": redact(command),
        "python": platform.python_version(),
        "platform": platform.platform(),
        "sqlalchemy": _version("SQLAlchemy"),
        "sqlalchemy_cubrid": _version("sqlalchemy-cubrid"),
        "driver": {
            "name": driver,
            "version": _version(*DRIVER_DISTRIBUTIONS.get(driver, (driver,))),
        },
        "cubrid_version": cubrid_version,
    }


def environment_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="report_test_results environment")
    parser.add_argument("--lane", required=True)
    parser.add_argument("--command", required=True, help="the command that ran the lane")
    parser.add_argument("--cubrid-version", required=True)
    parser.add_argument("--driver", required=True, help="pycubrid or cubriddb")
    parser.add_argument("--output", required=True, type=Path, help="environment.json to write")
    args = parser.parse_args(argv)
    document = build_environment(
        lane=args.lane,
        command=args.command,
        cubrid_version=args.cubrid_version,
        driver=args.driver,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(document, indent=2) + "\n", encoding="utf-8")
    return 0


def step_summary(summary_path: Path, title: str) -> str:
    """Markdown for ``$GITHUB_STEP_SUMMARY``: a heading and the console line."""
    heading = f"### {title}\n\n"
    try:
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        line = format_line(summary)
    except (OSError, ValueError, KeyError, TypeError, AssertionError):
        return f"{heading}No readable `{summary_path}` was written (the run stopped early).\n"
    return f"{heading}`{line}`\n"


def step_summary_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="report_test_results step-summary")
    parser.add_argument("--summary", required=True, type=Path, help="summary.json to render")
    parser.add_argument("--title", default="Test results", help="heading, e.g. the matrix entry")
    args = parser.parse_args(argv)
    print(step_summary(args.summary, args.title), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["step-summary"]:
        return step_summary_main(argv[1:])
    if argv[:1] == ["environment"]:
        return environment_main(argv[1:])
    if argv[:1] == ["aggregate"]:
        return aggregate_main(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lane", required=True, help="lane name recorded in summary.json")
    parser.add_argument("--junit", required=True, type=Path, help="pytest --junitxml file")
    parser.add_argument("--coverage", type=Path, default=None, help="Cobertura coverage.xml")
    parser.add_argument(
        "--threshold", type=float, default=None, help="coverage floor (0 to 100 percent inclusive)"
    )
    parser.add_argument("--pytest-exit", required=True, type=int, help="pytest's exit status")
    parser.add_argument("--output", required=True, type=Path, help="summary.json to write")
    parser.add_argument(
        "--require-executed",
        action="store_true",
        help="INCOMPLETE unless at least one test ran (not only skipped)",
    )
    parser.add_argument("--reason", default="", help="why the run stopped early; a problem")
    args = parser.parse_args(argv)
    if args.threshold is not None and not 0 <= args.threshold <= 100:
        parser.error("--threshold must be a finite percentage between 0 and 100 inclusive")

    summary = build_summary(
        lane=args.lane,
        junit=args.junit,
        coverage=args.coverage,
        threshold=args.threshold,
        pytest_exit=args.pytest_exit,
        require_executed=args.require_executed,
        reason=args.reason,
    )
    try:
        document = json.dumps(summary, indent=2, allow_nan=False)
    except ValueError as exc:
        print(f"ERROR: could not serialize the test summary: {exc}", file=sys.stderr)
        return 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(document + "\n", encoding="utf-8")
    print(f"{format_line(summary)} -> {args.output}")
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
