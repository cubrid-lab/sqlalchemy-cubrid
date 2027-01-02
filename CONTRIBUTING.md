# Contributing to sqlalchemy-cubrid

## Pull request preparation and writing

- Before starting, verify the repository's current default branch (`main`), the owning issue/assignee, and existing open or recently merged PRs. Keep one coherent, independently reviewable change; coordinate overlap instead of duplicating work or rewriting a contributor's branch.
- Open ready PRs against the current default branch. A maintainer-approved release/backport or other integration branch is an explicit, documented exception. If work depends on an unmerged PR, keep it local or draft, name the prerequisite, and rebuild/rebase on the updated target after it merges (including squash merges); check the actual diff and rerun applicable final-head checks before requesting review.
- Follow this repository's existing PR title convention. Describe the concrete behavior or outcome in plain English, not a vague update, internal task ID, unexplained acronym, or agent narration.
- Write a concise, self-contained body: problem and before/after behavior, why the approach is needed, focused changes and non-goals, related issue/acceptance criteria and dependencies, and user-facing compatibility/risk when relevant. Use a closing keyword only when the change actually completes its linked issue.
- Report commands actually run, observed results (including failures/skips), applicable versions and final-head CI links; identify unrun checks and remaining limitations. Distinguish offline/mock checks from real system evidence. Never invent test, review, or approval results, or mark pending work complete. Disclose material agent involvement and actual human verification without generated boilerplate.
- For feature proposals, claimed gaps or significant design changes, separate observed behavior from inference. Test the strongest plausible existing alternative or counterexample, using the actual supported environment for environment-dependent claims where feasible. Prefer the least new contract; stop implementation and correct the issue if its premise is disproved.
- For maintainer-directed changes that add a stable public contract, runtime dependency, or material compatibility/support commitment, record the user need, alternatives, continuing maintenance cost and an explicit local product decision before implementation. Triage or green CI is not product approval; research is not implementation authorization. This does not restrict human-led outside contributors from proposing changes under local contribution rules or add a blanket approval gate for ordinary fixes.
- For a bug fix, include the minimal reproduction and a durable regression check when feasible, or explain why not. Report the environment and classify product, upstream/server or environment limitations; do not hide failures through broad skips or suppressions. For claims about another project, link its evidence as context; keep acceptance, validation and ownership local.
- If adding temporary tooling, identify its purpose, owner, local issue, evidence location and removal/review trigger. Prefer one-off manual execution over permanent CI for one-off work; justify new ongoing CI/test cost. Preserve stable supported tools and existing required checks.
- Before readiness and merge, recheck the base, head, focused diff, dependencies, actual CI/review results and unresolved findings. A skipped/stale/rate-limited bot review is not evidence of review. Preserve the repository's existing CI, security, contributor, independent review and release requirements; this guidance adds no new required check or merge authority.

Thank you for your interest in contributing! This document provides guidelines
and instructions for contributing to the project.


## Suggest improvements and credit problem discovery

We welcome **issues proposed by users**, not only pull requests solving
maintainer-written tasks. Confusing documentation or setup, missing regression
tests, unexpected behavior, error messages, accessibility and usability
problems are all useful observations. Open an **Improvement Idea** from
[New issue](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/new/choose); one
clear observation is sufficient. You do not have to identify the root cause,
write code, design a solution or supply acceptance criteria just to report it.
The maintainer will assess duplication, evidence, scope, priority and
testable completion conditions during triage.

Search for similar reports when practical; do not include secrets, private
data or security vulnerabilities in public issues. An idea is not permission
to change public APIs or skip design, CI, security or release reviews.
A separate issue is **not compulsory solely to precede a small PR** where
this repository's contribution and implementation rules permit direct PRs.
Check open PRs, owners and existing issue claims before coding.

When a community report leads to a fix, link the originating issue and
acknowledge its verified reporter **as a reporter** in PR discussion. Keep
verified code-author/co-author credits separate, respecting the existing
release-note credit style and publication checks. When relevant, a curated
release note may distinguish `reported by @handle` from the implementation
author; do not invent identities, credit bots as people, or make this a
mandatory boilerplate field.

## Table of Contents

- [Development Setup](#development-setup)
- [Running Tests](#running-tests)
- [Docker Integration Testing](#docker-integration-testing)
- [Code Style](#code-style)
- [Pull Request Guidelines](#pull-request-guidelines)
- [Pull request and commit titles](#pull-request-and-commit-titles)
- [Releases](#releases)
- [Reporting Issues](#reporting-issues)

---

## Run CUBRID locally

You need Docker with Compose v2 and `make`.

```bash
make try                             # start CUBRID, wait for it and run a first query
make csql                            # open CUBRID's SQL shell; ;exit leaves it
make csql SQL="SELECT VERSION()"     # run one statement
make docker-down                     # stop it and keep the data
```

If port 33000 is taken, add `CUBRID_TEST_PORT=33522`, or any free port, to each command.
Tests and examples that connect to this server need the same port in their own setting.
The database is `testdb`, the user is `dba` and the password is empty.

## Development Setup

### Prerequisites

- Python 3.11 or later
- Git
- Docker (for integration tests)

### Installation

```bash
# Clone the repository
git clone https://github.com/cubrid-lab/sqlalchemy-cubrid.git
cd sqlalchemy-cubrid

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install in development mode with the dev dependency group (pip >= 25.1)
python -m pip install --upgrade "pip>=25.1"
pip install -e . --group dev

# Install pre-commit hooks
pre-commit install
```

#### Windows PowerShell

The following PowerShell instructions are provided as a Windows-specific alternative. This setup has not yet been verified on Windows. Windows live CUBRID/Docker integration is not claimed as tested.

```powershell
# Create and activate a virtual environment
py -m venv venv
.\venv\Scripts\Activate.ps1

# Install in development mode with the dev dependency group (pip >= 25.1)
python -m pip install --upgrade "pip>=25.1"
python -m pip install -e . --group dev

# Install pre-commit hooks
pre-commit install

# Run one offline test without Make, Docker, or a CUBRID instance
python -m pytest test/test_compiler.py -v
```

---

## Running Tests

### Offline Tests (No Database Required)

Most tests run without a CUBRID instance:

```bash
# Run every offline test: the fast tests and the repository-tooling tests
make test

# Run only the fast offline tests (what you want while iterating)
make test-fast

# Run only the repository-tooling tests (Makefile targets, signal handling, repo scripts)
make test-repo

# Run the complete non-test quality gate: lint, format check, strict typing,
# security and the docs-reason checks
make check

# Full verification: make check, make test, then the live make integration lane (Docker)
make verify

# Run a specific test file
pytest test/test_compiler.py -v

# Run a specific test
pytest test/test_compiler.py::TestSelectCompilation::test_select_limit -v
```

`make test` also writes `junit.xml`, `coverage.xml` and `summary.json` to the gitignored
`test-results/test/` (see [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md)). It selects `-m "not integration"` (`make test-offline` is an alias kept
for compatibility); `make test-fast` selects `-m "not integration and not repo"`. The `repo` marker is
applied by `test/conftest.py` to every test in the modules listed in
`REPO_TOOLING_MODULES` (`test_make_integration.py`, `test_docs_reason.py`,
`test_release_detect.py`): they run the Makefile and repository scripts through
subprocesses and took most of the offline run's time (#594). They are still
required: CI runs them in the `repo-tests` job on every pull request. Run
`make test-repo` before pushing a change to the `Makefile`, `scripts/` or those
tests. A new module that tests repository tooling rather than the dialect
belongs in `REPO_TOOLING_MODULES`.

### Integration Tests (Requires CUBRID)

```bash
# Start a CUBRID container
docker compose up -d

# Set the connection URL
export CUBRID_TEST_URL="cubrid+pycubrid://dba@localhost:33000/testdb"

# Run the regular pure-driver profile with sync/async connection preflight
tox -e integration

# Stop the container when done
docker compose down
```

`CUBRID_TEST_URL` decides whether integration tests run. Unset, they skip (and a
`CI=true` run that selects them exits 1). Set, the server behind it must answer
`SELECT 1` through the URL's driver, or every integration test errors with one
message naming the URL without its password, instead of silently skipping
(#593). Unset it, or use `-m "not integration"`, to skip them on purpose. See
[docs/DEVELOPMENT.md](docs/DEVELOPMENT.md#skip-or-fail-cubrid_test_url-is-the-switch).

### Multi-Python Testing with tox

```bash
tox           # Run all environments
tox -e py312  # Run a specific Python version
tox -e lint   # Run lint checks only
```

### Coverage Target

We maintain **≥ 95% code coverage**. The CI pipeline enforces this threshold.

---

## Docker Integration Testing

A `docker-compose.yml` is provided for local development:

```bash
# Start CUBRID (default version: 11.2) on 127.0.0.1:33000
make docker-up                         # or: docker compose up -d

# Test against a specific CUBRID version
CUBRID_VERSION=11.4 make docker-up

# Publish the broker on another host port (the test URL must follow it)
CUBRID_TEST_PORT=33300 make docker-up

# View logs
docker compose logs -f cubrid

# Stop and remove the container, keeping the data volumes
make docker-down                       # docker compose down

# Stop and delete the data volumes (removes all test data)
make docker-clean                      # docker compose down -v
```

The broker is published on `127.0.0.1` only, on host port `CUBRID_TEST_PORT` (default
33000). `CUBRID_PORT`, its former name, still works when `CUBRID_TEST_PORT` is unset and
is deprecated. `make docker-down` keeps the test data; only `make docker-clean` deletes
it (before #1008, `make docker-down` deleted it).

`docker-compose.yml` sets `CUBRID_DB_HOST: localhost`, so the database keeps working
when the container is recreated on the same volume. Images up to 11.3 keep the database
on the `cubrid-data` volume and 11.4 on `cubrid-databases`, so `down` keeps it on every
supported version. Opening a database created by another CUBRID version is not verified,
so run `make docker-clean` (which deletes the test data) before switching `CUBRID_VERSION`. A volume created before that setting
fails with -353 after a recreate; repair it with `make docker-fix-db-host`, which keeps
the data (see
[Troubleshooting](docs/TROUBLESHOOTING.md#database-server-host-not-found-after-recreating-the-container)).

Supported CUBRID versions: `11.4`, `11.2`, `11.0`, `10.2`.

`make integration` does not use this default stack. It starts its own uniquely
named Compose project, refuses to run if that project already has containers,
volumes or networks, and removes only what it created (`docker compose -p
<project> down -v`), also after Ctrl-C, `SIGTERM` or `SIGHUP`. Use `make integration CUBRID_TEST_PORT=<port>` if port 33000 is
taken. It waits until the server answers through the selected driver and then runs
the whole integration suite with pycubrid (`cubrid+pycubrid://`); use
`make integration INTEGRATION_DRIVER=cubriddb` to run it through the CUBRIDdb C
extension (`cubrid://`). See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md#quick-integration-workflow).

---

## Code Style

This project uses [Ruff](https://docs.astral.sh/ruff/) for linting and formatting.

### Rules

- **Line length**: 100 characters
- **Target Python**: 3.11+
- **Formatter**: `ruff format`
- **Linter**: `ruff check`

### Running Checks

```bash
# Check synchronized tooling and lint every maintained Python source path
make lint

# Check formatting over the same shared paths (never modifies files)
make format-check

# Apply fixes and formatting over the same shared paths (the only mutating target)
make format

# Check strict typing, or run the complete non-test quality gate
make typecheck
make check

# Check that the required tools are installed at their pinned versions
make doctor
```

### Pre-commit Hooks

If you installed pre-commit hooks, these checks run automatically on `git commit`.
To run all hooks manually:

```bash
pre-commit run --all-files
```

---

## PR review outcomes

Use the same decision labels for every PR, whether human-authored or AI-assisted:

- **`APPROVE`** a reviewed, non-blocking change; optional suggestions can accompany approval instead of delaying it.
- **`REQUEST_CHANGES`** for an actionable must-fix defect, with the affected code and required correction clearly identified.
- **`COMMENT`** when asking a question or when a review is not yet decisive. The author cannot approve their own PR; never imply an AI review is an independent human approval.
- Code approval and GitHub Actions **run approval** are separate. `action_required`, pending, failed or stale required CI checks do not permit merge, even if a code review is approved. Confirm final-head CI, resolved blocking findings, applicable independent/security/integration requirements and the maintainer's merge decision before merging.

See [Pull request guide — PR review outcomes](docs/agents/pull-requests.md#pr-review-outcomes-common-decision-rules). Existing repository-specific branch, release, security and required-review safeguards continue to apply.

This repository also follows the CUBRID Lab [PR review standard](https://github.com/cubrid-lab/.github/blob/main/docs/PR_REVIEW_STANDARD.md): check automated review results and reply to every review comment before merging, get an independent review for library code, public API, CI/publish workflows and release notes, and never approve your own PR. Where another rule in this guide asks for less, the standard applies.

## Pull Request Guidelines

### Before Submitting

1. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/my-feature main
   ```

2. **Write tests** for any new functionality. We require ≥ 95% coverage.

3. **Run the offline test suite** and ensure all tests pass:
   ```bash
   make test        # every offline test, including the repository-tooling tests
   ```

4. **Run the shared lint, format, type, security and docs-reason checks**:
   ```bash
   make check
   ```

5. **Run integration tests** if your change affects database interaction:
   ```bash
   docker compose up -d
   export CUBRID_TEST_URL="cubrid+pycubrid://dba@localhost:33000/testdb"
   tox -e integration
   ```

### PR Content

- Keep PRs focused — one feature or fix per PR.
- Write a clear description explaining _what_ and _why_, and title the PR as
  described in [Pull request and commit titles](#pull-request-and-commit-titles).
- Reference related issues in the PR body (e.g., `Fixes #42`), not in the title.
- Update documentation if your change affects the public API.
- Update `CHANGELOG.md` with a summary of your change.

### Temporary scripts and repair tools

A one-off script, probe, dataset, workflow or manual repair tool is acceptable
when a bounded task needs it (for example a one-time data repair or a profiling
run) and nothing permanent already covers it. Keep it small and remove it when
the task is done. A PR that adds one states, in the PR description or next to
the tool:

- why it exists and why existing tools do not cover it;
- the local owner and the repository issue that tracks it;
- the removal trigger, the specific event that ends its use;
- where the evidence it must produce will be recorded (usually that issue);
- the next review point. An unknown expiry is not permission to keep it
  indefinitely: name the event that reopens the decision.

Run it locally or manually by default. Add a CI job or tests only in proportion
to how risky and hard to reverse its effects are, and explain what protection
they add that existing checks do not.

At the trigger, the owner reviews the tool in the tracking issue and either
removes it or records a concrete remaining caller and a new review point. Having
no search hits does not prove nobody uses it. Before removing it, map its callers,
tests and fixtures, Makefile targets, CI path filters, packaging and release
consumers, docs, dependency declarations and compatibility promises. Delete only
what is confirmed irrelevant, and keep independent product regression tests. The
removal PR lists each path with a remove or retain reason and the validation run
on its final head.

Permanent release automation (for example `publish.yml` and its scripts) and
supported older-driver compatibility paths (for example the CUBRIDdb workarounds)
are not temporary tooling; they follow the release and compatibility rules instead.

Examples from this repository:

- The one-time historical release sync helpers (three scripts with their tests and
  an audit record) were tracked in #1182 with the removal trigger "after the release
  publication and credit checks finish". Once #1220 verified every published Release
  body, they were removed with their CI path filters checked.
- The former `check-all` Make alias of `make check` shows the full cycle: its
  1.11.5 deprecation notice named the trigger (removal after the next minor
  release), and after 1.12.0 shipped it was removed in PR #1314 with its callers
  checked.

### Review Process

- The same review and merge policy applies to human-authored and AI-assisted
  work, regardless of OpenCode, Codex, Claude Code, ChatGPT or other tools.
  Required GitHub CI results are authoritative at the final PR head;
  local checks are encouraged. Oracle, Copilot and `agent-review` are
  optional advisory reviews, not tool-specific approval gates.
  The responsible maintainer verifies changes and chooses whether to merge.
  Keep independent scrutiny for security, CI permissions, and publishing.

- CI must pass (lint, offline tests, integration tests).
- Maintain backward compatibility unless explicitly approved.
- `.github/CODEOWNERS` requests maintainer review automatically for release, CI,
  security-policy, dialect, compiler, reflection and Alembic paths. It only routes
  reviews: it is not a security boundary, and other changes do not wait on a code owner.

Contributors install the `dev` dependency group, run the shared checks, update affected docs
and open a PR with motivation, commands/results and reasons for checks not run.
For documentation changes, run `python scripts/generate_llms_full.py` (it regenerates
`docs/llms-full.txt` and copies the canonical `docs/llms.txt` index to the root
`llms.txt`; edit only `docs/llms.txt`) and, in a
docs environment with `mkdocs-material` and `pymdown-extensions`, `mkdocs build --strict`.
`python scripts/check_docs_links.py` reports broken local links, anchors, unclosed code
fences and missing commands, as the required `docs-check` CI job does.
Maintainers coordinate optional AI-assisted reviews, final integration,
release classification, repository secrets and GitHub labels. No particular agent
installation, repository-secret access or named coauthor is required to contribute.
Preserve actual authorship; separate AI review notes from executed test evidence.
Use English for GitHub issues, pull requests and comments; localized documentation contributions remain welcome.

Update matching behavior documentation. If none is needed, use a populated
standalone physical source line `Docs: not needed - <reason>` rather than leaving the placeholder;
the explanation must contain visible text. Empty emphasized link captions such as
`[**<!-- empty -->**](/issue)` or `[**![](/img)**](/issue)` do not supply a reason,
while `[**tests only**](/issue)` does. The `docs-not-needed` label remains
maintainer-controlled. For translation help,
state missing languages and a reason in the PR body. That is a request, not
permission: only explicit maintainer approval via the existing
`translations-deferred` label defers the translation gate, with follow-up recorded.
Korean-required and other-language advisory checks remain unchanged.

Reusable workflow updates use reviewed upstream commit SHAs. Verify the target
file and `workflow_call` inputs at that commit, update the related callers together,
and validate through a PR. The pinned doc-lint job still downloads its configured
main-based assets; pinning the caller does not freeze those assets.

### Agent-review evidence gate

`agent-review` is optional **diagnostic information**, not a required check,
a code approval or a condition of merging. The current script may still
summarize review records using legacy tool-specific evidence classifications;
that output is **not** the project's acceptance policy. Do not make its
check name a protected required context: a PR may impersonate GitHub Actions
check names. Reviewers assess any useful findings independently.

The tool-neutral merge policy is: required GitHub CI passes at the relevant
head, verified blocking issues are addressed, and the responsible maintainer
makes the final decision. Release, security and protected-path requirements
continue to apply, regardless of coding tool. First-time fork workflows
may require maintainer approval to run; this is an Actions security control.

## Repository-local issue ownership

Issues own implementation and acceptance in the repository whose files change.
Provide a self-contained local problem, scope, owner, tests, and closure
decision. Sibling repositories may be cited with Refs owner/repo#N when they
supply a real dependency or compatibility contract; their priorities and
completion are not inherited. Close only this repository's issues (Closes #N).
PRs with no local issue may state N/A and a reason. The existing PR title check
rejects direct cross-repository issue-closing keywords, including emphasized or
linked ones, in the PR body, the PR title and commit messages. The title and
commit messages make up the squash commit and are read as plain text; an edit to
the squash message at merge time is not checked. In the body, the check ignores
fenced and indented code blocks and HTML comment blocks only where it can follow
the Markdown exactly, so anything uncertain is checked: code and comment blocks
inside list items, footnotes and block quotes are always checked; after a fence
it cannot track (in a list item, block quote or raw HTML, on an indented line,
or as a line that only looks like a fence), later fences and comments are
checked; after anything that may start an HTML tag, even in prose or inline
code, later comments are checked; and after a raw-text element name such as
`<textarea>` or `<select>`, nothing is ignored. Inline code and inline comments
are always checked. External contributors do not need to install internal agent
tools or create duplicate work.

### Good first issues and contribution claims

An unassigned `good first issue` is open to **human-led contributors**, including people who direct and review AI-assisted work. They can start and submit a PR **without prior maintainer approval, GitHub Assignee access, or internal AI tooling**.

Before beginning, check the issue's Assignees, comments and open PRs. A brief comment expressing interest helps avoid duplicate work but is optional; it is not a permission gate or an exclusive claim. If someone already owns the issue or is preparing a PR, coordinate first. Maintainers handle issue assignments and labels, including requests from contributors who cannot self-assign.

`good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.

Existing tests, docs requirements and PR review/merge policies remain unchanged.

## Pull request and commit titles

This section covers pull request titles and commit subjects. Issue titles use type-only prefixes such as `feat:` and `bug:`; use the local issue templates and [AGENTS.md](AGENTS.md) guidance. Pull requests are squash-merged and the pull request
title becomes the commit title on `main`, so the pull request title is the one
that must be right. The `PR title` check enforces it.

```text
type: description
type(scope): description
type!: description
type(scope)!: description
```

- **type** (lowercase, exactly one of): `feat`, `fix`, `docs`, `test`, `perf`,
  `refactor`, `ci`, `build`, `chore`, `style`, `revert`.
- **scope** is optional: lowercase letters, digits, `-` or `_`, such as
  `compiler`, `aio`, `deps` or `release`.
- **`!`** before the colon marks a breaking change. Follow the repository's
  release policy for breaking changes as well.
- Exactly **one space** after the colon.
- **description**: English and specific (name the function, type or behavior
  that changed). Start with a lowercase letter unless the first word is an API
  name, acronym or proper noun. No trailing period.
- No bracket, status or priority prefixes (`[Bug]`, `[WIP]`, `Track:`,
  `epic:`, `P1`). Open a draft pull request for unfinished work; priority and
  size are labels.
- No issue or pull request numbers in the title. Put `Closes #123` or
  `Refs #123` in the pull request body. GitHub appends the pull request
  number, for example `(#456)`, to the squash commit by itself.

| Type | Use for |
|------|---------|
| `feat` | A new user-facing capability |
| `fix` | Corrects wrong behavior, including security fixes |
| `docs` | Documentation only |
| `test` | Tests only |
| `perf` | Faster or lighter with no behavior change |
| `refactor` | Restructuring with no behavior change |
| `ci` | CI workflows and their configuration |
| `build` | Packaging and the build system |
| `chore` | Maintenance: releases, dependency bumps, housekeeping |
| `style` | Formatting only |
| `revert` | Reverts an earlier change; name it in the description |

The type also sets the next release version: `feat` asks for a MINOR release,
and `fix`, `perf` and `docs` for a PATCH. A change confined to `samples/` or
contributor tooling adds no capability to the published package, so give it
`docs`, `test` or `chore` rather than `feat`.

Examples:

```text
fix(protocol): keep the CAS session after OUT_TRAN
feat(aio): add a charset connection option
docs: document JSON as_numeric() input limits
chore(deps): bump ruff from 0.16.8 to 0.16.9
chore: release v1.9.0
refactor(compiler)!: drop legacy LIMIT rendering
```

Issue forms prefill a type prefix; keep it and write the rest of the title the
same way. A tracking issue (epic) uses the type of the work it tracks.

Maintainers merge with **squash merge only** and keep the pull request title as
the commit title. Branch commits are squashed into the commit body, so keep
their messages meaningful and keep any `Co-authored-by:` trailers intact.

---

## Releases

Contributors never release. Add user-visible changes under `## [Unreleased]` in
`CHANGELOG.md`, and do not change `__version__` or add a dated `## [X.Y.Z]`
section in an ordinary PR: a merged version change is what starts an automatic
release. Maintainers prepare release PRs with `release-please.yml`; see
[`RELEASING.md`](RELEASING.md).

---

## Reporting Issues

Search for an existing issue first, then use the closest issue form. Keep its
prefilled title prefix (`bug:`, `feat:`, or `chore:`); for a custom issue, use `bug: ...`, `feat: ...`, or another type-only prefix without a module scope.

Reporters describe impact and reproduction; they do **not** need permission
to apply GitHub labels. Maintainers assign a type label, one
`priority: <value>` and one `size: <value>` label (plus `area:` when relevant).
Topical labels such as `testing` may also be present.
Human-submitted CLI/API issues with incomplete metadata receive
`status: needs triage`. The maintainer corrects the metadata and removes
that label. Workflows creating issues with `GITHUB_TOKEN` must set the title
and labels themselves: GitHub does not start another workflow from that event.

When reporting a bug, please include:

- Python version (`python --version`)
- SQLAlchemy version (`pip show sqlalchemy`)
- CUBRID server version
- CUBRID-Python driver version
- Minimal reproduction code
- Full traceback

For feature requests, describe the use case and expected behavior.

Report urgency and approximate scope even if you cannot edit labels. Maintainers
or triagers assign the required canonical priority/size labels; contributors do
not need label-write access.

---

## Questions?

Open a [GitHub Discussion](https://github.com/cubrid-lab/sqlalchemy-cubrid/discussions)
or file an [issue](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues).

## Keeping issue descriptions actionable

Before coding, agree the issue's problem, expected behavior, scope, completion
criteria and validation method. Keep the body as the current specification;
record dated progress in comments. Maintainers reconcile closed dependencies
and completed checklist items after a related merge or handoff. Preserve the
original reproduction's revision and limits: older evidence is not proof of
current behavior. Priorities/sizes belong in labels, execution order in the
backlog tracker. Research closes on a documented decision, not an implied
promise to implement every proposed option.

Human-led contributors may work on an unclaimed issue and submit a PR without
prior maintainer authorization or the permission to self-assign. Check current
Assignees, comments and open PRs; coordinate before duplicating claimed work.
Maintainers manage assignment and handoffs. Autonomous agents operated by
maintainers need assignment and explicit authorization before implementation of non-reserved work; no newcomer-reserved issue may be taken or modified.
A reviewer does not need to be an issue assignee.

## Minimum PR validation

Follow the [CI execution policy](docs/CI_POLICY.md). PRs run the full offline suite
with the 95% coverage floor, but live integration on PRs is representative, not
full-matrix evidence. Run relevant regression tests locally and report
commands/results; request exact-head full validation where compatibility requires it.


## Issue difficulty (separate from size)

Alongside the existing priority and size review, maintainers and authorized
triagers apply **one difficulty label only when the evidence supports it**:

- `difficulty: beginner`: basic repository skills and clear, bounded checks.
- `difficulty: intermediate`: project-specific implementation or focused
  integration and failure-case validation.
- `difficulty: advanced`: specialist protocol, concurrency, data integrity,
  security, compatibility or architecture knowledge and correctness risk.

Consult the affected current default-branch source, issue evidence, acceptance
criteria, dependencies and overlapping PRs; do not infer difficulty from size,
priority, the title or keywords. If evidence is insufficient, leave difficulty
unset and record why. Re-fetch the saved labels and verify the difficulty or
the recorded reason it remains unset; remove the intake label only after
overall triage is complete. Do not change unrelated labels, priority, size,
ownership or triage status solely to classify difficulty.

Autonomous agents must never relabel existing newcomer-reserved issues; only
human maintainers may classify them without changing the reservation. Difficulty
does not authorize implementation, workflow execution, merging or release.
See the [shared difficulty rubric](https://github.com/cubrid-lab/.github/blob/main/docs/ISSUE_DIFFICULTY.md)
for examples. Existing repository-specific review and validation rules remain
unchanged.

## Issue handoff and development progress

Use the issue and PR's actual state as evidence. Classification, authorization,
implementation, review and completion are **different decisions**:

1. **Intake / triage:** A newly filed issue starts with `status: needs triage`.
   Check evidence or reproduction, duplicate open/closed issues and overlapping
   PRs, repository scope, type, priority, size, dependencies, and verifiable
   acceptance criteria. A maintainer removes the intake label only after
   confirming the saved GitHub metadata. Do not infer priority, size, difficulty, or triage
   completion automatically from the title or an AI suggestion.
2. **Ready:** Triage completion alone does not authorize development. Record
   the Ready decision in the issue only when the intended outcome and non-goals are bounded, blockers
   have been resolved, and any repository-specific product, architecture,
   safety or compatibility decisions have been accepted. Unresolved research
   remains investigation; blocked work records its dependency and next action.
3. **In Progress:** Before maintainer-directed or autonomous implementation,
   identify the actual implementer in the GitHub Assignee field, check whether
   another open PR already owns the change, and link the implementation PR to
   its issue. Human-led outside contributors may propose a change on an
   unclaimed issue without prior assignment or an AI-tool-specific approval;
   coordinate with existing assignees and follow the local contribution rules.
4. **In Review:** A PR is in review only when its scoped change and verification
   evidence are available. Check the required CI on the final PR head, test
   coverage appropriate to the risk, unresolved review findings and any
   repository-specific independent review or live-system validation. A bot
   review or passing CI cannot replace an outstanding product/safety decision.
5. **Done:** Record the actual disposition: a merged and validated change,
   a completed investigation with evidence, or an explained duplicate/not-
   planned closure. Use an issue-closing PR keyword only if merging actually
   satisfies its acceptance criteria. A merged PR is not proof that any
   deferred integration, fault, security or release verification has passed.

**Tracking without boards:** GitHub Issues and pull requests are the only
workflow tracker. The sole lifecycle label is `status: needs triage` for
unreviewed intake. Once triage is completed, remove that label after checking
the actual saved issue metadata; do not create `status: ready`, `status: in
progress`, or other duplicate workflow labels. Record the **Ready** decision,
remaining dependencies, and next action in the issue. For **In Progress**,
identify the actual implementer using Assignees and add a concise start/handoff
comment; link the working PR when it exists. **In Review** is visible from the
linked open, non-draft PR and its actual review/check status. A **Blocked**
issue records the blocker, responsible party, and unblock condition in a
comment. **Done** is the issue's Closed state with the recorded validated
outcome or explained disposition, not merely the existence of a merged PR.
Do not configure or depend on GitHub Projects/boards. Priority measures impact,
size estimates effort, and difficulty describes required expertise and correctness risk; none represents work-in-progress.
This guidance introduces no new automated merge gate and does not supersede
this repository's design, testing, security, or release requirements.

## Human-led and bounded autonomous contributions

Human-only and human-directed AI-assisted contributions are equally welcome under the existing unclaimed-work path; no agent tool or tool-specific reviewer is required.

`good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.

External or maintainer-operated autonomous agents may participate only on explicitly authorized, narrowly scoped, non-reserved local issues with an accountable human operator and a verified GitHub assignee. Check ownership and overlapping PRs, record acceptance criteria, affected files, non-goals and stop conditions before work, and stop when scope, permission, safety or evidence is uncertain. This is not authorization for other work, workflow privileges, merge or release. Report material agent involvement, actual checks and results, omitted checks, residual risks and the extent of human verification truthfully. No evaluation score or author/self-review replaces applicable CI, independent review or required human approval; a separate agent review may satisfy an existing independent-review requirement only where local policy permits, never a required human approval.

Preserve the SQLAlchemy compiler, dialect/DB-API contracts, support matrix, real CUBRID checks where needed and existing migration/release policy. Existing local engineering, testing, security, review and release requirements remain unchanged. Record and review actual evidence from a bounded pilot before expanding autonomous participation.
