# AGENTS.md

Project knowledge base for AI coding agents.

## Rules that always apply

This is the short form. The guides in the next section have the full rules, and they win if the two differ.

- Make one focused change. Before you start, check current `main`, the issue, its assignee and open pull requests. Do not take over claimed work.
- An existing `good first issue` is for people, including people who direct an AI agent. An agent that works on its own must not claim, comment on, label, implement or close one.
- An agent that works on its own starts only on an issue that a maintainer explicitly authorized for it.
- In work that a maintainer directs, a new public interface, runtime dependency or supported version needs a recorded maintainer decision before you implement it. People outside the project may propose one in a pull request without asking first.
- Merge only when a maintainer tells you to. Never merge a release pull request, push a tag, publish, or change a version by hand.
- Library code, public APIs, CI and publish workflows, and release notes need an independent review before a merge.
- Do not weaken CI, security checks or branch protection, and do not skip a test to hide a failure.
- Never report a test, review or approval that did not happen. Say what you did not run, and what an AI agent did.
- Answer every review comment before a merge, including comments from bots.
- Pull request titles are `type: description` or `type(scope): description`, without an issue number or a final period. If no documentation change is needed, the body needs a line `Docs: not needed - ` with the reason.
- Write issues, pull requests and comments in plain English for a reader who does not know the work. Explain internal names and numbers.
- Report a vulnerability privately, as [SECURITY.md](SECURITY.md) says, never in a public issue or pull request.

## Guides to open for your task

Your tool loads this file but not the guides. Open the guide before you do that kind of work; its rules are as binding as the ones here.

| When you | Read first |
|---|---|
| Open, change, review or merge a pull request | [Pull request guide](docs/agents/pull-requests.md) |
| File, check, triage or label an issue | [Issue guide](docs/agents/issues.md) |
| Need another CUBRID version or a clean database | [Verification guide](docs/agents/verification.md) |
| Write issue, pull request, review or documentation text, or code comments | [Writing guide](docs/agents/writing.md) |
| Work without a person directing each step | [Autonomous work guide](docs/agents/autonomous-work.md) |
| Touch a version, changelog, tag, release note or release workflow | [Release guide](docs/agents/release.md) |

## Project Overview

**sqlalchemy-cubrid** is a SQLAlchemy 2.0 dialect for the CUBRID relational database.
It provides SQL compilation, type mapping, schema reflection, DDL/DML extensions,
Alembic migration support, and PEP 561 typing.

- **Language**: Python 3.11+ (`requires-python = ">=3.11"`)
- **Framework**: SQLAlchemy 2.0.53 – 2.1 (`sqlalchemy>=2.0.53,<2.2`)
- **Supported versions**: Python, SQLAlchemy, CUBRID and driver versions are maintained in
  [docs/SUPPORT_MATRIX.md](docs/SUPPORT_MATRIX.md); `pyproject.toml` owns dependency bounds
- **License**: MIT
- **Version**: single-sourced from `sqlalchemy_cubrid/__init__.py` → `__version__` (Production/Stable); see [CHANGELOG.md](CHANGELOG.md) for the current release

## Task Routing

Every section of this file applies to every change. Task-specific detail lives in the
guides under `docs/agents/`, listed in the table below. Agent tools load this file but not
the documents it links, so open the guide for your task before editing. The guides are
English-only contributor guidance: `scripts/check_docs_translation.py` checks only the pages
directly under `docs/`, and `scripts/check_agents_docs.py` checks their links and commands.
`pyproject.toml` owns dependency bounds and [docs/SUPPORT_MATRIX.md](docs/SUPPORT_MATRIX.md)
owns supported versions and driver status.

| Task | Read before editing | Run before review |
|---|---|---|
| Compiler and DML (SQL compilation, `insert().on_duplicate_key_update()`, `merge()`, DDL) | [Dialect guide](docs/agents/dialect.md), [Architecture guide](docs/agents/architecture.md), [Code Conventions](#code-conventions), [docs/DML_EXTENSIONS.md](docs/DML_EXTENSIONS.md) | `make test`, `make check` |
| Reflection and types | [Dialect guide](docs/agents/dialect.md), [Architecture guide](docs/agents/architecture.md), [docs/TYPES.md](docs/TYPES.md) | `make test`, `make check`, `make integration` |
| Alembic migrations | [Dialect guide](docs/agents/dialect.md) (transactional DDL), [Architecture guide](docs/agents/architecture.md), [docs/ALEMBIC.md](docs/ALEMBIC.md) | `make test`, `make check`, `make integration` |
| pycubrid drivers and async | [Architecture guide](docs/agents/architecture.md), [docs/CONNECTION.md](docs/CONNECTION.md), [docs/DRIVER_COMPAT.md](docs/DRIVER_COMPAT.md), [docs/SA_COMPAT.md](docs/SA_COMPAT.md) | `make test`, `make check`, `make integration` |
| Tests and CI workflows | [Testing and CI guide](docs/agents/testing-ci.md), [docs/CI_POLICY.md](docs/CI_POLICY.md), [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) | `make verify` |
| Documentation and support claims | [Documentation guide](docs/agents/documentation.md), [Documentation definition of done](#documentation-definition-of-done), [docs/SUPPORT_MATRIX.md](docs/SUPPORT_MATRIX.md) | `python scripts/check_support_claims.py`, `python scripts/generate_llms_full.py`, `python scripts/check_docs_links.py`, `python scripts/check_agents_docs.py` |
| Release | [Release Process](docs/agents/release.md#release-process), [GitHub Release Policy](docs/agents/release.md#github-release-policy), [RELEASING.md](RELEASING.md) | `make release-check VERSION=x.y.z` (read-only; never release by hand) |
| Performance and roadmap | [Performance guide](docs/agents/performance.md), [docs/PERFORMANCE.md](docs/PERFORMANCE.md) | the measurement steps in docs/PERFORMANCE.md |

## Development

### Setup

```bash
git clone https://github.com/cubrid-lab/sqlalchemy-cubrid.git
cd sqlalchemy-cubrid
make install          # pip install -e ".[pycubrid]" --group dev (PEP 735 groups, pip >= 25.1) + pre-commit hooks
```

### Key Commands

```bash
make doctor           # Fail unless the required tools are installed at their pinned versions
make test             # Every offline test (fast + repo) with 95% coverage threshold (-m "not integration")
make test-fast        # Fast offline tests only (-m "not integration and not repo")
make test-repo        # Repository-tooling tests (Makefile, signal handling, repo scripts; -m repo)
make lint             # ruff check (never modifies files)
make format-check     # ruff format --check (never modifies files)
make format           # Auto-fix lint/format (the only mutating target)
make typecheck        # mypy
make check            # lint + format-check + typecheck + security + check-docs-reason
make verify           # check, test, then the live integration lane (Docker)
make integration      # Run-owned Docker project → integration tests → cleanup (INTEGRATION_DRIVER=pycubrid|cubriddb)
make integration-local # Integration tests against an already-running CUBRID (set CUBRID_TEST_URL)
make test-all         # tox (envlist in tox.ini)
```

### Test Commands (manual)

```bash
# Fast offline lane (no DB needed; same as `make test-fast`)
pytest test/ -v -m "not integration and not repo" \
  --cov=sqlalchemy_cubrid --cov-report=term-missing --cov-fail-under=95

# Repository-tooling tests (Makefile, signal handling, repo scripts; same as `make test-repo`)
pytest test/ -v -m repo

# Integration (requires a live CUBRID; `make integration` manages Docker for you)
docker compose up -d
export CUBRID_TEST_URL="cubrid+pycubrid://dba@localhost:33000/testdb"  # cubrid:// needs CUBRIDdb
pytest test/ -v -m integration
```

### Docker

```bash
make docker-up                                # Default version, broker on 127.0.0.1:33000
CUBRID_VERSION=11.4 make docker-up            # Specific version
CUBRID_TEST_PORT=33300 make docker-up         # Another host port (CUBRID_PORT is deprecated)
make try                                      # Start, wait and run a first query
make csql SQL="SELECT VERSION()"              # One statement; without SQL it opens the shell
make docker-down                              # Stop and remove; keeps the test data volumes
make docker-clean                             # Stop and delete the test data volumes
```

## Try it on a real CUBRID

Before you change SQL compilation, types, reflection or transactions, reproduce the current behavior on a real server. Run the same thing again after the change.

```bash
make try                             # start CUBRID in Docker and wait for it
make csql SQL="SELECT VERSION()"     # run one statement; without SQL it opens the shell
```

Reproduce with a short SQLAlchemy script, and use `make csql` to look at the generated SQL and the data.

- If a command fails, for example because port 33000 is taken, stop and report it. Do not test another server instead.
- Start both runs from the same data: use tables of your own, and recreate them in between. Check first which tables your run drops or rewrites, because the database may already hold the person's tables.
- Show the person you work with the command, the CUBRID version and both results, and suggest that they run it themselves.
- While the server is running, also try the cases next to your change: NULL, empty and Korean values, the smallest and largest values, and a second run on the same connection. For a problem outside your task, follow "Report problems you find along the way" below.
- If Docker is not available, say that this was not run. Offline tests do not replace it.
- Changes to documentation only do not need it.
- When both runs are done, `make docker-down` stops CUBRID and keeps the data. If CUBRID was already running before you started, leave it running. Do not delete the Docker volumes unless the person asks: the data may be theirs.

## Report problems you find along the way

When you find a problem outside your current task, do not fix it in the same pull request, and do not leave it only in the chat. Reproduce it on a real CUBRID, then file an issue in the repository whose code or documentation must change.

1. **Ask once, before the first issue.** Ask the person you work with whether you may file the problems you find in this task as issues from their account. A yes covers the whole task. If they already asked you to file issues, do not ask again.
2. **Reproduce it on a real server.** Use the commands in "Try it on a real CUBRID", and run the reproduction twice, each time from fresh tables of your own.
3. **Search for duplicates.** Look at open and closed issues and pull requests, including merged ones. If it is already open, show the person that link instead. If a fixed problem is back, file a new issue that links the old one.
4. **File it and show the link.** Use the fields of the bug report form: a minimal reproduction, the expected and actual results, and the CUBRID, Python, SQLAlchemy and sqlalchemy-cubrid versions you used. Say that an AI agent found it and that it was reproduced on a real server.

Show a draft instead of filing when the person has not said yes, when you could not run CUBRID, or when the two runs differ. Mark what you did not run as "not verified". If nobody can answer, put the draft in your final report.

- Worth an issue: a bug, documentation that does not match the real behavior, or something that works differently on a supported CUBRID version. Style preferences, guesses and general refactoring ideas are not.
- When the cause is in CUBRID itself or in another project outside cubrid-lab, show the person a draft instead of filing it. Those projects have their own process.
- File at most three issues per task, the ones that affect users most. List the others in your final report.
- Never put a vulnerability in a public issue, including a server crash or a way around a safety check; follow [SECURITY.md](SECURITY.md).
- Leave out passwords, connection details, and private code or data.

## Verify before you claim

"Reproduced", "fixed" and "works" need output from a real CUBRID in the current task. Reading the code or passing offline tests is not enough for a claim about database behavior.

When reviewing issue difficulty (`difficulty: beginner`, `difficulty: intermediate`, or `difficulty: advanced`), follow the [issue guide](docs/agents/issues.md); difficulty depends on evidence, not size. Leave it unset when evidence is insufficient, and never relabel newcomer-reserved issues as an autonomous agent.

### Check an issue

Someone other than the finder should do this: another person, or an agent in a new session.

1. **Use only what the issue says.** Run its reproduction on fresh tables. If you need a step that is not written there, note it.
2. **Find where it goes wrong.** Print the SQL and parameters that the dialect sends. If they do not match the intended operation, the cause is the dialect. If they do, run them with the driver alone and with `make csql`. If those results are right, look at how the dialect converts or reflects them. First check that the script and `make csql` use the same server and database: `make csql` ignores settings such as `CUBRID_TEST_URL`.
3. **Check what is expected.** Compare with this repository's documentation and with a supported CUBRID version. A documented limit is not a bug.
4. **Give one result:** reproduced, not reproduced, or not enough information, with the evidence below. Comment on the issue only if the person agreed. For an existing `good first issue`, give the result to the person instead.

A maintainer decides what happens next. Do not close, relabel or prioritize the issue because of your result.

### Check a fix

- Show that the new test fails without the fix and passes with it. Run both.
- Write the value, commit, and read it back on a new connection.
- Cause the error once, then show that the same connection still works after a rollback.
- Run the cases next to the change again, not only the one from the issue.

### Evidence

Give the commit, the exact commands, the output of `SELECT VERSION()`, the package versions, and the output of both runs. Copy the output as it is. You may cut it with `...`, and you must remove passwords and private data. For anything that you did not run, write "not verified" and why.

### A separate server for checking

For another CUBRID version or a clean database, follow the [verification guide](docs/agents/verification.md). Never open existing data with another CUBRID version, and delete only a server that you started for the check.

## Code Conventions

### Style

- **Linter/Formatter**: Ruff
- **Line length**: 100 characters
- **Target Python**: 3.11+
- **Imports**: `from __future__ import annotations` in every module
- **Type hints**: Full typing; PEP 561 compliant (`py.typed`)
- **super()**: Always `super().__init__()`, never `super(ClassName, self)`

### Naming

- Classes: `CubridDialect`, `CubridSQLCompiler`, `CubridTypeCompiler`, `CubridDDLCompiler`
- Test classes: `TestSelectCompilation`, `TestCubridTypes`, etc.
- Test files: `test/test_*.py`

### Patterns to Follow

- All SA dialect methods use `@cache_anon_map` / `@reflection.cache` where appropriate
- Reflection methods accept `**kw` and use `text()` for parameterized queries (no f-string SQL)
- Type compiler methods: `visit_TYPENAME(self, type_, **kw)` returning SQL string
- `supports_statement_cache = True` — required for SA 2.0

### Anti-Patterns (Never Do)

- Avoid unscoped or unexplained type suppression. Use `# type: ignore[code]` **only when needed** for a documented, narrow third-party typing limitation; explain the reason at the call site and keep the specific mypy error code. Never use a bare `# type: ignore` or broad suppression to hide a real defect. Existing justified, error-coded ignores remain permitted.
- No f-string interpolation in SQL queries (SQL injection risk)
- No `super(ClassName, self)` — use `super()` only
- No Python 2 constructs (`basestring`, `getargspec`, etc.)
- No empty `except` blocks

## Documentation definition of done

Any change that affects public behavior, compatibility, installation, configuration, APIs, supported versions, error handling, or SQL/dialect behavior MUST update the matching documentation in the **same PR**. At minimum keep in sync: `CHANGELOG.md`, the relevant files under `docs/` (e.g. `FEATURE_SUPPORT.md`, `ISOLATION_LEVELS.md`, `TYPES.md`), the `SUPPORT_MATRIX.md`, and version/compatibility claims in `README*`.

If no documentation change is needed, state the reason explicitly in the PR body as `Docs: not needed - <reason>` or apply the `docs-not-needed` label. This is enforced by the `docs-sync` CI check.

The body reason must be a populated standalone physical source line, not a placeholder or an
example in quoted/code/comment text. Maintainers control GitHub label exceptions.
Requesting translation help in a PR body grants no exemption: the existing
`translations-deferred` label requires explicit maintainer approval and a recorded
follow-up. Korean-required checks and other-language advisory checks remain intact.

Do not mark work complete until code, tests, and documentation are consistent.

Driver terminology: the official CUBRIDdb C-extension driver is supported in
both maintained lines, the PyPI `CUBRID-Python` 9.3.0 release installed by the
`[cubrid]` / `[cubriddb]` extras and a build of the cubrid-python v11.3.0.51
source release. Recommend pycubrid for new projects, but never describe a
supported driver line or its extras as deprecated, legacy or unsupported.
Report verification separately: CI tests the v11.3.0.51 build, while the 9.3.0
line is supported but not verified on current Python versions, with its known
limitations recorded in `docs/DRIVER_COMPAT.md`. Keep driver versions distinct
from CUBRID server versions.
Keep valid historical uses of “legacy,” such as CAS error-code formats.

For README, support/driver/connection guides, PRD, packaging and release-note
changes, review these distinctions before publishing: official vs recommended vs
deprecated; compiled vs reflected vs bound vs returned; implemented vs tested vs
supported; current policy vs dated evidence; and per-driver/version results vs
blanket claims. Check existing issues and PRs first. Package metadata owns current
dependency bounds. CI configuration and recorded runs identify tested combinations.
Tests and recorded runs provide evidence for observed behavior and feature limits. Reviewed
support docs own driver recommendations and deprecation policy. Update the canonical
English source, then any affected Korean counterpart and generated `llms*.txt` output.
The maintainer changing a support policy updates its targeted consistency checks
and regression cases in the same review; semantic support claims still
need linked test/run evidence or an explicit untested qualifier in the PR body.
