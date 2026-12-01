# Correcting historical sqlalchemy-cubrid GitHub Release descriptions

This is a **review-gated manual body-only procedure** for an already published
stable GitHub Release. It neither creates/releases a version nor updates PyPI.
It is not the normal release-please publisher and does not edit a tag, title,
publication date, draft/prerelease status, or attached asset.

## Read-only inspection

1. Verify the requested tag's **actual tagged code** and relevant merged
   pull requests/commits. Validate all feature, security, upgrade, migration,
   support, attribution and first-contribution claims in the edited notes.
2. Finish the version-scoped canonical `CHANGELOG.md` PR with final-head CI
   and a **genuinely independent review**; record its approved commit SHA.
3. Use a clean checkout at that exact reviewed `main` SHA and authenticate
   the GitHub CLI with access to read the existing Release.
4. From repository root, run:

   ```sh
   python scripts/reconcile_historical_release_bodies.py --tag v1.12.4
   ```

   This displays the current public/canonical SHA-256 digests and a unified
   diff. Review Release identity, original body, assets and hashes. Make a
   copy of the public Release JSON from the GitHub API before authorizing.

## Separately approved body-only write

An authorized maintainer must establish a **documented exclusive editing
window** (no other GitHub UI/API/Actions editor of that Release) and an
independently approved body-only publication before running the following.
GitHub's Release PATCH does *not* offer atomic compare-and-swap: the
`--exclusive-edit-window` flag is an operational attestation, not a lock.

```sh
python scripts/reconcile_historical_release_bodies.py \
  --tag v1.12.4 --apply --approved-body-only --exclusive-edit-window \
  --source-sha <approved-40-character-main-SHA> \
  --expected-release-id <confirmed-existing-release-id> \
  --expected-remote-sha256 <dry-run-public-body-sha256> \
  --expected-canonical-sha256 <reviewed-extraction-sha256> \
  --backup-dir <secure-durable-backup-directory>
```

The tool refuses an unexpected source HEAD, dirty checkout, absent Release,
wrong tag or release ID, draft/prerelease, missing approval/digests/backup,
unexpected canonical content or a drifting public body/metadata/assets.
Before any PATCH it writes and fsyncs the original JSON backup without
overwriting an existing file and GETs the public Release again. The PATCH
changes **only the body**. GitHub documents `make_latest` as defaulting to
true on update, so when the target is not the current Latest release the PATCH
also sends `make_latest: "false"`. A final GET verifies the new body and all
unchanged identity and asset fields, and a separate read verifies that the
Latest release is the same as before the write.

The approved SHA must be contained in the local `origin/main`, so run
`git fetch origin` before applying.

Stop and investigate upon any failure. Do not retry blindly after partial
write or a failed post-write check. This script does not independently prove
content truth or identity attribution.

**A source PR merge is not a public Release update.** Close version-specific
tracking only after guarded publication and remote readback verification.
