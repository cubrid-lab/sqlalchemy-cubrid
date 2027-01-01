# AGENTS.md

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

**Verify the PR on GitHub.** Compare the base selector with the repository's
current default branch and inspect Files changed. With GitHub CLI, use
`gh repo view OWNER/REPO --json defaultBranchRef` and
`gh pr view NUMBER --repo OWNER/REPO --json baseRefName,headRefOid,isDraft`.
If the base differs, stop and confirm the documented exception. If the PR is
a draft or a prerequisite is open, wait. Repeat after retargeting or a new
commit and verify the diff, checks and review on the displayed commit.

## Issue, PR, and commit writing (sqlalchemy-cubrid)

Issue titles use **type only** (such as `feat: ...`, `bug: ...`), with no required module scope. Explain a clear human-readable problem or goal and verifiable acceptance criteria; separate verified observations from assumptions and omit personal comments/internal IDs. Triage evaluates validity, duplication, scope, priority and size; PRs/commits follow local Conventional Commits and existing PR validation gates. Follow the local [contribution guide](CONTRIBUTING.md) and issue templates.

Project knowledge base for AI coding agents.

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
| Release | [Release Process](#release-process), [GitHub Release Policy](#github-release-policy), [RELEASING.md](RELEASING.md) | `make release-check VERSION=x.y.z` (read-only; never release by hand) |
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
- File at most three issues per task, the ones that affect users most. List the others in your final report.
- Never put a vulnerability in a public issue, including a server crash or a way around a safety check; follow [SECURITY.md](SECURITY.md).
- Leave out passwords, connection details, and private code or data.

## Verify before you claim

"Reproduced", "fixed" and "works" need output from a real CUBRID in the current task. Reading the code or passing offline tests is not enough for a claim about database behavior.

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

Use this for another CUBRID version or a clean database, so that the person's database is not touched. Never open existing data with another CUBRID version.

Choose a random number for this check and write it instead of `NNNN` in every command below, so that two checks at the same time never share a server. Docker Compose rejects the name if you leave `NNNN` in it. If port 33114 is taken, use another free port everywhere.

Then check that the name is free. Both commands must print nothing; otherwise choose another number.

```bash
docker ps -aq --filter label=com.docker.compose.project=sqlalchemy-cubrid-verify-NNNN
docker volume ls -q --filter label=com.docker.compose.project=sqlalchemy-cubrid-verify-NNNN
```

Start it, and repeat the settings on every command:

```bash
make try COMPOSE_PROJECT_NAME=sqlalchemy-cubrid-verify-NNNN CUBRID_TEST_PORT=33114 CUBRID_VERSION=11.4
make csql COMPOSE_PROJECT_NAME=sqlalchemy-cubrid-verify-NNNN CUBRID_TEST_PORT=33114 CUBRID_VERSION=11.4 SQL="SELECT VERSION()"
```

For scripts and tests, set the whole connection, because a value left in the shell can point to another server: `CUBRID_TEST_URL=cubrid+pycubrid://dba@127.0.0.1:33114/testdb`, with `CUBRID_TEST_AURL` unset.

When all checks are done, remove the server that you started, and only that one. This deletes its data:

```bash
docker compose -p sqlalchemy-cubrid-verify-NNNN down -v
```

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

## Development Workflow (cubrid-lab org standard)

Every contribution follows the **same review criteria**, whether implemented
by a person, OpenCode, Codex, Claude Code, ChatGPT, Copilot, or another tool.
No particular AI reviewer or pre/post-review sequence is a prerequisite.
See [CONTRIBUTING.md](CONTRIBUTING.md) for this repository's validation commands.

1. **Scope and implement:** keep the PR focused, add relevant tests, update
   affected documentation, and identify unrun checks and remaining risks.
2. **GitHub CI:** use required GitHub Actions checks as the authoritative
   validation of the final PR head, including lint, unit, integration/live,
   security, docs and release checks wherever applicable. Local checks are
   encouraged but are not an additional mandatory merge gate.
3. **Code review:** examine functionality, tests, security, regression risk,
   and maintainability. Oracle, Copilot and `agent-review` are optional,
   **advisory** inputs—not approval or alternate gates based on coding tool.
4. **Final decision:** address or disposition findings, verify the final
   source and required CI, and leave merging to the responsible maintainer.
   Preserve independent approval for high-risk security, CI permissions
   and release/publishing paths under existing project safeguards.

Do not weaken branch protections, live CUBRID checks, protected code paths,
security constraints or release/publishing controls through a documentation
simplification.

## Agent PR scope and review guardrails

These guardrails apply regardless of the implementation tool:
- Define the acceptance criteria, affected files, non-goals and validation
  before substantial implementation; keep changes independently reviewable.
- Evaluate review findings against reproduced behavior, risk and impact.
  AI-generated severity labels alone never justify scope expansion.
- Fix verified issues and run relevant checks on the final code state.
  AI review rounds are optional; avoid duplicate review requests and bot spam.
- Maintain contributor credit and preserve existing PR discussion history.
  For external contributions, request a new review after the author updates
  the relevant head.
- Do not merge unresolved critical/security defects or failed required CI.

## PR review outcomes (common decision rules)

Apply the same outcome rules to human-authored and AI-assisted PRs. Review the actual diff, linked issue, compatibility, tests, documentation, safety and risks on the **current head commit**.

- **`APPROVE`** when the reviewed code has no substantive blocking finding. An optional improvement may be suggested in the approval; do not leave a clean external PR at `COMMENT` solely because of non-blocking polish. Re-evaluate if the head changes.
- **`REQUEST_CHANGES`** for a concrete must-fix correctness, regression, test, compatibility, security, safety or policy finding. Point to the affected code and an observable failure/acceptance condition; re-review after a fix.
- **`COMMENT`** for a question, preliminary/undecided review, or a non-decisional note. For a PR authored by the same GitHub account, GitHub self-approval is unavailable: record review findings honestly instead of manufacturing an independent approval.
- **Approval is not CI or workflow authorization.** A code review may be approved before CI finishes, but `action_required`, pending, failed, stale, skipped required checks or a workflow awaiting an external-contributor run authorization are **not** passing CI. The workflow-run authorization is separate from a PR `APPROVE`.
- **Merge only after all applicable gates.** Check required statuses on the final head, unresolved threads, repository-specific integration/security/independent-review requirements, protected paths and the maintainer's explicit merge decision. AI/bot output is advisory, never human approval or executed-test evidence. An approval never waives a release/publishing gate, permits admin bypass of failing checks, or authorizes automatic merging of security/workflow changes.

This section standardizes review **outcomes**, not branch protection, required reviewer counts, contributor reservations, release cadence or project-specific safety gates.

## Organization PR review standard

This repository follows the CUBRID Lab [PR review standard](https://github.com/cubrid-lab/.github/blob/main/docs/PR_REVIEW_STANDARD.md): check the automated review results (CodeRabbit, Greptile and, where enabled, CodeQL) and reply to every review comment, including late ones, before merging; get an independent (agent or human) review for library code, public API, CI/publish workflows and release notes; the author does not approve their own PR. AI and bot findings stay advisory, but each one still gets a reply. The other review rules in this file apply in addition; where one of them asks for less, the standard applies.

## Review disposition and merge evidence

- Record the tested head, required GitHub CI results, checks not run,
  remaining risks, reviewer findings and maintainer merge decision.
- Resolve each actionable finding by a focused fix plus verification,
  a reasoned rejection, or an explicitly tracked follow-up. Maintain
  separate handling for confidential security findings.
- Add one final reply per relevant inline thread. Reviewers/maintainers
  confirm the updated code before marking threads resolved; a reply,
  outdated diff or bot verdict is not proof of resolution.
- Keep one concise, editable status comment when automated agents assist.
  Treat Oracle, Copilot and `agent-review` output as optional context only.
- The responsible maintainer checks the final relevant head, required CI
  and any independent high-risk approval before merging.

## PR overlap and execution order

- **Before opening a PR:** check the linked issue's current decision and
  dependencies, relevant open PRs, and changes merged into `main` since the
  branch was created. Overlapping filenames call for review, not automatic
  rejection. In the PR, name relevant `Supersedes #N`, `Depends on #N`, or
  `Parallel to #N` relationships, with a brief reason; otherwise say `None`.
- **Select a canonical implementation:** compare the accepted behavior, scope,
  validation, and maintainer decision. Neither the newest PR nor the lowest
  issue number automatically wins. Do not merge a narrower, outdated policy
  after a more complete, incompatible replacement has landed.
- **Before merging:** repeat the overlap and dependency check against current
  `main` and other open PRs. A green check or an AI recommendation does not
  override an unresolved design decision, an incompatible release boundary,
  protected-path approval, or a blocking finding.
- **When policy changes:** inspect open issue descriptions, open PRs and
  contributor-facing templates for contradictory instructions. Update the
  active work and explain any superseded plan during the same review cycle;
  otherwise record an explicit, narrowly scoped follow-up.
- **After merging:** the responsible maintainer reconciles linked issues and
  competing open PRs in the same review cycle. Comment and close a truly
  superseded PR with a link to its replacement; if independent work remains,
  explain why and update its scope. Coordinate with external contributors,
  retain their history, and do not close a parent issue until its own acceptance
  criteria are satisfied.
- **Priority is not merge readiness:** `priority: critical`, `priority: high`,
  `priority: medium`, or `priority: low`
  on an issue records urgency and impact; `size:` records effort. Choose the
  next *executable* PR based on issue priority, satisfied dependencies, risk,
  validation, and maintainer release decisions. A high-priority blocked issue
  may need a decision before code, while an independent lower-priority PR can
  proceed. Neither creation date nor PR number determines execution order.
  Record exceptional reprioritization with a reason in the relevant issue.

This is a maintainer workflow, not another CI gate or a request for duplicate
status checks, bots, or cross-repository trackers.

## Issue specification and ownership

Issues and implementation acceptance are repository-local: file work in the
repository whose code, workflow, or documentation must change. Each repository
owns its scope, priority, assignee, validation, release decision and closure.
Every issue must be understandable without opening another repository's issue.
When several repositories need changes, create a separate, self-contained issue
and PR in each repository. Never use an issue here as an organization-wide
tracker, a shared implementation contract or an approval gate for other projects.
Link another repository's issue only when its concrete technical behavior is
essential evidence for local reproduction or verification; do not cross-link
implementation issues by default or inherit another repository's acceptance
criteria, ownership or closure requirements.

Before publishing or editing an issue, inspect its title and full body:
- Describe this repository's problem, evidence, affected files and actual Make
  targets, expected behavior and checkable completion criteria.
- Exclude contest/judging, assessment, submission, presentation rehearsal,
  evaluation-tag/SHA freezes and event-timed implementation gates. Commit or
  release identifiers belong only where needed to reproduce technical behavior.
- Do not invent `make spec-*` targets, assume a sibling project's commands apply
  here or prescribe a universal command/report format without checking this
  repository's Makefile and CI.
- Search for duplicate issues and conflicting target semantics before posting;
  reread the saved title/body and correct misplaced scope or references.
Never use issue auto-closing keywords with another repository's issue; its
maintainer controls closure. The existing required PR title check rejects
direct foreign-repository closing references in the PR body, the PR title and
commit messages while allowing Refs links. `main` is squash-merged with the PR
title and the commit messages; an edit to the squash message at merge time is
not checked, so do not add foreign closing keywords there.

An issue body is the current work specification, not a session transcript.
Before implementation, maintainers/agents must ensure it states the problem
and impact, evidence with a revision/environment, reproducible steps or the
investigation question, expected behavior, scope/non-goals, relevant files,
verifiable completion criteria, validation method and actual dependencies.
Say "not verified" when evidence is missing; never invent a reproduction,
server result, release availability or test command. Small docs tasks need
only the applicable fields. Research issues close on a recorded decision;
implementation follows the agreed contract.

- Keep priority/size in canonical labels and execution order in the backlog
  tracker. Do not prepend repeated triage banners to individual issue bodies.
- Put dated progress, pause/resume instructions and review outcomes in issue
  comments. Keep historical reproductions and source links in the body with
  their original revision/date and clear evidence limits.
- Reconcile completed work and closed dependencies when scope changes, a
  related PR merges, work is handed over or the issue is closed. Closed work
  is reference evidence, not a blocker. A merged upstream PR is not proof
  that a compatible release is available.
- For maintainer-operated autonomous agents and internally assigned work, maintainers must set the actual implementer in GitHub Assignees before implementation. Comments alone are not a substitute for this agent assignment; autonomous agents must never take or modify `good first issue` work.
- Human-led outside contributors (including those using AI assistance under their direction) may work on an unclaimed issue and open a PR without prior approval or Assignee permissions. Check active assignments, comments, and PRs; an interest comment is encouraged but optional. Do not silently take over another contributor's claimed work.
- Maintainers own assignment updates, handoffs and issue labels; preserve contributor evidence and coordinate release-blocker handoffs.
- Before saving an issue edit, check for contradictory current statuses,
  stale dependency/checklist entries, duplicate criteria and unproven claims.
  Re-read the issue after saving. Never mark a tracker complete just because
  its children merged; confirm its integration acceptance separately.

## Issue triage lifecycle

Every newly opened issue in this repository starts with `status: needs triage`.
Forms attach it immediately, and the `issues: opened` workflow covers external
submissions. Tools using `GITHUB_TOKEN` must include it at creation because
their events do not retrigger an issue-opened workflow.

1. **Validity and scope:** inspect facts/unknowns, impact, issue type, owning
   repository, acceptance checks, existing PRs and duplicates. Close duplicates
   or invalid requests with an explanation; do not invent evidence.
2. **Relative priority:** review **every currently open issue** here
   (paginating if necessary), relevant release/security risks, active PRs,
   readiness, and actual dependencies before confirming one
   `priority: critical/high/medium/low`. Reprioritize existing work only
   when evidence warrants it and record why.
3. **Effort:** assign exactly one existing `size: XS/S/M/L/XL`. Split work
   too large for independent review, retaining any parent acceptance contract;
   preserve other labels, assignees and contributor ownership.
4. **Read back:** after saving type, priority and size labels, fetch the issue
   again. Remove `status: needs triage` only after confirming its actual
   labels, duplicate disposition, scope, and review decision. Otherwise retain
   the status. No bot may automatically score priority or complete triage.

Triage is not a new PR merge gate and does not weaken existing validation,
security, protected-path or release requirements.

## Issue Labeling (cubrid-lab org standard)

For maintainer/agent-managed issue creation in this repository, first set
`status: needs triage`. Finalize exactly one `priority: <value>` and one
`size: <value>` during maintainer triage,
alongside a type label (`bug`/`enhancement`/`documentation`/`chore`/`ci`/…) and an
`area:` label when applicable. These must be GitHub labels, not just text in the
issue title or body.

Maintainers and triagers own label policy and apply or create the canonical GitHub
labels. Authorized agents filing or triaging on their behalf apply the same
canonical labels. Outside reporters do not need label-write permission: they can
describe urgency and effort, but those descriptions help triage and do not
themselves assign a label.

Issue titles use `type: description` without a module scope, as described in [CONTRIBUTING.md](CONTRIBUTING.md) and the issue templates.
`.github/workflows/issue-triage.yml` marks externally opened issues with
`status: needs triage` without guessing priority/size. Authorized agents and
workflows using `GITHUB_TOKEN` must include that label at issue creation;
their own issue events may not start another workflow. Maintainers remove the
label only after verification of the completed triage.

Use the following exact names, with **one space after the colon**:

- Priority: `priority: critical`, `priority: high`, `priority: medium`, `priority: low`.
- Size: `size: XS`, `size: S`, `size: M`, `size: L`, `size: XL`.

Do not introduce variants such as `priority:high`, `priority-high`, `P1`, or
`size:S`. Reuse the repository's canonical labels; if a required label is missing,
create it with the exact name above before filing the issue. This policy governs
new issue creation, not bulk renaming or relabeling existing issues unless
explicitly requested.

Priority reflects urgency and impact; size estimates implementation effort and
helps contributors pick appropriately scoped work.

| Label | Meaning | Rough guide |
|-------|---------|-------------|
| `size: XS` | Trivial change | < ~10 lines; single-file typo/config/one-liner |
| `size: S` | Small change | One file or one focused function; a single test or doc page |
| `size: M` | Medium change | A few files; a new test module, a bug fix with tests, a CI job |
| `size: L` | Large change | Cross-cutting change across many files; multi-artifact (e.g. demo GIF + video + docs) |
| `size: XL` | Very large | Consider splitting into smaller issues before starting |

Rules:

1. **Size reflects effort, not importance** — a one-line fix for a critical bug is still `size: XS`.
2. **Maintainers finalize both `priority:` and `size:` after review.** If scope
   or impact is uncertain, retain `status: needs triage`; a provisional estimate
   is not evidence of a completed review.
3. **`good first issue` should be `size: XS` or `size: S`.** If a good-first-issue grows
   past `size: S`, re-scope it or drop the `good first issue` label.
4. **`size: XL` is a signal to split**, not a green light to start a sprawling change.

### Good first issue lifecycle

- **Human-led community contributors, including people directing AI-assisted code:** an unassigned `good first issue` is open for participation. They may start and submit a PR without prior maintainer authorization, GitHub Assignee permissions, or internal agent tooling.
- Before starting, check existing Assignees, comments, and open PRs. An interest comment is welcome but optional; it is neither an approval requirement nor an exclusive reservation. Coordinate before overlapping or taking over claimed work.
- **Autonomous coding agents:** `good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.
- Human maintainers alone handle the newcomer lifecycle below. Human contributors without assignment rights may still submit PRs; ordinary CI and review gates remain mandatory.
- Unclaimed: retain `good first issue`.
- On opening a PR: maintainers remove `good first issue` and add `status: in progress`, coordinating ownership.
- On merge: close the issue. If a PR closes unmerged: check for other open PRs before restoring `good first issue` and removing `status: in progress`.
- Keep at least three genuinely unclaimed XS/S good first issues with a small blast radius and an existing reference pattern.
- A non-newcomer release-blocker handoff to an autonomous agent needs a recorded maintainer decision after checking Assignees, comments and open PRs.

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

## Commit Convention

Pull request titles and commit subjects follow
[CONTRIBUTING.md - Pull request and commit titles](CONTRIBUTING.md#pull-request-and-commit-titles):
`type(scope)!: description` with types `feat`, `fix`, `docs`, `test`, `perf`,
`refactor`, `ci`, `build`, `chore`, `style`, `revert`; English, lowercase start
unless the first word is an API name, acronym, or proper noun; no trailing
period, no issue numbers in pull request titles (use `Closes #N` /
`Refs #N` in the body). Pull requests are squash-merged and the pull request
title becomes the commit title. The `PR title` check enforces it.

### Format

```
<type>(<scope>): <imperative summary of WHAT changed>

- <bullet 1: specific change with file/function context>
- <bullet 2: ...>

Closes #<issue>
```

The copyable example deliberately has no agent-specific footer. Preserve actual
contributor authorship and any existing real coauthor trailers; add new credits
only when they truthfully identify a contributor. Neither a named AI tool nor
a specific agent review sequence is a prerequisite for contributions.

### Rules (MANDATORY)

1. **Subject line describes WHAT changed, not batch/phase labels.**
   - ❌ `fix: batch 4 correctness fixes for 1.0 readiness`
   - ✅ `fix: preserve TZ reflection, STRING national kwarg, and UPDATE LIMIT 0`
2. **Be specific — name the function, type, or behavior.**
   - ❌ `feat: gap fixes, stability messaging, code quality improvements`
   - ✅ `fix: FK actions regex, Alembic guardrails, FULL JOIN/LATERAL rejection`
3. **One logical change per commit.** If subject needs "and" more than once, split.
4. **Never use internal jargon** (batch N, phase N, readiness) — commit history is public.
5. **Type must match content:**
   - `feat` = new capability that didn't exist before
   - `fix` = something was broken and is now correct
   - `refactor` = code moved/restructured but behavior unchanged
   - Don't label a fix as `feat` or a mixed bag as `feat`
6. **Body bullets reference issue numbers** (`#135`, `#136`) for traceability.
7. **Scope is optional** but use it for module-specific changes: `fix(compiler):`, `feat(types):`.
8. **Version in commit message must match actual project version.** Check `sqlalchemy_cubrid/__init__.py` → `__version__`; never reference a stale or placeholder version.

## Release Process

**1.x API compatibility:** keep SQLAlchemy Core/ORM, compiled SQL, types and
value correctness, reflection, migrations and supported-driver semantics stable.
An individually approved **dialect-specific convenience API** may change in a
reviewed **MINOR** after an actual user-impact assessment and usable Upgrade
notes; there is no automatic 2.0 wait or blanket 28-day delay. Do **not**
retroactively erase an explicit published "future MAJOR" deprecation promise:
first ship an API-specific revised warning/migration notice, then review its
later removal independently. In particular, #892's ignored `display_width`
and `values` constructor arguments are a candidate, **not** yet approved for
immediate removal from `main`. Cover positional `SMALLINT(11)` and `BIGINT(20)`
users too. Keep PATCH compatible and all existing CI and publish gates.
Authoritative policy: [`RELEASING.md`](RELEASING.md#public-api-compatibility-in-1x).

**Cadence:** review meaningful release candidates approximately every two
weeks; skip empty cycles. Security/correctness emergencies may ship earlier
only with normal review and validation. The schedule governs **merging a
reviewed release PR**, not Release Please candidate generation or automatic
publishing on a timer. Do not rush an unverified candidate or couple
sqlalchemy-cubrid releases to pycubrid version/date changes. Keep all
SQLAlchemy/Alembic compatibility, CI and publication checks intact.
See [`RELEASING.md`](RELEASING.md#release-cadence) for the operating rule.

Maintainers own release/tag/publication actions and repository credentials.
Contributors provide the change and validation evidence through the normal PR path.

Version is single-sourced from `sqlalchemy_cubrid/__init__.py` → `__version__ = "x.y.z"`
(`pyproject.toml` reads it dynamically). Merging a reviewed release PR is the only
normal way to release: `release-please.yml` opens it (dated CHANGELOG section +
version bump, checked by `make release-check VERSION=x.y.z`), and after the
squash-merge `publish.yml` detects the version change and runs consistency → full
matrix → build → candidate verification (the cookbook smoke test in candidate mode on
the built wheel; `publish-production` needs it) → tag/Release/PyPI → cookbook verification (the
cookbook smoke test called as a pinned reusable workflow, no token) → summary on its own.
Freeze release PRs with `autorelease: review` before editing candidate notes; wait
for preparation to finish and start required PR CI on the final head. Curated
main Unreleased notes are preserved during regeneration; branch-only edits
require the freeze. Freeze only when the maintainer starts reviewing that
candidate for release (at the planned cadence or for an urgent fix), not days
ahead: a frozen candidate is not regenerated, so every later merge to `main`
leaves its notes and final-head CI short of `main`, and removing the label lets
regeneration discard the branch-only edits. Between releases, leave the
candidate unfrozen and merge ordinary PRs normally; once the review starts, hold
ordinary merges until the release PR merges or the review is dropped. Agents may
regenerate, freeze, curate and validate a candidate, but never merge a release
PR: merging publishes to PyPI, which is the maintainer's decision.
Ordinary PRs never change `__version__` or date a CHANGELOG section. Never push
tags or publish by hand; the only manual entry point is the narrow recovery
dispatch of `publish.yml`. A `last-release-sha` override is temporary:
Prepare release stops once a later release containing it is verified, and a
normal PR must remove it (never edit it away inside a release PR). Procedure, failure matrix and recovery:
[`RELEASING.md`](RELEASING.md).

## GitHub Release Policy

These rules add to the release procedure above; the procedures and gates in
`RELEASING.md` stay authoritative.

### Titles

- A Release title equals its tag exactly. Stable tags and titles are `vMAJOR.MINOR.PATCH`.
- No package name, feature, date or suffix in a title (not `sqlalchemy-cubrid 1.2.3`,
  `v1.2.3 — Foo`, `v1.2.3 (corrected)` or `Release v1.2.3`). Drafts follow the same rule.
- Never move, delete or recreate a tag to fix a title. Never delete and recreate a
  published Release.
- Metadata edits keep the notes, assets, published state and prerelease state. When
  editing a draft through the API, always resend `tag_name`: a PATCH without it resets
  the draft's tag to `untagged-…`. `gh release edit` resends `tag_name` automatically;
  raw `gh api` PATCHes must include it.
- Automation enforces these rules: `publish.yml` creates Releases with
  `--title "$TAG"` and, on resume or recovery, fails closed through
  `scripts/check_release_title.py` when an existing Release has another title. It never
  renames one. Agents verify these rules whenever they touch release automation.

### Stale drafts

- Inspect drafts before preparing a release. Never assume a draft is pending.
- Classify each draft against its tag and the PyPI history:
  - Already shipped (tag and PyPI version both exist): publish it with
    `make_latest=false`, or remove it, only after maintainer approval.
  - Never shipped: never publish it. Delete it only after maintainer approval.
- Never delete drafts automatically. Preserve their notes and assets.

### Release notes

- `CHANGELOG.md` is the single source of truth. The Release body is the extracted
  CHANGELOG section plus one `**Full Changelog**` compare link
  (`scripts/extract_release_notes.py`).
- Allowed `###` sections, in this order, only when they have content: Upgrade notes,
  Added, Changed, Deprecated, Removed, Fixed, Security, Performance, Documentation, CI,
  Tests. `scripts/lint_changelog.py` enforces this for `[Unreleased]` and for releases
  after 1.10.0.
- Use `Documentation`, not `Docs`. Put release automation and tooling entries under
  `CI` or `Changed`.
- Release notes follow [the release notes style](docs/RELEASE_NOTES_STYLE.md):
  concise user-impact summaries, verified PR-author credits as `by @username`,
  and `(first contribution 🎉)` only when earlier merged PR history verifies it.
  No separate Contributors heading is used.
- Never rewrite historical notes by default or regenerate them from current
  code. A one-time, explicitly reviewed retrospective cleanup can cover every
  published release only after preserving original bodies and checking each
  version's diff and author evidence. Keep `CHANGELOG.md` canonical and synchronize
  published Release bodies after the reviewed source changes merge. Never invent
  PR/commit references or change tags, dates, assets or publish state.

## Human-readable communication (all agents)

Use this rule for text authored or edited by Codex, Claude Code, OpenCode,
ChatGPT, Copilot, or any other agent. It applies to issues, PRs, reviews,
comments, checklists, status updates, commit summaries, release notes,
documentation, presentations, and other maintainer-facing writing.

- Write for a reader unfamiliar with the underlying script, storyboard,
  automation run, or agent plan. Name the actual project, component,
  action, evidence, and location in ordinary, clear language.
- Never use unexplained internal identifiers as reader-facing labels or
  checklist instructions (for example, `H1, P1, C1, K1, F2` or `A1/B1/R1/R2`).
  Do not substitute `P1`/`P2` for repository priority labels.
- When an internal identifier is necessary for accurate cross-reference,
  **describe the subject first**, then add the identifier in context:
  `sqlalchemy-cubrid dialect introduction (0:20; section 1)`. Use descriptive
  names and timestamps, section titles, or paths wherever practical.
- Use natural, actionable wording. Prefer `Listen to the full narration and
  verify the pronunciation of each project name` to `Maintainer full listen`.
  Avoid compressed task fragments, unexplained acronyms, and generated
  process/status jargon.
- Keep legitimate technical identifiers unchanged in code, tests, structured
  data, logs, specifications, and exact evidence references. Issue numbers,
  filenames, command names, APIs, error codes, and hashes are not prohibited.
  Do not break machine-readable references to improve prose.
- Before publishing, reread the text as a first-time maintainer. It should
  state what happened or needs to happen, why, and where without requiring a
  separate lookup table. Edit an existing editable comment to correct unclear
  wording rather than adding redundant follow-up comments.

Source comments, docstrings, test names, examples, PR descriptions and review
replies follow the local explanation rule below.
State the SQL behavior, why the dialect handles it that way, and the CUBRID
limitation or invariant involved before an issue link such as `(#591)`; the
link stays afterwards for traceability. Do not rename tests, fixtures,
compatibility-suite requirements or exact SQL examples to satisfy this rule,
and revise existing comments only where a new reader would be confused.

These are repository-local writing expectations, not a new CI check, reviewer approval,
or merge gate. This project's dialect compatibility, test, security and
release requirements remain authoritative.

## Local design and evidence authority

This repository owns **the Python SQLAlchemy CUBRID dialect and its supported CUBRIDdb/pycubrid DB-API integrations**. Even when an issue, PR or release note mentions another CUBRID Lab project, its title, opening rationale, test evidence, ADR decision and implementation acceptance must be independently understandable using SQLAlchemy URL dialect selection, SQL compilation, ORM/pool integration, dialect compatibility and its own real CUBRID regressions. Do not copy another repository's language/tool requirements, issue tracking, architecture approval or release schedule.

The pycubrid and CUBRIDdb drivers are real supported runtime integrations; refer to their tested public DB-API behavior, not their project roadmaps or release policies. Use external links as explicit dependency or research context; keep local tests, review decisions and issue closure local. Verify the relevant PR title/body, issue, contributor instructions and published docs for pasted foreign terminology. This is a manual writing check and leaves existing CI and maintainer approval unchanged.

## Human-led and bounded autonomous contributions

Human-only and human-directed AI-assisted contributions are equally welcome under the existing unclaimed-work path; no agent tool or tool-specific reviewer is required.

`good first issue` and any newcomer-reserved task are exclusively for human-led contributors, including people who direct AI assistance. Autonomous agents (external or maintainer-operated) must never claim, comment on, edit, assign, relabel, close, implement, submit PRs for, or otherwise take over or bypass existing newcomer-reserved issues. There are no exceptions, even with specific maintainer authorization. Human maintainers manage any newcomer issue lifecycle; agents may discover and report new opportunities without taking ownership or touching existing newcomer-reserved issues.

External or maintainer-operated autonomous agents may participate only on explicitly authorized, narrowly scoped, non-reserved local issues with an accountable human operator and a verified GitHub assignee. Check ownership and overlapping PRs, record acceptance criteria, affected files, non-goals and stop conditions before work, and stop when scope, permission, safety or evidence is uncertain. This is not authorization for other work, workflow privileges, merge or release. Report material agent involvement, actual checks and results, omitted checks, residual risks and the extent of human verification truthfully. No evaluation score or author/self-review replaces applicable CI, independent review or required human approval; a separate agent review may satisfy an existing independent-review requirement only where local policy permits, never a required human approval.

Preserve the SQLAlchemy compiler, dialect/DB-API contracts, support matrix, real CUBRID checks where needed and existing migration/release policy. Existing local engineering, testing, security, review and release requirements remain unchanged. Record and review actual evidence from a bounded pilot before expanding autonomous participation.
