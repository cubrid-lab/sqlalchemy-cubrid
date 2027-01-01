# Release guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: release pull requests, versions, tags, GitHub Releases and release notes.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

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
Authoritative policy: [`RELEASING.md`](../../RELEASING.md#public-api-compatibility-in-1x).

**Cadence:** review meaningful release candidates approximately every two
weeks; skip empty cycles. Security/correctness emergencies may ship earlier
only with normal review and validation. The schedule governs **merging a
reviewed release PR**, not Release Please candidate generation or automatic
publishing on a timer. Do not rush an unverified candidate or couple
sqlalchemy-cubrid releases to pycubrid version/date changes. Keep all
SQLAlchemy/Alembic compatibility, CI and publication checks intact.
See [`RELEASING.md`](../../RELEASING.md#release-cadence) for the operating rule.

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
[`RELEASING.md`](../../RELEASING.md).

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
- Release notes follow [the release notes style](../RELEASE_NOTES_STYLE.md):
  concise user-impact summaries, verified PR-author credits as `by @username`,
  and `(first contribution 🎉)` only when earlier merged PR history verifies it.
  No separate Contributors heading is used.
- Never rewrite historical notes by default or regenerate them from current
  code. A one-time, explicitly reviewed retrospective cleanup can cover every
  published release only after preserving original bodies and checking each
  version's diff and author evidence. Keep `CHANGELOG.md` canonical and synchronize
  published Release bodies after the reviewed source changes merge. Never invent
  PR/commit references or change tags, dates, assets or publish state.
