# Releasing sqlalchemy-cubrid

## Publisher naming and configuration migration

The package publisher is `.github/workflows/publish.yml`. Its
`publish-production` job uses the `production` GitHub Environment.
Release PR preparation uses `release-please.yml`, tests use `ci.yml`,
and documentation deployment uses `docs.yml` when present.
An optional test-index publisher uses job `publish-test` and environment
`test`; candidate artifact checks require no test-index publication.

Before merging the naming migration, configure `production` with the
existing publisher environment's deployment ref restrictions, protection
rules and applicable settings. Update the registry Trusted Publisher to
authorize this repository, `publish.yml` and `production`, and verify
the saved identity. Keep the previous configuration available until the
replacement is verified. After cutover, verify the normal release and
recovery route before retiring the obsolete configuration.

Merging a reviewed release PR is the only normal way to release `sqlalchemy-cubrid`.
Nobody pushes tags or runs a publish workflow by hand, and ordinary PR merges
never deploy. This procedure is kept identical (except for package names and
version files) with the sibling cubrid-lab repositories.

Key invariants:

- The version is single-sourced from `sqlalchemy_cubrid/__init__.py` (`__version__`).
- `RELEASE_CHANGELOG.md` contains generated Conventional Commit entries.
  `CHANGELOG.md` combines them with reviewed Upgrade notes and remains the
  publication source; historical sections are preserved byte for byte in normal
  releases (an explicitly reviewed retrospective cleanup is the sole exception).
- A release is decided from git facts on `main`, never from a PR title.
- The workflows never delete PyPI files, never move a tag and never create a
  version that was not merged through a release PR.
- A GitHub Release title is exactly its tag `vX.Y.Z`, drafts included. Release
  notes use the standard `###` sections. Both rules, and the handling of stale
  drafts, are in the "GitHub Release Policy" section of the [release guide](docs/agents/release.md#github-release-policy).

## Which state a version is in

A version number alone says nothing about publication: `main`'s `__version__`
and the manifest name the last **merged** release PR, the docs site is built
from `main` (development documentation), and a release PR proposes a version
without approving it. Decide the state of `X.Y.Z` from these facts, never from a
version comparison or a bot PR body:

| State | Facts | Example |
| --- | --- | --- |
| Candidate | An open release PR proposes `X.Y.Z`; no tag, no Release. | #910 proposes 1.11.2. |
| Merged, publication in progress or partial | The merged release PR is `autorelease: pending`; the `publish.yml` run at its merge SHA is running, failed or not proven (see [When preparation is blocked](#when-preparation-is-blocked)). PyPI may already serve some files. | — |
| Abandoned | The merged release PR has a recorded abandonment, no `autorelease: pending`/`tagged` label and no `vX.Y.Z` tag; `last-release-sha` names its merge (see [Baseline override lifecycle](#baseline-override-lifecycle)). `main` can still carry `X.Y.Z` as `__version__` until the replacement merges. | 1.11.1 (#838): `main` read 1.11.1 while the newest published release was 1.11.0. |
| Published and verified | Tag `vX.Y.Z` at the merge commit, a published non-draft GitHub Release, and a `publish.yml` run with `published and verified`; the PR is `autorelease: tagged`. | 1.11.0. |

When PyPI or the GitHub API cannot be read, the state is **unknown**, not
"absent" and not "the newest release": record it as unknown and check again.

## Release cadence

Aim to **review and publish one meaningful release about every two weeks**.
This is a planning target, not a scheduled deployment, mandatory version bump
or guaranteed release date. Skip a cycle without worthwhile changes, and delay
a candidate rather than bypassing tests, compatibility review or publication
checks.

Urgent security vulnerabilities, correctness defects or regressions may justify
an earlier reviewed PATCH/MINOR as appropriate. Before an expedited release,
confirm its exact contents and downstream impact on SQLAlchemy, Alembic and the
supported CUBRID drivers; do not accidentally ship unrelated unfinished
changes or break existing dependency/support contracts.

`release-please.yml` continues to **prepare/update** a candidate when
`main` changes. Preparing a PR never publishes it: maintainers control when
to review and **merge** the release PR, which triggers the existing guarded
publisher. No cron job, forced tag, bypass, new CI gate or workflow change is
needed. This cadence is **independent** of release dates and version numbers
in `pycubrid` and other sibling repositories; coordinate compatibility when
necessary, but do not require synchronized releases.

## Public API compatibility in 1.x

`sqlalchemy-cubrid` follows a **repository-local, proportionate** approach to
public API changes. Its SQLAlchemy dialect behavior, Core/ORM integration,
compiled SQL, parameter/value correctness, reflection, Alembic migration
semantics and supported-driver contract remain protected. The corresponding
SQLAlchemy compliance and CUBRID integration checks are not optional.

Public **dialect-specific convenience APIs** should normally remain
compatible, but an *individually justified* removal or incompatible change
may ship in a **1.x MINOR** instead of waiting for 2.0 when:

1. An issue identifies the exact public calls, real-world usage risk,
   alternatives and why keeping the deprecated behavior is not worthwhile.
   Being outside SQLAlchemy's standard API is not by itself approval.
2. The maintainer makes an explicit, reviewable decision, with clear
   **Upgrade notes and before/after migration examples** in the breaking
   MINOR. Include both keyword and positional call forms where applicable.
   The caller may have a `<2.0` dependency range; warn that such a range can
   select the breaking MINOR without intervention.
3. Prefer a warning in an earlier published version when practical. **No
   universal 28-day waiting period** or extra approval workflow applies.
   **A prior published, specific removal promise must not be silently
   contradicted.** If an API was already documented or warned as removable
   *only in a future MAJOR*, first publish a revised API-specific warning and
   migration notice before the removal release. The subsequent MINOR must
   independently pass final-head review and full release validation.
4. PATCH releases remain backward compatible. Urgent security or
   correctness fixes may be expedited but may not use PATCH to bypass this
   compatibility rule. Core SQLAlchemy and database correctness must not be
   reclassified as convenience functionality to justify a MINOR break.

For example, **#892** concerns ignored, already deprecated
`display_width` on `SMALLINT`/`BIGINT` and `values` on character types.
Removing them affects constructor calls, including positional
`SMALLINT(11)`/`BIGINT(20)`, but not emitted CUBRID DDL. The shipped warning
currently promises a future **MAJOR**. A reviewed plan may instead remove
them in a later **MINOR** *after* the revised notice is actually published.
The policy change alone does not rewrite that warning or authorize an
immediate removal on `main`.

The existing `release-please.yml` process remains in charge of candidate
generation. A reviewed, intentional breaking MINOR must be explicitly marked
and versioned through the existing Conventional Commit/`Release-As` procedure;
do not use a normal PATCH or bypass any review, tests or publish safeguards.
This policy does not depend on or govern the independent `pycubrid` repository.

## Release-note quality and publication block

In addition to headings, Markdown wrapping, author evidence and package
consistency, `make release-check VERSION=X.Y.Z` runs the strict reader-quality
gate from `scripts/check_release_note_quality.py` on the **candidate version
only**. The `lint` PR job checks release-please candidate heads before merge.
The guarded PyPI publisher also invokes `make release-check` without
`RELEASE_NOTES_ADVISORY`; a failure blocks tagging and publishing.

The preparation workflow uses `RELEASE_NOTES_ADVISORY=1` only to let the bot
compose and push a candidate that may still contain generated entries. An
advisory warning is **not** a passed release review. The maintainer freezes the
candidate using the existing `autorelease: review` procedure, curates the
generated entries in the canonical `CHANGELOG.md` and validates the final
head. Follow `docs/RELEASE_NOTES_STYLE.md` and retain contributor credits and
upgrade warnings. This editorial gate does not change version selection,
release cadence or the existing approval/publisher permissions.

## Normal flow

`release-please.yml` → reviewed release PR → squash merge → `publish.yml`.

The public release-note layout and `by @username` / first-contribution rules
are defined in [`docs/RELEASE_NOTES_STYLE.md`](docs/RELEASE_NOTES_STYLE.md).
`release-please.yml` decorates a temporary copy of generated entries with
verified PR-author credits before composing the candidate's `CHANGELOG.md`.
Unverified attribution is omitted. Maintain the original wrapped Markdown
links and paragraph boundaries; run the release-note format regression tests.
A retrospective cleanup is a separately reviewed, backed-up migration and
must not alter tag refs, publication state or release artifacts.

### 1. Prepare the release PR

On each push to `main`, or a manual dispatch from `main`, the SHA-pinned
upstream action (`googleapis/release-please-action` v5.0.0, commit
`45996ed1f6d02564a971a2fa1b5860e934307cf7`, bundled core 17.6.0) prepares a
Python release PR:

```bash
gh workflow run release-please.yml -R cubrid-lab/sqlalchemy-cubrid --ref main
```

The workflow is named **Prepare release**. It never creates
tags or GitHub Releases (`skip-github-release: true`). The offline migration
validation and the live evidence since the cutover are recorded in
[`docs/RELEASE_PLEASE_VALIDATION.md`](docs/RELEASE_PLEASE_VALIDATION.md). The former
`prepare-release.yml` entry point and its `prepare_release.py` script are removed.

Before proposing another release, the preparer reconciles merged
`autorelease: pending` PRs only when their manifest version, tag commit,
published non-draft GitHub Release and a successful `publish.yml` run at the
merge SHA all agree. That run must include successful publication and cookbook
verification jobs. It then transitions pending to `autorelease: tagged`.
Partial publication remains pending and blocks the next release, and turns
**Prepare release** red; see [When preparation is blocked](#when-preparation-is-blocked).
Recovery runs at another head SHA require a maintainer to verify the same facts and perform
the label transition manually; no release is repeated to clear labels.

The root manifest starts at `1.8.0`, bootstrapped from published `v1.8.0` commit
`78bcbc7dbd70d8f2c756b25d3c271977ace42aa5`. A top-level `last-release-sha`, when
present, is a temporary override for an abandoned version that has no tag (see
[Failure and recovery](#failure-and-recovery)). Tags retain `vX.Y.Z`, without a
component prefix. The Python strategy updates `sqlalchemy_cubrid/__init__.py`;
`pyproject.toml` continues to read its version dynamically.

`always-update: true` ensures curated-only main changes and failed composition
retries return a candidate for composition, even if generated notes are unchanged.
The action writes Conventional Commit entries to `RELEASE_CHANGELOG.md`.
`changelog-sections` in `release-please-config.json` maps commit types to the
standard headings: `feat` → Added, `fix` → Fixed, `perf` → Performance,
`docs` → Documentation, `deps`/`revert` → Changed; `ci` → CI, `test` → Tests and
`refactor`/`chore`/`build`/`style` → Changed are hidden, as before, so they still
create no candidate on their own and appear only with a breaking change.
`compose_release_changelog.py` uses the same unchanged main SHA's curated
`[Unreleased]` entries, merges the candidate's generated notes into the same
standard `###` headings in the standard order (curated entries first,
release-please's `⚠ BREAKING CHANGES` under Upgrade notes), and creates the
canonical dated header required by the existing publisher, so the candidate
passes `scripts/lint_changelog.py`. Generated issue references are written as
`, refs [#N](…)`: release-please 17.6.0 turns any `Refs #N` or `Closes #N`
trailer in a commit's final footer block into a reference and renders every
reference as `, closes [#N](…)`, which is false for `Refs`. `RELEASE_CHANGELOG.md`
keeps the raw generator output; `CHANGELOG.md`, the publication source, has the
rewritten form. A generated entry is dropped when a curated entry already cites
its squash-merge pull request number or one of its `refs` issue numbers (as a link
to this repository or a `(#N)` group) and credits every contributor the generated
entry credits, so each change is listed once (#1100). A bare `#N` mention in
curated prose does not count, and entries without such a reference are kept. Each
dropped entry is printed in the release-please workflow log so the reviewer can
check what was condensed. It preserves released history and one empty Unreleased
section. An unknown generated or curated heading fails closed.
Stale main runs fail before generation and before pushing composed notes. The
candidate must pass `make release-check VERSION=X.Y.Z`.

### 2. Review, freeze and validate the release PR

- Check the proposed version, manifest, package metadata, notes and generated
  change classification. Upstream Python defaults are: `fix` patch, `feat`
  minor, breaking changes major, `docs` and `perf` patch, and hidden `chore`,
  `ci`, `test` or `refactor` alone no PR.
  A reviewed Conventional Commit footer `Release-As: X.Y.Z` overrides the next
  version; review compatibility before merging it. Do not edit the manifest
  alone or assume generation constitutes release approval.
- Before editing the release branch, apply **`autorelease: review`** to its PR.
  Wait for any running preparation workflow to finish; then edit. This freezes
  regeneration before the upstream action and before the composed-note push.
  The generated date is copied from the candidate header, so composition is
  deterministic for identical inputs. Leave the freeze label through merge.
- Curated notes added to main's Unreleased section survive subsequent
  regeneration. Edits made only on the candidate branch require the freeze
  label. Removing that label permits upstream regeneration and may overwrite
  those branch-only edits; first move essential text to main if needed.
- Freeze only when the maintainer starts reviewing that candidate for release
  (see [Release cadence](#release-cadence)), not days ahead. A frozen candidate
  is not regenerated, so each later merge to `main` leaves its notes and
  final-head CI short of `main`. Between releases, keep it unfrozen and merge
  ordinary PRs normally; once the review starts, hold ordinary merges until the
  release PR merges or the review is dropped. An agent may regenerate, freeze,
  curate and validate a candidate, but merging the release PR, which publishes,
  is the maintainer's decision.
- The workflow uses `GITHUB_TOKEN`. When it creates or updates the release PR,
  GitHub does create `pull_request` runs for the new head, but as
  `github-actions[bot]` they start no jobs: they wait with conclusion
  `action_required` (approval required) or end `failure` with zero jobs
  (observed on #910's heads on 2026-10-14). Neither is CI of that head. After
  preparation completes, a maintainer starts real CI by approving the waiting
  runs in the Actions tab, by closing and reopening the PR, or by pushing a
  commit, and then verifies that the checks ran on the **final composed head**.
  No new PAT or contributor secret is required. Read the checks of the head
  before merging:

  | What the head shows | Meaning |
  | --- | --- |
  | No run for the head SHA | Missing: CI was never started for this head. |
  | `action_required`, or `failure` with zero jobs | Approval required / not run: not evidence. |
  | `queued` or `in_progress` | Running: wait. |
  | `failure`, `cancelled` or `timed_out` with jobs | Failed: fix or re-run. |
  | `success` on the current head SHA | Passed. A success on an older head (before the last regeneration or edit) is stale and does not count. |

  With the `gh` CLI the close/reopen is:

  ```bash
  gh api -X PATCH repos/cubrid-lab/sqlalchemy-cubrid/pulls/<N> -f state=closed
  gh api -X PATCH repos/cubrid-lab/sqlalchemy-cubrid/pulls/<N> -f state=open
  ```

- A candidate that is behind `main` or shows merge conflicts is stale, not
  broken: regenerate it instead of editing or rebasing the release branch.
  If it carries `autorelease: review`, first move any branch-only curated
  edits to main's Unreleased section through a normal PR, then remove the label
  (`gh api -X DELETE repos/cubrid-lab/sqlalchemy-cubrid/issues/<N>/labels/autorelease:%20review`).
  A correction to a generated entry (one derived from a commit message) cannot
  move to main: record it, and re-apply it on the branch after regeneration.
  Dispatch `release-please.yml` from `main` and wait until that **Prepare
  release** run has finished **successfully**: the upstream action force-pushes
  the rebuilt branch before notes are composed and checked, so a failed run can
  leave a branch that is current but uncomposed
  (`gh api 'repos/cubrid-lab/sqlalchemy-cubrid/actions/workflows/release-please.yml/runs?branch=main&per_page=1' --jq '.workflow_runs[0].conclusion'`).
  Then confirm
  `gh api repos/cubrid-lab/sqlalchemy-cubrid/compare/main...release-please--branches--main--components--sqlalchemy-cubrid --jq .behind_by`
  prints `0`, re-apply the freeze label
  (`echo '{"labels":["autorelease: review"]}' | gh api -X POST repos/cubrid-lab/sqlalchemy-cubrid/issues/<N>/labels --input -`;
  the JSON body also works with old `gh` releases that do not support `-f 'labels[]=…'`)
  and keep it through merge, re-apply any recorded correction, and start CI with
  the close/reopen above.
- The release PR body is release-please's raw notes. GitHub reads a
  `, closes [#N](…)` there as a closing keyword and would close issue N on
  merge, even when the commit only said `Refs #N`. Right after release-please
  updates the PR, the **Rewrite generated references in the release PR body**
  step runs the composer from `main` with `--pr-body` and rewrites those
  references to `, refs [#N](…)` (only on generated `* ` entry lines, only
  right after the commit link, never inside code blocks), with the job's
  existing `pull-requests: write` token. It runs before composition, so a
  failed composition does not leave the body unrewritten; an edit someone makes
  to the body while that step runs can be overwritten. Before merging, confirm
  that GitHub lists no closing issue the release must not close; normally the
  list is empty:
  `gh api graphql -f query='{repository(owner:"cubrid-lab",name:"sqlalchemy-cubrid"){pullRequest(number:<N>){closingIssuesReferences(first:50){nodes{number state}}}}}'`.
  Anything listed (for example a link added by hand in the Development
  sidebar) has to be handled before the merge.
- Run `make release-check VERSION=X.Y.Z` again after manual edits. Require
  all normal PR checks before squash-merging; the merged version change
  starts the existing guarded publisher, regardless of PR title.

### 3. Squash merge

Merge only the reviewed, fully validated release PR. Version selection is
release-please's proposal; maintainer approval remains the publication decision.
Before merging, the release maintainer records on the PR:

- the change classification and user impact (Upgrade notes for anything that
  changes behavior), checked against the composed `CHANGELOG.md` section, which
  is the publication source; not the generated PR body alone;
- the exact final head SHA that was reviewed, and that every required check
  passed **on that SHA** (see the table above);
- the completed review for release-sensitive paths.

A candidate that holds only documentation changes may wait for a useful
release; a documentation-only release is fine when it is justified (for
example a corrected install instruction). Never relabel or reword commits to
change the computed version, and keep the supported driver distinctions and
dependency bounds as the composed notes state them.

### 4. Automatic release (`publish.yml`)

Every push to `main` runs the cheap **detect** job
(`scripts/release_detect.py`). It is a release only when all of these hold at
the pushed commit:

1. `__version__` differs from the first parent,
2. the version is `MAJOR.MINOR.PATCH` and `CHANGELOG.md` has a dated
   `## [X.Y.Z] - YYYY-MM-DD` section,
3. tag `vX.Y.Z` does not exist, or already points at this commit (resume).

Otherwise the run ends with **"no release"** (an ordinary merge shows
`__version__ unchanged (…) compared with the first parent`). A version change
without a dated section, or with a tag at another commit, also ends as "no
release" and adds a warning annotation.

For a release, the jobs run in one workflow run, pinned to the merge commit SHA
and chained with explicit `needs:` (tags and Releases created with
`GITHUB_TOKEN` start no other workflow):

| Job | What it does |
| --- | --- |
| `consistency` | `make release-check VERSION=X.Y.Z` at the SHA: `__version__`, CHANGELOG lint and dated section, `build` + `twine check`. |
| `matrix` | The full Python × CUBRID matrix, the `make integration` lanes for both drivers, the Python 3.11/3.15 offline cells, the release-run copies of the `ci.yml` type check, `alembic-compat`, packaging smoke test and gating SQLAlchemy compliance lanes (#737), the version-differential and the Hypothesis fuzz pass (mutation testing is non-gating and is skipped on this call, #747; it runs on a manual dispatch of `integration-full.yml`): `integration-full.yml` called through `workflow_call` at the SHA. Its `full-matrix-result` job fails unless every required lane succeeds. |
| `build` | Builds the wheel and sdist **once**, `twine check`, wheel/sdist install smoke tests, extracts the release notes (the CHANGELOG section byte for byte plus one `**Full Changelog**` link to the previous CHANGELOG version; none for the first release or when the section already has a compare link), generates the SPDX SBOM and records SHA-256 hashes. Artifacts `release-dist` and `release-meta` are kept for 14 days. |
| `verify-candidate` | Calls the same pinned cookbook smoke test in **candidate mode** before anything is published: `mode: candidate`, `candidate_artifact: release-dist`, `candidate_hashes` = the `build` job's `sha256` output, `candidate_source_sha` = the release SHA, and `request_id: sqlalchemy-cubrid-rc-vX.Y.Z-<run id>` (no run attempt, so `gh run rerun --failed` replaces only the failed cells). The cookbook checks the artifact's file set and every SHA-256, installs only that wheel and runs the release smoke on it. It runs after every successful build, `resume` included; there is no skip. |
| `require-candidate` | Fails unless the call succeeded and its outputs report `status == success`, `evidence == candidate artifact`, `installed_version == requested_version == X.Y.Z` and `candidate_sha256` equal to the wheel's entry in the `build` job's `sha256` map. It also downloads the candidate report `release-candidate-verification-<request_id>` of this run (the download itself must succeed; a failed one does not stop the check, so every failed reason is listed) and requires it to name this package, `request_id`, version, run and calling repository, the artifact `release-dist`, the release commit as `source_sha`, exactly the `build` job's file map, and the same verified wheel and digest. Every value reaches the check through `env:` or the downloaded file, never through shell interpolation. It holds no permission. `publish-production` needs this job. |
| `publish-production` | In the `production` environment: checks `dist/` and `release-meta/` against the `build` job outputs `sha256` and `meta_sha256` (`scripts/verify_dist.py`: exact file set, every digest) and re-checks `SHA256SUMS`, creates the annotated tag `vX.Y.Z` at the SHA (or accepts one already there), creates a **draft** GitHub Release titled exactly `vX.Y.Z` with the notes and `sbom.spdx.json` (an existing Release found on resume must already carry that title, or the job fails closed; it is never renamed), uploads the same artifact to PyPI through `scripts/pypi_duplicate_guard.py` and Trusted Publishing (OIDC), then publishes the Release. |
| `verify-cookbook` | Calls the cookbook smoke test (`smoke-test.yml` of cubrid-cookbook-python) as a **reusable workflow** with `package=sqlalchemy-cubrid`, `version=X.Y.Z` and a `request_id`; its jobs run inside this release run. |
| `require-cookbook` | Fails unless the called workflow succeeded and its outputs report `status == success` with `installed_version == requested_version == X.Y.Z`. |
| `summary` | Always runs; one table with SHA, tag, version, artifact hashes, matrix result, candidate verification, PyPI and Release URLs, cookbook run and the final state. |

Only `publish` has write access (`contents: write` for the tag and Release,
`id-token: write` for PyPI); every other job reads (`require-candidate` and
`require-cookbook` hold no permission at all). `publish` runs only when
`consistency`, `matrix`, `build` and `require-candidate` all succeeded
in this run (`!cancelled()` plus each explicit result). It uploads the same
`release-dist` bytes this run's cookbook candidate call verified, never another
build's: the trust anchor is the `build` job's outputs, which no later job of
the run can change, not the artifacts.

#### Candidate verification (before publish)

`verify-candidate` uses the candidate mode of the cookbook's release
verification contract
([`docs/internal/rc-verification-design.md`, section 13](https://github.com/cubrid-lab/cubrid-cookbook-python/blob/main/docs/internal/rc-verification-design.md#13-implemented-cookbook-contract-c1-c2)):

```yaml
uses: cubrid-lab/cubrid-cookbook-python/.github/workflows/smoke-test.yml@<40-hex cookbook main commit> # main
with:
  package: sqlalchemy-cubrid
  version: X.Y.Z
  request_id: sqlalchemy-cubrid-rc-vX.Y.Z-<run id>
  mode: candidate
  candidate_artifact: release-dist
  candidate_hashes: <build job sha256 output>
  candidate_source_sha: <release SHA>
```

The jobs appear as `Cookbook candidate verification / …` in the release run
and upload `release-candidate-part-…` parts and the report
`release-candidate-verification-<request_id>`, so they never mix with the
post-publication report. The cookbook fails before any install on a missing
or extra file, a wrong digest, a wheel of another package or version, or a
corrupt wheel, and after installing when the wheel was replaced by another
copy. The other drivers come from PyPI, so a candidate that needs an
unpublished release of another cubrid-lab package fails here: release
dependent packages one after the other.

The candidate gate is never skipped once `build` succeeded, whatever the tag
state. Builds are not reproducible (the same commit gives a wheel with another
SHA-256), so a `resume` dispatch, which rebuilds, must verify its own bytes
before it can upload them. To finish a partial publish with the bytes that
were already verified, use `gh run rerun <run-id> --failed` of the **same**
run within the 14-day artifact retention: it keeps the earlier `build`,
`verify-candidate` and `require-candidate` results and the same `release-dist`
artifact, and only re-runs what failed. A `verify-only` dispatch builds
nothing and publishes nothing, so it has no candidate.

#### Cookbook verification

`verify-cookbook` (after `publish`, with `mode` unset) uses the release verification contract of
[cubrid-cookbook-python](https://github.com/cubrid-lab/cubrid-cookbook-python/blob/main/CONTRIBUTING.md)
("Calling the smoke test from a release workflow"):

```yaml
uses: cubrid-lab/cubrid-cookbook-python/.github/workflows/smoke-test.yml@<40-hex cookbook main commit> # main
with:
  package: sqlalchemy-cubrid
  version: X.Y.Z
  request_id: sqlalchemy-cubrid-vX.Y.Z-<run id>-<run attempt>
```

The cookbook jobs (`Cookbook release verification / Smoke Tests (CUBRID 11.2)`,
`… (CUBRID 11.4)`, `Cookbook release verification / Smoke Tests (CUBRID 11.4, Python 3.11)`
and `… / Release verification report`) run as jobs of the
release run with its own `GITHUB_TOKEN`: the calling job grants only
`contents: read`, and **no token, secret or polling** is involved. They install
exactly `sqlalchemy-cubrid==X.Y.Z` from PyPI (with a bounded retry for publication
delay, never a fallback to the latest release) and upload the report artifact
`release-verification-<request_id>` to the release run. The called workflow's
outputs `status`, `requested_version`, `installed_version` and `artifact` are
checked by `require-cookbook` and shown in the summary. A failed or cancelled
called workflow is a failed verification.

The verification now waits up to 10 minutes for PyPI to serve the exact version before installing, and reports what PyPI served if it times out.

The release verification report needs all three cells (CUBRID 11.2 / Python 3.12,
CUBRID 11.4 / Python 3.12 and CUBRID 11.4 / Python 3.11) to succeed; a missing or
failed cell fails the report and therefore the verification.

`verify-candidate` and `verify-cookbook` use the **same** pin; the release
workflow tests require one SHA for every `smoke-test.yml@` reference. The pin
is a full commit SHA of the cookbook's `main` branch. Dependabot
(`github-actions` ecosystem) updates it: the cookbook's version tags do not
contain the pinned commit, so Dependabot proposes the newest `main` commit.
To bump it by hand, replace the SHA with the current
`gh api repos/cubrid-lab/cubrid-cookbook-python/commits/main --jq .sha` and keep
the `# main` comment.

#### Final states in the summary

| Final state | Meaning |
| --- | --- |
| `no release: …` | Ordinary push; nothing ran after `detect`. |
| `failed before publish in <job> …` | `consistency`, `matrix`, `build` or `require-candidate` failed. No tag, no Release, no upload. |
| `publish failure; … may be partial` | Failed inside `publish`; see recovery below. |
| `published and verified` | Done. |
| `published; post-release verification failed` | On PyPI, but the called cookbook workflow failed or was cancelled, or its outputs do not report `status == success` with `installed_version == X.Y.Z`. |
| `dry run …` / `verification only …` | Recovery dispatch results (below). |

### 5. After publication

When the summary reports `published and verified` and reconciliation has moved
the PR to `autorelease: tagged`, the release maintainer:

1. Records completion on the release PR from existing evidence: the tag and
   its commit, the GitHub Release, the publisher run URL and its final state,
   and the cookbook verification report. No new run is needed to record it.
2. Reviews the support and installation statements the release changed
   (README Requirements and Installation, `docs/SUPPORT_MATRIX.md`, the tested
   versions stated in the Quick Start), and updates them through a normal PR
   only where the release changed them. Keep each statement's date and
   evidence; an older dated record stays as it is rather than being rewritten
   with untested numbers. A PyPI or API lookup that fails is "unknown", never
   proof that a version is missing or newest. Ordinary documentation builds
   never contact PyPI.
3. If a `last-release-sha` override is configured, follows
   [Baseline override lifecycle](#baseline-override-lifecycle): the next
   **Prepare release** run reports it obsolete and stops until it is removed.

To correct the description of an already published Release, follow the
review-gated [historical Release body repair](docs/HISTORICAL_RELEASE_BODY_REPAIRS.md).

## Failure and recovery

| Situation | What happened | What to do |
| --- | --- | --- |
| `detect` says "no release" on a release merge | Version unchanged, CHANGELOG section not dated, or the tag exists at another commit (see the warning). | `detect` only releases the commit that changes `__version__`, so a follow-up PR that only fixes the CHANGELOG cannot release `X.Y.Z`. Fix the cause through a normal PR, then prepare `X.Y.(Z+1)` and fold the `## [X.Y.Z]` entries into its section (if the tag is at another commit, that version is taken anyway). |
| `consistency`, `matrix` or `build` failed | Nothing published; no tag, no Release. | Transient (flaky lane, runner error): `gh run rerun <run-id> --failed`. Real defect at that commit: `X.Y.Z` stays unpublished. Fix it in a normal PR (no version change, so no release), unblock preparation (see "A merged `X.Y.Z` is abandoned" below), then prepare `X.Y.(Z+1)`; in that release PR fold the unpublished `## [X.Y.Z]` entries into the new section. A skipped version number on PyPI is harmless. |
| A merged `X.Y.Z` is abandoned (it will not be published) | The merged release PR stays `autorelease: pending`, so reconciliation reports it as blocked (or release-please aborts while it is still in progress) and no newer candidate can be prepared. | Record on the release PR why `X.Y.Z` is abandoned, then remove `autorelease: pending` from it. Do **not** add `autorelease: tagged`: nothing was published. Merge the fix. Then set the base, because `X.Y.Z` has no tag: release-please cannot find it as a release, falls back to `bootstrap-sha` and lists every commit since then again, including `feat` commits that already shipped (abandoned 1.11.1 first produced a 1.12.0 candidate, #910). Through a normal PR, set the top-level `last-release-sha` in `release-please-config.json` to the full 40-character `X.Y.Z` merge SHA; release-please 17.6.0 stops collecting commits at exactly that SHA, with or without a tag. Use the `X.Y.Z` merge, not the last published tag: the composed `## [X.Y.Z]` section already lists every releasable commit up to that merge, so an earlier base would list them twice. Then dispatch **Prepare release**. The next version is computed from the commits after the `X.Y.Z` merge (normally `X.Y.(Z+1)`; a `feat` gives `X.(Y+1).0`, and hidden types alone open no candidate). In that release PR fold the unpublished `## [X.Y.Z]` entries into the new section; the composer does not do this, so apply `autorelease: review` first and edit the branch as in [Review, freeze and validate the release PR](#2-review-freeze-and-validate-the-release-pr). After the next release is published and verified, **Prepare release** reports the override obsolete and stops; remove `last-release-sha` through a normal PR (see [Baseline override lifecycle](#baseline-override-lifecycle)). The newer release commit is reached first, so the override is already inert by then; removing it keeps a later recovery from starting from a stale base. |
| `verify-candidate` or `require-candidate` failed | Nothing published; no tag, no Release. The cookbook rejected the built wheel, or the call failed, was cancelled or reported other bytes. | Read the candidate report artifact (`release-candidate-verification-<request_id>`). Infrastructure flake (runner, Docker, CUBRID start): `gh run rerun <run-id> --failed`; `build` is not re-run, so the same artifact and digests are verified again under the same `request_id`. A driver defect: as for a real defect above, abandon `X.Y.Z` and release the fix as the next version. A cookbook defect: fix the cookbook, bump the pin through a PR, then abandon `X.Y.Z` and release the next version (an untagged `resume` of `X.Y.Z` is not supported yet). |
| `publish` failed (tag/Release/PyPI error, partial upload) | The tag and a draft Release may exist; PyPI may hold some files. | `gh run rerun <run-id> --failed` of the **same** run. It reuses the verified artifact, accepts the tag at the same SHA, reuses the draft Release, and the duplicate guard drops files PyPI already serves byte for byte. |
| `publish` fails with `the title must be exactly 'vX.Y.Z'` | The existing Release for the tag (draft or published) has another title. | Fix only the title by hand, keeping notes, assets, published and prerelease state; for a draft, resend `tag_name` (`gh api -X PATCH repos/cubrid-lab/sqlalchemy-cubrid/releases/<id> -f name=vX.Y.Z -f tag_name=vX.Y.Z`). Then rerun. Never delete or recreate the Release or the tag. |
| release-please preparation fails with `unsupported generated section` | The composer met a generated heading outside the standard list, for example from a breaking commit of a type that `changelog-sections` does not map (`foo!:`). | Add the commit type to `changelog-sections` in `release-please-config.json` with a standard section (hidden if it should not create a release by itself) through a reviewed PR, then regenerate. |
| Same version rebuilt (new run instead of rerun) | The rebuild's bytes differ from files already on PyPI. | The guard fails on the hash mismatch, by design. Use `rerun --failed` within the 14-day artifact retention; otherwise treat it as a broken release. |
| `verify-cookbook` or `require-cookbook` failed | **Published**; the cookbook verification failed, was cancelled or did not start. | Fix the cause. If the cookbook call itself (`verify-cookbook`) failed or was cancelled, `gh run rerun <run-id> --failed` re-runs it with a new `request_id` (a new run attempt). If the call succeeded but `require-cookbook` rejected its outputs, `--failed` only re-runs that gate against the same outputs; in that case, or if the call never started, use the `verify-only` dispatch below, which requests a new cookbook run. Never republish. |
| Broken release on PyPI | Versions are immutable. | Yank it on PyPI (project settings → Releases → Yank) and release `X.Y.(Z+1)` through a new release PR. Never delete a version or move a tag. |

The duplicate guard (`scripts/pypi_duplicate_guard.py`) reads
`https://pypi.org/pypi/sqlalchemy-cubrid/X.Y.Z/json` and compares each file in the
verified `dist/` with the file PyPI serves under the same name: not on PyPI
(HTTP 404) → uploaded; same SHA-256 → skipped; different SHA-256, a PyPI file
the build did not produce, or PyPI unreachable → the job fails and nothing is
uploaded. Only an explicit "every file already on PyPI" skips the upload step.
If PyPI's JSON API lags right after an upload and does not list a file yet,
that file goes to the upload step, which is still safe: PyPI answers a
byte-identical re-upload of an existing filename with success and rejects
different bytes with `400 File already exists`. Before treating that rejection
as a broken release, re-query `https://pypi.org/pypi/sqlalchemy-cubrid/X.Y.Z/json` and
compare the published SHA-256 with the run's `SHA256SUMS` (artifact
`release-meta`): a match means the file is fine and `gh run rerun --failed`
completes the release; a mismatch is a broken release.

### When preparation is blocked

While a merged release PR stays `autorelease: pending`, upstream release-please
only logs "There are untagged, merged release PRs outstanding - aborting" and
opens no new release PR. To keep that from passing silently,
`reconcile_release_labels.py` (the **Reconcile completed external releases** step
of **Prepare release**, which runs before release-please) classifies every
pending PR it could not mark tagged, using the `publish.yml` runs at the
merge SHA:

| State | When | Prepare release run |
| --- | --- | --- |
| In progress | Any publisher run at that SHA is queued, waiting or in progress (including a re-run of an older run), or the merge is under 2 hours old (`PUBLISHER_START_GRACE`) and no run exists yet. | `::notice::`, stays green. Dispatch preparation again after the publisher succeeds. |
| Blocked | All runs are completed and the newest concluded with anything other than `success`; it succeeded but the publication proof is missing; no run exists 2 hours or more after the merge; or the run state cannot be read. | `::error::` and a step-summary section with the PR number, merge SHA, run URL, conclusion and recovery; the run fails, so release-please is skipped (it would abort anyway). |

The error includes the `rerun-failed-jobs` command only for `failure`,
`cancelled` and `timed_out`; other conclusions (for example `action_required`)
need a look at the run first. For "succeeded but not proven", the proof read
itself may have failed transiently: if the run summary shows a complete
publication, re-run Prepare release. Every error ends with "If recovery ran as
a dispatch at another SHA, label the PR manually per RELEASING.md."

A red Prepare release run with "Release preparation is blocked" therefore
means: a release was merged, and its publication is not proven. To recover:

1. Open the run URL from the message and find the failed job; fix the cause
   (for example a cookbook or PyPI CDN lag).
2. For a failed, cancelled or timed-out run, re-run its failed jobs with
   `gh api -X POST repos/cubrid-lab/sqlalchemy-cubrid/actions/runs/<id>/rerun-failed-jobs`
   (the same as `gh run rerun <id> --failed`), or follow the matching row in
   [Failure and recovery](#failure-and-recovery) (`verify-only` dispatch,
   or abandoning `X.Y.Z` and preparing `X.Y.(Z+1)` for a real defect).
3. When the publisher run at the merge SHA is green, dispatch **Prepare
   release** again. Reconciliation marks the PR tagged and release-please opens
   the next candidate. If you abandoned `X.Y.Z` instead, skip this step: there
   is no green run to wait for and the PR must not be tagged; follow the
   abandoned-release row (remove `autorelease: pending`, merge the fix, set
   `last-release-sha` to the abandoned merge SHA, then dispatch).

If no publisher run exists, check whether the push started `publish.yml`
and what `detect` decided. If recovery ran as a dispatch at another SHA
(`resume` or `verify-only` from the current `main` head), the run at the merge
SHA stays failed and the PR stays blocked: after verifying the release summary,
exact tag SHA, artifact hashes and cookbook success, label it manually (add
`autorelease: tagged`, then remove `autorelease: pending`).
The script never relabels a blocked PR, reruns or dispatches anything;
never clear `autorelease: pending` just to turn the run green; the only
exception is a deliberately abandoned version (see the recovery table above). The 1.10.0
release (PR #704) is the reference case: its publisher run
[37871732934](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/runs/37871732934)
failed in cookbook verification after PyPI publication on attempt 1, and
preparation stayed silently green until its failed jobs were re-run.

### Baseline override lifecycle

The same reconciliation step checks a top-level `last-release-sha` in
`release-please-config.json` on every **Prepare release** run (#945). Nothing is
edited: the step never changes the configuration, a tag or a label.

| State | When | Prepare release run |
| --- | --- | --- |
| None | No `last-release-sha` is configured. | Nothing reported. |
| Active | The SHA is a full 40-character commit on `main` and the squash merge of a release PR (`release-please--branches--main…`) with neither `autorelease: pending` nor `autorelease: tagged`, a recorded abandonment (a comment by a person containing "abandon", as on #838; up to 1000 comments are read, more is unresolved), and no `vX.Y.Z` tag for the version in its manifest. No later release containing it is proven yet; a merged replacement that is still publishing or only partly published stays active. | `::notice::` naming the abandoned version and release PR; preparation continues. |
| Obsolete | A later published GitHub Release whose tag commit contains the SHA passes the same publication proof as the pending transition (published Release, tag at the merge commit, successful `publish.yml` with publication and cookbook verification), or, after a recovery dispatch at another SHA, its release PR merged at the tag commit carries the `autorelease: tagged` label a maintainer set after verifying the release. | `::error::`, the run fails before release-please. |
| Blocked | The SHA is malformed, not on `main`, not a release merge, still `autorelease: pending`, already published or tagged, has no recorded abandonment, or any of these facts cannot be read (an API error is "unresolved", never "absent"). | `::error::`, the run fails before release-please. |

The release maintainer who set the override owns its removal. When the run
reports **obsolete**, open a normal PR that only deletes `last-release-sha` from
`release-please-config.json`, link the abandoned release PR and the verified
replacement's publisher run in its body, and dispatch **Prepare release** after
it merges. The newer release is found first, so removing the override does not
change which commits the next candidate lists. Leaving it in place does: if a
later version is abandoned too, a stale override silently lists commits that
already shipped (#945 records the pinned-core sequence), which is why preparation
stops until it is removed. A new abandonment needs a new override at its own
merge SHA, set by the same procedure as the abandoned-release row above.

### Recovery dispatch (the only manual entry point)

`publish.yml` has one `workflow_dispatch` with an `action` input. It never
creates a new version, never moves a tag and never deletes anything.

| `action` | Allowed when | Runs |
| --- | --- | --- |
| `resume` | Dispatched from `main`; tag `vX.Y.Z` exists; its commit is on `main`; `__version__` and a dated CHANGELOG section at that commit equal `X.Y.Z`. | consistency → matrix → build → publish-production → verify at the tag commit (the rebuilt wheel goes through the candidate gate like any other build; the Hypothesis fuzz pass runs only when the tag commit is `main`'s head, because its shared workflow checks out the dispatched commit). For an interrupted release whose run can no longer be rerun (for example the artifacts expired before anything reached PyPI). A rebuilt file that differs from one already on PyPI fails the guard. |
| `verify-only` | Same conditions as `resume`. | Only `verify-cookbook`, `require-cookbook` and `summary` for the already-published version, through the same reusable cookbook workflow. |
| `dry-run` | Any branch; `X.Y.Z` must equal `__version__` at the dispatched commit and have a dated CHANGELOG section. | consistency → matrix → build → verify-candidate → require-candidate, **no** tag, Release or upload (`publish-production` needs `detect`'s `publish == true`, which a dry run never sets, and the `production` environment allows only `main`). The cookbook verifies the wheel this run built; the post-publication `verify-cookbook` does not run. |

```bash
gh workflow run publish.yml -R cubrid-lab/sqlalchemy-cubrid -f action=resume -f version=X.Y.Z
gh workflow run publish.yml -R cubrid-lab/sqlalchemy-cubrid -f action=verify-only -f version=X.Y.Z
gh workflow run publish.yml -R cubrid-lab/sqlalchemy-cubrid --ref <branch> -f action=dry-run -f version=X.Y.Z
```

### Dry-run evidence

Before dispatching, audit `gh run list -R cubrid-lab/sqlalchemy-cubrid --workflow=publish.yml`
for an existing `dry-run`/`resume`/`verify-only` run at the current
`publish.yml` revision (including `scripts/release_detect.py`,
`scripts/release_summary.py` and the other scripts the jobs check out from
the workflow's own commit): a run against an older revision of those scripts
does not cover code paths changed since. An ordinary push whose `detect`
finds "no release" proves detection only, not the full dry-run path below.

Last full dry run: [run 38156819662](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/runs/38156819662),
dispatched on 2026-10-11 as `-f action=dry-run -f version=1.10.0` from the
#814 branch at commit
[`2f1083d`](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2f1083daeaadc67a92d54382ad126c21ffb5af94).
`publish.yml`, `integration-full.yml`, `scripts/` and the `Makefile` at
that commit are identical to `main` after #814 was merged, so the run covers
the current candidate gate. Job conclusions: `detect`, `consistency`, the full
compatibility matrix (`Full compatibility matrix result`), `build`, all four
`Cookbook candidate verification` jobs and `Require a verified candidate`
succeeded; the non-gating mutation lane was skipped as designed;
`Tag, GitHub Release and PyPI`, `Cookbook release verification` and
`Require a verified release` were **skipped**. The summary's final state was
`dry run passed; nothing published; candidate verification success`. The
build artifact SHA-256 (uploaded only as the 14-day `release-dist` run
artifact, never to PyPI):

```
6d5b1ed69c091ade603c73804bbb4dddc7c803fcd4c7a6e8bb0b5195023c9d88  sqlalchemy_cubrid-1.10.0-py3-none-any.whl
3d153603c548576c2a6f9c87a2030efa4482ed8da24d230d2e5adc0206710a17  sqlalchemy_cubrid-1.10.0.tar.gz
```

What a dry run proves: the `build` job's smoke tests install the freshly built
wheel and sdist into clean virtual environments and check their imports,
metadata, entry points and the `py.typed` marker, and `verify-candidate` runs
the cookbook smoke test on that same freshly built wheel. It does not run the
post-publication `verify-cookbook`, which installs the published version from
PyPI and therefore only says something about a real release. A dry run never
reaches `publish`, so the `scripts/verify_dist.py` steps first run on a real
release; they run before the tag step, so a failure there leaves nothing
tagged or uploaded.

Earlier dry runs are kept as history; they ran before the candidate gate
(#812, #814) and do not cover it.
[Run 36862681247](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/runs/36862681247)
(`-f version=1.8.0` from `main` at
[`ae80955`](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ae80955999da710bb9f62e68dd2394b7daeb5383))
passed with `publish` skipped and final state `dry run passed; nothing
published; cookbook verification success`; its `verify-cookbook` installed the
already-published `sqlalchemy-cubrid==1.8.0` from PyPI, not the wheel the run
built (SHA-256 `ed8fd12ef6b8b1f4d2ad833eeca2d794bb29b6cb7a3232fd1669bbcdeb1fe74c`
for the wheel and `09c065db710ab93720e65d329b6c38efa8a7b01977b9ae25d89ce1279632c9be`
for the sdist). [Run 36721019106](https://github.com/cubrid-lab/sqlalchemy-cubrid/actions/runs/36721019106)
at `5f1e07e` predates the #606 change to `scripts/release_summary.py`.

## Repository settings this relies on

- Squash merge only; the PR title becomes the commit title.
- Settings → Actions → General: "Allow GitHub Actions to create and approve
  pull requests" (for `release-please.yml`).
- Environment `production`: deployment branches limited to `main`; PyPI Trusted
  Publisher for `cubrid-lab/sqlalchemy-cubrid`, workflow `publish.yml`, environment
  `production` (<https://pypi.org/manage/project/sqlalchemy-cubrid/settings/publishing/>).
  The workflow filename is part of the publisher identity: renaming the file
  without changing the PyPI registration makes the upload fail with
  `invalid-publisher`, after the tag and the draft Release were created.
- No secret for the cookbook verification: the smoke test runs as a reusable
  workflow inside the release run.
- No tag protection rule that blocks `github-actions[bot]` from creating
  `v*` tags.

## Routine CI selection

The [CI execution policy](docs/CI_POLICY.md) reduces routine execution frequency
and representative matrix cells. This CI-only maintenance changes no runtime API,
supported-version declaration or release publisher; it does not require a MINOR
version by itself. Candidate releases still invoke the full compatibility workflow
at their immutable SHA before publication.
