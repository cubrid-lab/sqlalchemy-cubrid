# Issue guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: writing, filing, triaging and labeling an issue.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

## Issue, PR, and commit writing (sqlalchemy-cubrid)

Issue titles use **type only** (such as `feat: ...`, `bug: ...`), with no required module scope. Explain a clear human-readable problem or goal and verifiable acceptance criteria; separate verified observations from assumptions and omit personal comments/internal IDs. Triage evaluates validity, duplication, scope, priority and size; PRs/commits follow local Conventional Commits and existing PR validation gates. Follow the local [contribution guide](../../CONTRIBUTING.md) and issue templates.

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

Issue titles use `type: description` without a module scope, as described in [CONTRIBUTING.md](../../CONTRIBUTING.md) and the issue templates.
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
