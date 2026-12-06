# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project normally follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html),
with a narrowly scoped, explicit **repository-local exception**: after a
maintainer decision, documented migration guidance and any revised published
notice previously promised to users, dialect-specific convenience APIs may
change incompatibly in a 1.x MINOR. Unlike strict SemVer, this exception can
break callers using those extensions; see
[the 1.x API policy](RELEASING.md#public-api-compatibility-in-1x).
Core SQLAlchemy/database semantics and PATCH compatibility remain protected.

## [Unreleased]

## [1.12.5] - 2026-12-06

### Upgrade notes

- **SQLAlchemy 2.0.53 or later required** — the dependency floor rises from `sqlalchemy>=2.0` to `sqlalchemy>=2.0.53` (still `<2.2`), the oldest release CI tests, because some earlier 2.0 releases cannot import the dialect; projects pinned to SQLAlchemy 2.0.0–2.0.52 must upgrade ([#1428](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1428), [#1434](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1434)) by @yeongseon.

### Changed

- **Async sample connection URL** — `samples/async_basic.py` reads its database URL from `CUBRID_SAMPLE_URL` and falls back to the local quickstart lab, so another database no longer requires editing the file ([#1403](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1403), [#1409](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1409)) by @yeongseon.

### Removed

- **Unused dialect attributes** — `CubridDialect` no longer defines `supports_twophase_commit` and `supports_native_lateral`, which SQLAlchemy 2.0 and 2.1 never read; unreachable compatibility branches and repeated inherited settings were removed too, with no change to compiled SQL or driver behavior ([#1427](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1427), [#1433](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1433)) by @yeongseon.

### Fixed

- **Test results reporter** — rejects invalid `--threshold` values before writing `summary.json` and writes strict JSON ([#1440](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1440)).
- **Async sample** — `samples/async_basic.py` now disposes its async engine in a `finally`, so an error while connecting, inserting or cleaning up no longer skips `engine.dispose()` ([#1381](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1381), [#1387](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1387)) by @Dio77799 (first contribution 🎉).
- **Basic engine sample** — importing `samples/create_engine.py` no longer opens a database connection; the query runs in `main()` and `engine.dispose()` runs in a `finally` even when the query fails ([#1380](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1380), [#1388](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1388)) by @Dio77799.

* **compiler:** pass CubridIdentifierPreparer arguments to SQLAlchemy by keyword ([#1431](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1431)) ([303b812](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/303b8126ea0cb5f5984ea40f73252b922be14ef4)), refs [#1425](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1425) by @yeongseon
* continue reporting driver versions when disposal fails ([#1470](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1470)) ([f32e0c6](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f32e0c681f6bf814391fad707ca5c0444cc3005e)) by @henrivalle (first contribution 🎉)
* keep release note fences open until a matching delimiter ([#1469](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1469)) ([dab97f0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/dab97f02234e9261f71986aa89614690255785b3)) by @henrivalle
* keep the full changelog link when a change entry has an unrelated compare url ([#1481](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1481)) ([eedc61a](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/eedc61a3ef641fdd90454e4ee25e56ec7f556bb7)) by @qiaobochi040726-source (first contribution 🎉)
* reject invalid readiness timeout and retry interval values ([#1464](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1464)) ([d64aad7](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/d64aad7f3b0b33850b25b6a6c2a7174841176821)), refs [#1463](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1463) by @Dio77799
* **samples:** use the disposable quickstart database in starter samples ([#1489](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1489)) ([a8b3dc2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a8b3dc2ed6e9ac836bc65581ef958fcc9b2a0a68)) by @goktugekin (first contribution 🎉)
* **scripts:** reject invalid coverage line-rate values in test summaries ([#1438](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1438)) ([977cd92](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/977cd9286e393795c5a27474a9d1be938f4adcc4)) by @Hoaiduc195 (first contribution 🎉)
* **scripts:** validate async integration URL databases ([#1483](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1483)) ([1276047](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/12760470da83c44896456508f9dbf36dbdd4ae89)) by @Kareenashinde15
* **scripts:** validate the coverage reporting threshold ([#1462](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1462)) ([29fa66f](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/29fa66f802b3d98c41c6c23b76706b54fa733c1a)), refs [#1440](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1440) by @Riyanshverma (first contribution 🎉)
* use singular grammar for one compiler benchmark iteration ([#1466](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1466)) ([5171ebc](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/5171ebc73d7e3b43af7f628aecc2e3871819b18c)) by @mamtha18 (first contribution 🎉)

### Performance

- **Reflection reuses table DDL** — one SQLAlchemy Inspector now reads `SHOW CREATE TABLE` once per table for column defaults, foreign keys and the unique-constraint fallback; `Inspector.clear_cache()` refreshes it ([#1396](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1396), [#1400](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1400)) by @imshah-id (first contribution 🎉).

### Documentation

- **Lesson screenshots** — Lesson 2 (first query) and Lesson 4 (rollback) of the Start here course each show a terminal screenshot of the real script output, in English and Korean; the text outputs are unchanged ([#1397](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1397), [#1419](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1419)) by @yeongseon.
- **Package docstring** — the `sqlalchemy_cubrid` module docstring now calls the `cubrid+cubriddb://` C-extension driver supported instead of legacy, matching docs/DRIVER_COMPAT.md ([#1383](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1383), [#1399](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1399)) by @RiccardoBifulco.
- **`trace_query` examples use the recommended driver** — the `sqlalchemy_cubrid/trace.py` docstring examples now connect with `cubrid+pycubrid://` to a disposable local lab database and ask readers to supply their own connection values ([#1377](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1377), [#1379](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1379)) by @RiccardoBifulco (first contribution 🎉).
- **Contributor setup** — CONTRIBUTING.md adds a Windows PowerShell setup path, not yet verified on Windows ([#1364](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1364), [#1376](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1376)) by @ebanatrm100 (first contribution 🎉). The manual setup in docs/DEVELOPMENT.md now installs the `[pycubrid]` extra for live tests and keeps a driver-free option for offline work ([#1384](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1384), [#1394](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1394)) by @Kareenashinde15 (first contribution 🎉).
- **Improvement ideas** — a new issue form invites improvement ideas, and CONTRIBUTING.md explains how problem reporters are credited ([#1398](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1398)) by @yeongseon.
- **Async example warning** — the `samples/async_basic.py` docstring now warns that the example drops and recreates `async_sample_users`, so it should run only against a disposable database ([#1371](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1371), [#1404](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1404)) by @Hanshal-aether (first contribution 🎉).
- **Commit type and release version** — CONTRIBUTING.md explains that `feat` asks for a MINOR release and `fix`, `perf` and `docs` for a PATCH, and that changes confined to `samples/` or contributor tooling do not use `feat` ([#1415](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1415)) by @yeongseon.
- **DML example SQL** — docs/DML_EXTENSIONS.md notes that its SQL examples show values inline for readability, while SQLAlchemy sends them as bound parameters ([#1370](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1370), [#1416](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1416)) by @Kareenashinde15.

* add driver-version troubleshooting entries ([#1460](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1460)) ([68f9941](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/68f9941fe7240a71639acf4efe739105ab05e6bf)), refs [#1449](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1449) by @erdellll
* add MCP server to first contribution list ([#1424](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1424)) ([f978c85](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f978c8566d50f412243ac2c36c98d30c8a7228a3)) by @Kareenashinde15
* add standalone REPLACE INTO sample ([#1490](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1490)) ([67c7497](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/67c74978d81a31ec35aa55850d0e31828cb08ba3)) by @Kareenashinde15
* align published v1.12.4 source notes with component style ([#1473](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1473)) ([1866b4a](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1866b4a8de1abb8f60675b7570bcc369d9394271)) by @yeongseon
* **changelog:** curate the unreleased contributor tooling and docs entries ([#1408](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1408)) ([ae732e2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ae732e253825cdae442250dd85ce874c8ec6e435)) by @yeongseon
* clarify historical compatibility, async, JSON and migration release notes ([#1476](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1476)) ([2eb7dad](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2eb7dad51144a8828d2aefee816514d4e957412e)) by @yeongseon
* condense nine early releases from the SQLAlchemy 2.0 port through pycubrid support ([#1475](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1475)) ([a13d7fd](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a13d7fd78961772534c04f8072bc863bd71b7d69)) by @yeongseon
* condense v1.3.0 release notes with component-focused changes ([#1474](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1474)) ([42302f0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/42302f0e34f1c742ecd80b48742c1eba4828e4f7)) by @yeongseon
* **connection:** recommend least-privilege database users ([#1441](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1441)) ([cb84996](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/cb849960ce4e127ced1cc19a07ff184ab1f00285)), refs [#1368](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1368) by @Kareenashinde15
* correct the multi-table UPDATE note in the feature support page ([#1432](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1432)) ([3ee6802](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/3ee6802bdeddf690d7788f1034c0ec0b1074239e)), refs [#1426](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1426) by @yeongseon
* link Known Limitations to existing workarounds ([#1461](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1461)) ([875eb8a](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/875eb8a69d475ddcd7509f418ca6643e662f8dcd)), refs [#1448](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1448) by @erdellll
* make async connection example runnable ([#1436](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1436)) ([01353e9](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/01353e9d458bdbdd86b740454ebda34c19257255)) by @aksharghatole
* not needed - the change is confined to a CI reporting helper and does not affect dialect behavior. ([f32e0c6](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f32e0c681f6bf814391fad707ca5c0444cc3005e)) by @henrivalle (first contribution 🎉)
* not needed - the release note checker keeps its existing CLI and release gates. ([dab97f0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/dab97f02234e9261f71986aa89614690255785b3)) by @henrivalle
* recognize 2026 open source award ([#1494](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1494)) ([d8c3e9d](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/d8c3e9d0d74d8b51b679b020c7a30621753f1f8d)) by @yeongseon
* repair historical release references, scope and contributor credits ([#1478](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1478)) ([1b819a5](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1b819a5137f7a2bcd5d38563a25ef14e86d0bcd7)) by @yeongseon
* restore dropped warnings and credits in four historical release notes ([#1492](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1492)) ([95ac71c](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/95ac71c17d1dc04ed3f4f90d2fe123176a831922)) by @yeongseon
* restore dropped warnings and credits in the 1.12.4 release notes ([#1493](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1493)) ([c099939](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/c09993957b5fdaf161484266e29195c35e07b56d)) by @yeongseon
* **review:** align approval and change-request outcomes ([2261a4e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2261a4eaeb4baf70a12f7f5d269e792dec3281fb)), refs [#1411](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1411) by @yeongseon
* synchronize Chinese README support and async guidance ([#1484](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1484)) ([9256a9f](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/9256a9f459f8e816cc4cba84ec819c782c54e250)), refs [#1444](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1444) by @ywxy12138
* update CUBRID ORM cookbook connection examples ([#1465](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1465)) ([523c006](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/523c0066fddc78e56293b90222ad6f6bf4ac786f)) by @Kareenashinde15
* use pycubrid driver in pooling example ([#1439](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1439)) ([a6f8da2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a6f8da23869e59cbf14ced20105257f221811854)) by @Kareenashinde15

### CI

- **Historical Release description repair** — a manual, dry-run-by-default script can correct the body of one published stable Release after explicit approval, keeping its metadata, assets and the Latest designation, and stops if the post-write check finds a change ([#1356](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1356), [#1477](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1477)) by @yeongseon.
- **Unused tooling removed** — the uncalled `scripts/prepare_release.py`, the weekly `maintenance.yml` lint and security run that repeated CI, `scripts/reflection_probe.py` and the agent-review bootstrap branch that could not run were removed, with their tests and path filters ([#1429](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1429), [#1435](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1435)) by @yeongseon.
- **Publisher workflow names** — PyPI releases are now published by `publish.yml`, job `publish-production`, in the GitHub environment `production`; the release tooling and recovery docs use the new names ([#1410](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1410), [#1412](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1412)) by @yeongseon.
- **Reflection comparison with several model bases** — `scripts/reflection_probe.py --compare` now stops with an explicit error when a module declares more than one `MetaData` registry, instead of silently comparing only the first ([#1382](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1382), [#1385](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1385)) by @bfs2021.
- **Benchmark scripts leave existing tables alone** — `scripts/profile_orm.py` and `scripts/bench_dialect_baseline.py` now stop with an error when their fixed table (`bench_users`, `bench_dialect_baseline`) already exists, and drop only a table they created, also after a failure ([#1401](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1401), [#1406](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1406), [#1402](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1402), [#1407](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1407)) by @Dio77799.

### Tests

- **Driver version report** — a new offline test checks that `scripts/report_driver_versions.py` probes both drivers with a configured database URL ([#1375](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1375), [#1393](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1393)) by @aka-khannaji (first contribution 🎉).
- **Async sample live run** — `samples/async_basic.py` now runs unmodified against the integration lab, with checks that its rows are real, its table is gone afterwards and a connection failure exits nonzero ([#1403](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1403), [#1414](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1414)) by @yeongseon.

## [1.12.4] - 2026-11-20

This release fixes query results, INSERT handling, and connection pooling with the PyPI CUBRIDdb 9.3 driver, and the `[cubrid]` and `[cubriddb]` extras are no longer deprecated. It includes the changes prepared for v1.12.3, which was never published.

### Upgrade notes

- **Types** — Remove the ignored `display_width` and `values` arguments from type declarations, for example `SMALLINT(11)` to `SMALLINT()`. Their `DeprecationWarning` now says a future 1.x minor release, not the next major release, may drop them; they are still accepted and the DDL is unchanged ([#892](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/892), [#1115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1115), [#1122](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1122)) by @yeongseon.

- **Packaging** — Building from source requires `setuptools>=77` ([#1113](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1113)) by @CloudCorpRecords.

### Changed

- **CUBRIDdb support** — Both CUBRIDdb driver lines are supported: the PyPI 9.3.0 release installed by the `[cubrid]` and `[cubriddb]` extras, which are no longer deprecated, and a build of cubrid-python v11.3.0.51. The 9.3.0 line is not verified on current Python versions; its known limitations are in `docs/DRIVER_COMPAT.md` ([#1298](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1298), [#1308](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1308), [#1309](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1309)) by @yeongseon.

- **Connection** — Import errors now list installation options, and the first-connect warning for CUBRIDdb older than 11.3 names its limitations: `bytes` values (LargeBinary and BLOB writes) cannot be bound, constraint violations raise `DatabaseError` instead of `IntegrityError`, and string parameters are rejected in recursive CTEs and `SET` values. The documented `message="CUBRIDdb .* is older"` warning filter still matches ([#1150](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1150), [#1307](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1307), [#1142](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1142)) by @yeongseon.

### Removed

- **Tooling** — Removed `make check-all`. Use `make check` instead ([#1313](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1313)) by @yeongseon.

- **Changelog target** — Removed `make changelog` and `cliff.toml`, which would overwrite the curated `CHANGELOG.md` with git-cliff output ([#1296](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1296)) by @sharmao07 (first contribution 🎉).

- **Repository files** — Removed `uv.lock`, `codecov.yml`, unused demo tooling and the one-time historical release sync scripts ([#1324](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1324), [#1339](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1339)) by @yeongseon.

- **Benchmarks** — Removed the dated benchmark results, `scripts/bench_artifact.py`, and the `--source-sha`, `--server-image-digest`, `--host-label` and `--comparable-group` options of `scripts/bench_dialect_baseline.py` ([#1349](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1349)) by @yeongseon.

### Fixed

- **Pagination** — With CUBRIDdb 9.3, offset queries returned the wrong rows without an error; they now return the requested rows. With CUBRIDdb older than 11.3, these queries cannot run through `executemany()` ([#1299](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1299), [#1300](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1300)) by @yeongseon.

- **Types** — CUBRIDdb 9.3 returns integers for typed and untyped `BIGINT` results. The string `'0'` in Boolean results is read as `False`, and non-numeric text raises `ValueError` instead of returning `True` ([#1301](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1301), [#1321](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1321), [#1143](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1143)) by @yeongseon.

- **Inserts and pooling** — Inserts without a generated key no longer raise a spurious error, and `pool_pre_ping=True` reuses healthy connections ([#1302](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1302), [#1304](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1304)) by @yeongseon.

### Documentation

- **Docs** — Added links to Discussions, issue reporting, and the security policy ([#1297](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1297)) by @aashnayadav (first contribution 🎉).

- **CUBRIDdb 9.3 caveats** — `docs/DRIVER_COMPAT.md` explains the `SystemError` after a connection is closed twice and why the dialect still closes connections explicitly. It also records that process memory grew about 7 KiB per request in a 5-minute pooled run ([#1331](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1331), [#1336](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1336)) by @yeongseon.

### CI

- **Dependabot auto-merge** — The auto-merge workflow now runs only for pull requests opened by Dependabot, and only its auto-merge job gets write permissions ([#1359](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1359)) by @paikend.

## [1.12.2] - 2026-11-05

This release clarifies setup and troubleshooting instructions, refreshes the documentation design, and expands development-tool tests. Application runtime behavior is unchanged.

### Changed

- **Contribution guidance** — Clarified how to report issues and write comments that explain the affected behavior ([#1060](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1060), [#1103](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1103)) by @yeongseon.

- **Documentation generation** — The documentation generator now stops if a required source page is missing, preventing incomplete output. Regression tests cover this check ([#1065](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1065)) by @anaylab (first contribution 🎉), co-authored by @yeongseon.

### Documentation

- **Documentation icons** — Updated the README, translations, site logo, and favicon to use the transparent ORM icon ([#1089](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1089), [#1090](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1090)) by @yeongseon.

- **Documentation theme** — Made the site's Python Yellow colors consistent ([#1093](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1093)) by @yeongseon.

- **FAQ and troubleshooting** — Clarified terminology in help text and diagnostic examples ([#1105](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1105)) by @AzalHoseinian (first contribution 🎉).

- **Async example setup** — Corrected the installation command and Docker instructions ([#1092, 0dcdb5f](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/0dcdb5fdf026702d822a92659f56d9372f939804)) by @bfs2021 (first contribution 🎉).

### Tests

- **Development-tool regression tests** — Added coverage for ORM profiler results, README translation checks, and release-note extraction failures ([#1068](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1068), [#1069](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1069), [#1094](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1094)) by @kcncb (first contribution 🎉).

- **Integration connection checks** — Added tests for running the connection-check script from the command line ([#1104](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1104)) by @WATSONSK14 (first contribution 🎉).

## [1.12.1] - 2026-10-27

This maintenance release updates documentation and improves development-test reliability. SQL generation, schema reflection, connections, and ORM behavior are unchanged.

### Documentation

- **Documentation icons** — Updated the README, its five translations, and the documentation site's logo and favicon to the updated CUBRID Lab icon ([#1051](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1051), [#1055](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1055), [#1064](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1064), [#1067](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1067)) by @yeongseon.

- **Contributor guidance** — Clarified how to write understandable issues, PRs, reviews, and release notes ([#1056](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1056)) by @yeongseon.

### CI

- **Driver-dependent tests** — CI now installs the optional `[pycubrid]` extra so benchmark-helper tests run. Local environments without the driver still skip those tests ([#1052](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1052), [#1049](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1049)) by @yeongseon.

- **Development dependencies** — Updated Ruff, GitHub Actions and the pinned cookbook smoke-test workflow ([#1057](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1057), [#1058](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1058), [#1059](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1059)); automated dependency PRs, with a verified human co-author @yeongseon on #1058.

### Tests

- **Benchmark tests** — Added offline tests for summary statistics, timing conversion, and test-order rotation. These tests skip when `pycubrid` is unavailable ([#1039](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1039)) by @Nandankumarjv (first contribution 🎉), co-authored by @yeongseon.

- **Interrupted-query tests** — Fixed test cleanup and warning collection to prevent unrelated `ResourceWarning` failures in CUBRIDdb compatibility tests ([#1062](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1062), fixes [#1061](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1061)) by @yeongseon.

## [1.12.0] - 2026-10-25

This release improves the contributor verification workflow and its test reports. Contributors running `make verify` now need Docker; the published dialect's runtime API is unchanged.

### Upgrade notes

- **`make verify` requires Docker** — Run `make check test` for offline verification. `make verify` now checks code, runs offline tests and then runs live tests, even with `make -j`. `make install` includes the default live driver, pycubrid ([#1045](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1045), [#1018](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1018)) by @yeongseon.

### Added

- **Verification reports** — `make verify` records each phase in `test-results/verify/summary.json`, including failures and interruptions. An unavailable database, missing results or an entirely skipped live suite cannot report success ([#1047](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1047), [#1020](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1020)) by @yeongseon.

### Changed

- **New issues now enter maintainer triage** — issue templates, the issue-opening workflow, and issues created by the upstream canary apply `status: needs triage` without automatically deciding priority or size. The previous issue-metadata checking script was removed ([#1030](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1030), [#1028](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1028)) by @yeongseon.

### CI

- **CI test reports** — Live integration jobs now show their results in the GitHub Actions summary, including failed runs. Test selection, permissions, and log uploads are unchanged ([#1048](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1048), [#1021](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1021)) by @yeongseon.

## [1.11.7] - 2026-10-25

This contributor documentation patch removes obsolete instructions for commit-message footers.

### Documentation

- **Commit messages** — The repository’s example no longer asks contributors to add a tool-specific footer. ([#1043](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1043)) by @yeongseon.

## [1.11.6] - 2026-10-24

The development guide fixes a single-test command, and release preparation resumes normal tag discovery.

### Documentation

- **Running one test** — The English and Korean development guides name a current pytest test. ([#1033](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/1033), [#1034](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1034)) by @WilliamK112.

### CI

- **Release preparation** — The temporary last-release-sha override used for v1.11.5 was removed. ([#1038](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1038)) by @yeongseon.

## [1.11.5] - 2026-10-24

This release fixes SQL compilation and pooled connections, and makes inline literal escaping follow the server setting. It includes the changes from unpublished v1.11.1–v1.11.4; upgrade directly from v1.11.0.

### Upgrade notes

- **MERGE and Alembic** — Use target columns or string keys in MERGE assignments; bound source-table keys now raise `CompileError`. Supply `existing_type` when altering column nullability or comments in Alembic ([#877](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/877), [#895](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/895)) by @yeongseon.
- **Reflected defaults** — String and date server defaults now reflect as quoted SQL literals. Review migration diffs that compare these defaults ([#878](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/878)) by @yeongseon.
- **Table listings on CUBRID 11.2+** — `has_table()`, `get_table_names()` and `get_view_names()` see only classes owned by the current user, so another owner's same-named table no longer matches. CUBRID 10.2 and 11.0 are unchanged ([#876](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/876)) by @yeongseon.
- **Unique-constraint reflection** — `get_unique_constraints()` raises `InvalidRequestError` when the catalog lists a unique index that `SHOW INDEXES` cannot resolve, instead of silently omitting it ([#896](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/896)) by @yeongseon.
- **Developer commands** — `make test` runs both offline lanes and `make test-fast` runs the fast suite. Use `make check` for comprehensive checks. `make docker-down` preserves the lab volume; use `make docker-clean` to delete it. The broker binds to loopback and `CUBRID_TEST_PORT` replaces `CUBRID_PORT` ([#1010](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1010), [#1017](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1017)) by @yeongseon.

### Deprecated

- **Type arguments and Make alias** — Passing ignored integer `display_width` or string-type `values` now warns; this release announced removal in a future major release. `make check-all` is a deprecated alias for `make check` ([#891](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/891), [#1010](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1010)) by @yeongseon.

### Fixed

- **SQL compilation** — Preserves aggregate ordering, compiles more Boolean projection and function expressions, and supports more CASE values ([#988](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/988), [#989](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/989), [#994](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/994)) by @yeongseon and ([#967](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/967), [#972](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/972)) by @paikend. `Select.fetch()` renders as `LIMIT`, CTEs work with INSERT/REPLACE FROM SELECT, and `on_duplicate_key_update()` supports statement caching ([#880](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/880), [#893](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/893), [#899](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/899)) by @yeongseon.
- **Reflection and connections** — Improved index reflection and autogenerate, pooled error classification and isolation retries, and async connection cleanup ([#885](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/885), [#894](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/894), [#938](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/938), [#947](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/947)) by @yeongseon.

- **JSON paths** — Keys use JSON string escaping, and Boolean indices are rejected ([#879](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/879), [#917](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/917)) by @yeongseon.

### Security

- **Inline literal escaping** — On servers with `no_backslash_escapes=no`, `literal_binds` rendered a value such as `\' OR 1=1 --` as SQL that matched every row. The first connection now detects the server's backslash mode for inline strings and ENUM labels, and an unexpected probe result fails the connection. An explicit `no_backslash_escapes` pins the mode and skips the probe; set it only when it matches the server. A dialect that has not connected, as in Alembic offline `--sql` output, still assumes the server default ([#874](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/874)) by @yeongseon.

### Documentation

- **Examples and supported behavior** — Fixed the single-test command ([#1029, c04a380](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/c04a380f4b9a512fa8ecb892324fe6b59fde31b7)) by @HarshRajSinghania, co-authored by @yeongseon. Updated reflected timezone type guidance ([#973](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/973)) by @CloudCorpRecords (first contribution 🎉), and Boolean expression guidance ([#986](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/986)) by @SuellenQwQ (first contribution 🎉).

### Tests

- **Regression coverage** — Added trace cleanup tests ([#931](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/931)) by @tnalbant (first contribution 🎉), identifier quoting and preflight tests ([#978](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/978), [#979](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/979), [#981](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/981)) by @CloudCorpRecords, and compiler and tool tests ([#1025](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1025), [#1026](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1026), [#1031](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1031)) by @WilliamK112 (first contribution 🎉).

## [1.11.0] - 2026-10-12

This release supports standard GIL builds of Python 3.15, caps the SQLAlchemy dependency below 2.2, and checks the built wheel against the cookbook before publishing.

### Upgrade notes

- **Python 3.15** — Use a standard GIL build and a pycubrid release that supports Python 3.15. On Python 3.15, pycubrid 1.10.0 and earlier reject `charset=ksc5601`; use `charset=euckr` or upgrade pycubrid. The declared pycubrid floor remains 1.8.0. The official CUBRIDdb source build with GCC 14 had the same known failure on Python 3.14 and 3.15 ([#807](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/807)) by @yeongseon.
- **SQLAlchemy support** — Package metadata now requires `sqlalchemy>=2.0,<2.2`, covering the verified 2.0 and 2.1 lines ([#777](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/777)) by @yeongseon.
- **Contributor installation** — Replace `pip install -e ".[dev]"` with `pip install -e . --group dev` (pip 25.1+) or `make install`. Runtime extras are unchanged ([#808](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/808)) by @yeongseon.

### Documentation

- **Python requirement** — Clarified the Python 3.11 minimum ([#803](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/803)) by @yeongseon and updated the Chinese README ([#825](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/825)) by @Vieta100-omo (first contribution 🎉).

### CI

- **Wheel verification** — Runs the cookbook against the built wheel before PyPI publication, including its Python 3.11 check ([#771](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/771), [#812](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/812)) by @yeongseon.

### Tests

- **Driver behavior** — Added coverage for async cancellation, connection invalidation on driver deadlines, and pycubrid 1.9.0 errors and value round-trips ([#798](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/798), [#799](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/799), [#800](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/800)) by @yeongseon.

## [1.10.0] - 2026-10-08

Python 3.11 is now the minimum. This release also updates the support and installation guides and makes pull-request validation more consistent.

### Upgrade notes

- **Python 3.11 or later** — Python 3.10 resolves to 1.9.x, the final line that supports it. That line receives no further releases. Upgrade Python, recreate the virtual environment, and test your application before upgrading the dialect ([#703](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/703)) by @yeongseon.

### Changed

- **Development tooling** — tox, Ruff and mypy now target Python 3.11 or later ([#728](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/728), [#729](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/729)) by @yeongseon. Disconnect detection drops its Python 3.10-specific timeout case ([#732](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/732)) by @UsmanGhias.

### Documentation

- **Python requirements** — Updated the README and quickstart ([#731](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/731)) by @yeongseon, the documentation index ([#740](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/740)) by @anush-933 (first contribution 🎉), and the contributor and CI guides ([#718](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/718)) by @kragent66-glitch (first contribution 🎉).
- **Korean documentation and licensing** — Updated Korean navigation and compatibility pages, added translation drift checks, and documented third-party licenses by installation option ([#711](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/711), [#712](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/712), [#715](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/715), [#755](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/755)) by @yeongseon.

### CI

- **Validation** — Pull requests run the complete offline suite. Live checks start independently when relevant, and CI jobs have bounded execution times ([#748](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/748), [#749](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/749), [#751](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/751), [#754](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/754)) by @yeongseon.

## [1.9.0] - 2026-10-04

This release raises the pycubrid minimum to 1.8.0, applies driver options from connection URLs, and improves reflection errors and pooled-connection recovery. Alembic 1.18+ uses plugin-based registration.

### Upgrade notes

- **pycubrid URLs** — Install `pycubrid>=1.8.0,<2.0`. Sync and async URLs now use options such as `connect_timeout`. Invalid, repeated or reserved settings raise `ArgumentError`, as does `charset` with pycubrid 1.8.0 ([#564](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/564), [#599](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/599)) by @yeongseon.
- **Reflection errors** — Constraint lookups propagate failed catalog queries. Column and index lookups raise `NoSuchTableError` for missing tables and surface other database errors. Review callers that assume an empty list or catch missing-table errors broadly ([#598](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/598)) by @yeongseon and ([#455](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/455)) by @UsmanGhias (first contribution 🎉), co-authored by @yeongseon.
- **Type lengths and collections** — Invalid lengths now fail at compile time, including explicit zero for `CHAR`, `NCHAR` and `BIT` ([#477, 2a792a2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2a792a2b9358b178df2512d5b0492de011d3c452), [#478, 181f1f2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/181f1f261d64e652ae6149dbbc527bc07039a8fa)) by @HarshRajSinghania, with @yeongseon co-authoring #477. Negative character and bit lengths raise `CompileError` too ([#662](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/662)) by @yeongseon, co-authored by @soyeladice-svg. Typed collection binding needs a newer pycubrid than 1.8.0. Use ordered values for `SEQUENCE` and bound parameters for non-NULL collections ([#623](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/623)) by @yeongseon.

- **LOB reads** — Ordinary cursors still return a locator when reading non-NULL BLOB or CLOB values. Binding binary, text, and NULL values was verified ([#636](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/636), [#678](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/678)) by @yeongseon.
- **Disconnect classification** — The pool replaces connections broken by server restart, a dead broker session or malformed pycubrid replies. It keeps connections after an interrupted query or an error whose message only looks like a disconnect. Review custom error handling that relied on the old behavior ([#571](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/571), [#577](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/577), [#620](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/620), [#681](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/681)) by @yeongseon.
- **ENUM reflection** — Native ENUM columns no longer reflect as `NullType`. Full ENUM reflection for non-DBA users remains unsupported: those columns warn and reflect as `NullType` ([#635](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/635)) by @yeongseon.

### Changed

- **Alembic registration** — Alembic 1.18+ uses the plugin entry point. Earlier supported Alembic versions retain direct registration ([#616](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/616)) by @yeongseon.
- **Contributor commands** — Use `make test-offline` for both offline lanes. Integration defaults to pycubrid, uses its own Compose project, and fails when a configured server is unreachable ([#604](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/604), [#621](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/621)) by @yeongseon. Improved cleanup after failure ([#508](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/508)) by @soyeladice-svg.

### Deprecated

- **Python 3.10 and CUBRIDdb extras** — Python 3.10 remains supported in 1.9.x; upgrade before 1.10.0. The `[cubrid]` and `[cubriddb]` extras still resolve to the old PyPI driver in this release. CUBRIDdb below 11.3 warns at first connection; use pycubrid or a supported CUBRIDdb source build ([#588](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/588), [#665](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/665)) by @yeongseon.

### Fixed

- **SQL and reflection** — `replace()` emits the correct statement verb, and an unexpected compiled form raises `CompileError` instead of `NotImplementedError`. Table and index existence checks handle string counts from the PyPI CUBRIDdb driver ([#584](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/584), [#600](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/600)) by @yeongseon.
- **Alembic foreign keys** — Autogenerate no longer drops and re-creates an unchanged foreign key declared without `ondelete` or `onupdate`. Changes to `CASCADE` or `SET NULL` are still detected; `NO ACTION` versus no action is not ([#622](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/622), [#668](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/668)) by @yeongseon.

### Documentation

- **Driver examples and compatibility** — Updated the quickstart and samples to use pycubrid ([#509](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/509), [#516](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/516)) by @soyeladice-svg (first contribution 🎉). Clarified SQLAlchemy 2.1 test coverage ([#506](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/506)) by @PandaHUN777 (first contribution 🎉) and aligned the Sphinx version with package metadata ([3f5c4f5](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/3f5c4f5135bd3cc7f209905edc794419aa442e09)) by @HarshRajSinghania (first contribution 🎉).

### CI

- **Mutation testing** — Restored the advisory lane by including the integration helper in its sandbox ([#639](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/639)) by @paikend.

## [1.8.0] - 2026-09-29

Alembic upgrades are now atomic by default, non-DBA users get more complete reflection, and CUBRID-specific types and indexes generate corrected SQL.

### Upgrade notes

- **Alembic transactions** — A failed multi-revision upgrade rolls back the whole run. Set `transaction_per_migration=True` to commit per revision. Offline `--sql` output no longer includes `BEGIN;`; run it with `csql --no-auto-commit --no-single-line` ([#525](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/525)) by @yeongseon.
- **Alembic setup** — The dialect registers `CubridImpl` automatically with a standard `env.py`. The Alembic minimum is 1.7.2, and async migrations use Alembic's async template ([#511](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/511)) by @yeongseon.
- **Reflection and migration diffs** — Review your first autogenerate diff. Unique constraints are reflected once as unique indexes, views have no indexes, missing objects raise `NoSuchTableError`, and `Text` ↔ `String(n)` changes are detected ([#541](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/541), [#546](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/546), [#553](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/553), [#554](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/554)) by @yeongseon.
- **Reflection errors and caching** — A failing catalog query raises instead of returning incomplete metadata. `get_view_definition()` on a table raises `NoSuchTableError` instead of returning `""`. `has_table()` and `has_index()` results are cached per `Inspector` until `clear_cache()`. `BIT(n)` and `BIT VARYING(n)` columns keep their length ([#526](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/526), [#538](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/538), [#546](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/546), [#552](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/552), [#554](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/554)) by @yeongseon.
- **Index and type DDL** — Pass `table_name` to `op.drop_index()`. Conditional index create/drop flags raise `CompileError`. `TEXT` becomes `STRING`, binary lengths are expressed in bits, and UUID becomes `CHAR(32)` ([#538](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/538), [#539](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/539), [#551](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/551), [#552](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/552)) by @yeongseon.
- **Driver behavior** — CUBRIDdb executes each parameter set separately for accurate NULL values and row counts, which can slow large batches. Async `driver_connection` now returns the underlying pycubrid connection. Use `dbapi_connection` for the SQLAlchemy adapter ([#513](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/513), [#522](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/522)) by @yeongseon.
- **Transaction settings** — All drivers support AUTOCOMMIT, and invalid isolation levels raise `ArgumentError`. Hand-built pools must apply their own isolation level. With pycubrid, engine-level AUTOCOMMIT reconnects per statement; consider `skip_autocommit_rollback=True`. A configured isolation level is re-applied on pycubrid at the cost of one extra `SET TRANSACTION ISOLATION LEVEL` and `COMMIT` per commit or rollback. pycubrid 1.8.0 is recommended and is required for driver contract tests ([#527](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/527), [#528](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/528), [#557](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/557)) by @yeongseon.
- **Async installation** — The `[pycubrid]` extra now installs SQLAlchemy's async bridge, including `greenlet`, which may need build tools when no compatible wheel is available ([#466](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/466)) by @yeongseon.

### Removed

- **SQLAlchemy 1.x hooks** — Removed obsolete autocommit and legacy `dbapi()` hooks ([#488](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/488)) by @yeongseon, after an earlier autocommit proposal by @biggdawg320 ([#468](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/468)).

### Fixed

- **Types** — Explicit zero-length strings raise `CompileError` ([#456](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/456)) by @anyingiit (first contribution 🎉). Timezone-aware types retain their flag ([#445](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/445)) by @pratipc (first contribution 🎉). Async binary binding works, Boolean predicates generate valid SQL, and JSON numeric results preserve decimal precision ([#510](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/510), [#536](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/536), [#555](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/555)) by @yeongseon.
- **Object lookup** — Table and view names are returned in stable order ([#457](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/457)) by @itsdevcode (first contribution 🎉). Mixed-case table and index checks work ([#550](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/550)) by @yeongseon.

### Documentation

- **Pagination** — Updated LIMIT/OFFSET troubleshooting to match emitted SQL ([#419](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/419)) by @paikend.

## [1.7.1] - 2026-09-18

This release adds native ENUM and null-safe distinct comparisons, fixes composite primary-key reflection, and improves numeric binding and multi-row inserts.

### Upgrade notes

- **Numeric precision** — CUBRIDdb can truncate the fractional part of `NUMERIC` and `DECIMAL` results. Use `cubrid+pycubrid://` when full decimal precision is required ([#420](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/420)) by @yeongseon.
- **Multi-row upserts** — Inline multi-row `VALUES` referencing `stmt.inserted.col` in `ON DUPLICATE KEY UPDATE` now raises a clear compile error ([#418](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/418)) by @yeongseon.

### Added

- **ENUM and distinct comparisons** — Added native `ENUM` and support for `IS [NOT] DISTINCT FROM` on CUBRID ([#345](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/345), [#390](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/390)) by @yeongseon.

### Fixed

- **Reflection** — Returns every column of a composite primary key, includes column comments, and reports missing tables consistently ([#427](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/427), [#428](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/428)) by @yeongseon.
- **SQL compilation and execution** — Preserves numeric scale in arithmetic, compiles FROM-less `SELECT ... WHERE`, removes the old implicit row cap for offset-only queries, and binds `executemany` INSERT values correctly when a type adds a cast ([#400](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/400), [#417](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/417), [#423](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/423)) by @yeongseon. Corrected distinct comparison execution in SELECT projections ([#379](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/379)) by @tayfuryldz (first contribution 🎉).
- **Identity columns** — `Identity()` now emits `AUTO_INCREMENT` ([#422](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/422)) by @yeongseon.

### Documentation

- **Examples and Korean documentation** — Added runnable API examples and organized the Korean documentation ([#339](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/339), [#342](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/342), [#436](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/436)) by @yeongseon.

### Tests

- **Compatibility** — SQLAlchemy compliance regressions now fail CI. Added UUID round-trip, driver comparison, and realistic ORM coverage ([#389](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/389), [#429](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/429), [#432](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/432), [#435](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/435)) by @yeongseon.

## [1.7.0] - 2026-09-02

This release adds native Alembic column alterations, an explicit CUBRIDdb connection URL, and more reliable schema reflection and connection recovery.

### Upgrade notes

- **Isolation levels** — Obsolete pre-MVCC isolation names now raise `ValueError`. Use READ COMMITTED, REPEATABLE READ or SERIALIZABLE ([#308](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/308)) by @yeongseon.
- **Column type conversions** — CUBRID's `alter_table_change_type_strict` setting controls whether incompatible conversions fail or may truncate data. Check it before applying type changes ([#306](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/306)) by @yeongseon.
- **Backslashes in SQL literals** — Inline strings now preserve backslashes with CUBRID's default `no_backslash_escapes=yes`. If your server uses `no_backslash_escapes=no`, set `CubridDialect(no_backslash_escapes=False)` to keep the old escaping. Existing rows written with doubled backslashes are not repaired; check them ([#315](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/315)) by @yeongseon.

### Added

- **CUBRIDdb URL** — Use `cubrid+cubriddb://` to select the C-extension explicitly or install the `[cubriddb]` extra. Existing `cubrid://` URLs still work with CUBRIDdb ([#302](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/302), [#304](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/304)) by @yeongseon.
- **Alembic column alterations** — Rename columns, change their types, or do both with native DDL. Batch mode remains available when a table rewrite is needed ([#306](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/306)) by @yeongseon.

### Fixed

- **Schema reflection** — A NULL default schema no longer becomes the string `"None"`. Default schema names compare case-insensitively and requests for unsupported non-default schemas raise `NoSuchTableError` ([#287](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/287), [#296](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/296), [#297](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/297), [#298](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/298)) by @yeongseon.
- **Connections and transactions** — Recognizes more pycubrid transport failures so SQLAlchemy can replace broken pooled connections. Isolation levels round-trip through set and get ([#286](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/286), [#316](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/316), [#324](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/324)) by @yeongseon.
- **REPLACE and pool pre-ping** — A `REPLACE` statement that cannot be compiled raises `NotImplementedError` instead of silently running as `INSERT`. With `pool_pre_ping`, a failed ping reports a dead connection instead of raising ([#247](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/247)) by @yeongseon, co-authored by Sean.

### Documentation

- **Compatibility** — Described the supported SQLAlchemy 2.0–2.1 series, canonical isolation names and `LIST` as a synonym for `SEQUENCE` ([#299](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/299), [#309](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/309), [#312](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/312)) by @yeongseon.

### CI

- **Lint** — Pinned Ruff's lint rules and corrected the lint job ([#270](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/270), [#272](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/272)) by @paikend.

## [1.6.0] - 2026-07-18

Schema inspection now returns primary-key names and handles unique constraints more reliably.

### Changed

- **Foreign keys** — Reflection continues to read referenced tables and columns from SHOW CREATE TABLE. The parser has dedicated tests. ([#120](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/120), [#236](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/236)) by @yeongseon.

### Fixed

- **Keys and constraints** — The inspector looks up primary-key names in _db_index. It resolves unique columns through SHOW INDEXES, excludes implicit primary and foreign-key indexes, and falls back to table DDL when needed. ([#120](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/120), [#236](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/236)) by @yeongseon.

- **Bound parameters** — If SQLAlchemy’s private clone method is unavailable, bind_with_type() creates a parameter preserving the key, value, type and unique flag. ([#231](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/231), [#235](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/235)) by @yeongseon.

### CI

- **Compatibility canary** — The advisory job tries SQLAlchemy >=2.2.0b1. Its result does not gate normal builds. ([#231](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/231), [#235](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/235)) by @yeongseon.

## [1.5.1] - 2026-07-18

Statements that request server-side RETURNING now fail during compilation. The dialect also declares its two-phase transaction limit.

### Upgrade notes

- **Generated keys** — Remove .returning() from INSERT, UPDATE and DELETE statements. For a generated primary key after an eligible insert, read result.inserted_primary_key. ([#229](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/229), [#233](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/233)) by @yeongseon.

### Fixed

- **Unsupported operations** — Explicit RETURNING raises CompileError. The dialect declares two-phase commit unsupported so SQLAlchemy’s compatibility suite can skip those operations. ([#229](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/229), [#230](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/230), [#233](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/233)) by @yeongseon.

## [1.5.0] - 2026-05-23

This release updates compilation and async support for SQLAlchemy 2.1. It also stabilizes the async integration tests.

### Upgrade notes

- **SQLAlchemy range** — The package accepts sqlalchemy>=2.0,<2.3. Recorded offline testing covered 2.0.49 and 2.1.0b2. Live compatibility with 2.2 was unverified. ([#206](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/206), [#213](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/213)) by @yeongseon.

### Changed

- **SQLAlchemy 2.1** — UPDATE LIMIT uses the new compiler hook, JSON .as_float() still casts to DOUBLE, and the async driver supplies its await adapter. ([#206](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/206), [#213](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/213)) by @yeongseon.

### Performance

- **Earlier native ping** — A [paired seven-trial benchmark](https://github.com/cubrid-lab/cubrid-benchmark/tree/main/experiments/orm-overhead/runs/2026-04-22_native-ping-hotpath) of v1.4.2 found +108.2% Core and +42.1% ORM throughput for short-lived pre-ping checkouts versus SELECT 1. This measures the earlier release. ([489b2f9](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/489b2f93258ade706ddee5461f2394d4889fd8f3)) by @yeongseon.

### CI

- **Prerelease testing** — The compatibility job tests an available SQLAlchemy prerelease and now fails the build on regressions. ([#213](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/213)) by @yeongseon.

### Tests

- **Async behavior** — Tests seed their own rows and cover recovery on checkout and lastrowid after INSERT. ([#208](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/208), [#209](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/209)) by @yeongseon.

## [1.4.3] - 2026-05-13

SQL compilation and schema inspection now preserve collection member arguments, and several unsupported operations now fail during compilation.

### Upgrade notes

- **New compile errors** — Remove CARDINALITY(), UPDATE FROM, FOR UPDATE NOWAIT, SKIP LOCKED and MERGE column keys that do not belong to the target table; the dialect now raises CompileError for them. In 1.4.2, NOWAIT and SKIP LOCKED compiled to a plain FOR UPDATE. ([4481b06](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/4481b06bc18a1ae7e4071e00426ae1654de66184), [d680d50](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/d680d50b1346d84202c8f97e90a1cb711f308a43), [7f1b229](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/7f1b229a1cc811b55c270e05cce110cad76bd039), [ceeb2e7](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ceeb2e7a6e5d6ee347070fd27b244126c126e718)) by @yeongseon.

### Changed

- **Unsupported SQL** — CARDINALITY(), UPDATE FROM, FOR UPDATE NOWAIT and SKIP LOCKED now produce compile errors with the dialect. ([4481b06](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/4481b06bc18a1ae7e4071e00426ae1654de66184), [d680d50](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/d680d50b1346d84202c8f97e90a1cb711f308a43), [7f1b229](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/7f1b229a1cc811b55c270e05cce110cad76bd039)) by @yeongseon.

### Fixed

- **Collections** — SET, MULTISET and SEQUENCE preserve parameterized element types such as NUMERIC(15,2). Reflection distinguishes commas between members from commas inside a type declaration. ([5342636](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/5342636a112f4fa827e96c94ee20d7012175bb18), [f46c678](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f46c6785c60200b0bdb3a16c8354a5c3211f1ee8), [2ee1803](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2ee1803c6126d377eadd82bb12a66da954f30626)) by @yeongseon.

- **Types and limits** — SQLAlchemy 2.1 Double compiles correctly. The dialect also preserves timezone metadata, national STRING handling and UPDATE LIMIT 0. ([deaeb80](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/deaeb80c6277435b1e1045f8df0ddb4ce686b5d6), [b49d2f5](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/b49d2f5c97f348ca07320b46d4c10460d6c63d58), [2d54658](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2d5465808b97251ba1b706a26a95376a4e0a3e24)) by @yeongseon.

- **MERGE** — Column keys must belong to the target table. The DML guide explains key resolution and the errors for invalid columns. ([ceeb2e7](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ceeb2e7a6e5d6ee347070fd27b244126c126e718), [d568e81](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/d568e81dcfd82184e8933fbf54f66048ca1a5cd8)) by @yeongseon.

## [1.4.2] - 2026-04-21

Connection pools use pycubrid’s native health check in both the synchronous and asynchronous dialects.

### Upgrade notes

- **Optional driver** — Installing the pycubrid extra now requires pycubrid>=1.3.2,<2.0 for both native ping interfaces. ([045c761](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/045c761bc22412d468f9853929b363be82052ac1)) by @yeongseon.

### Changed

- **Pool health checks** — pool_pre_ping calls Connection.ping() or AsyncConnection.ping(), avoiding the former SQL query on checkout. ([#149](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/149), [045c761](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/045c761bc22412d468f9853929b363be82052ac1)) by @yeongseon.

## [1.4.1] - 2026-04-21

The guides clarify dialect behavior and reflect the supported environments. Integration CI now runs an additional full compatibility matrix.

### Documentation

- **Clarified dialect behavior** — expanded explanations of schema reflection, `postfetch_lastrowid`, SQLAlchemy internal API dependencies, type handling, and `ON DUPLICATE KEY UPDATE` ([commit 512702b](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/512702b1a11dd53fbf28b2229081b576ee1b67ef), [commit fbd204d](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/fbd204d0c5e6d4c00cd90cf58022de39f1d7e416)) by @yeongseon.

- **Aligned development documentation** — corrected inconsistencies in the product requirements, contributor guidance, and CI descriptions ([commit f7584ac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f7584acbfe67ee283cd14eb5993e977aa0543a0b), [commit fbd204d](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/fbd204d0c5e6d4c00cd90cf58022de39f1d7e416), [commit 39b4fa1](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/39b4fa1d1a1339063b68b23d1ed064af78bba6a5)) by @yeongseon.

- **Updated translations** — synchronized the Korean, German, Russian, Chinese, and Hindi READMEs with the English documentation ([commit b5add77](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/b5add77868281fe7be0092c99d0c1cfbf306331f), [commit 0e70412](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/0e704127e83ca24e1b4ee19a8025d8603b8edad1)) by @yeongseon.

### CI

- **Integration coverage** — The routine matrix uses Python 3.10 and 3.14. The full workflow covers Python 3.10–3.14 across CUBRID 10.2, 11.0, 11.2 and 11.4 ([709e459](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/709e459)) by @yeongseon.

## [1.4.0] - 2026-04-20

This release updates the optional pycubrid driver, isolates SQLAlchemy compiler dependencies and adds migration and connection diagnostics.

### Upgrade notes

- **Dependencies** — The optional driver now requires pycubrid>=1.2.0,<2.0. SQLAlchemy remains pinned below 2.2. ([ed7e782](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ed7e782f01930efb27fcc48f6f0ac313a424b8e8), [48ae253](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/48ae2537157029ddfc2cf2a5033d95d3240af001)) by @yeongseon.

### Added

- **Diagnostics** — The dialect adds diagnostic logging for pycubrid connections and initialization. A compiler benchmark reports timing by SQL construct. ([36b0021](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/36b002115d51e9e8383947f15d5069c4e3edc4ff), [e09cb74](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/e09cb74e334c181cc7f93423f2fa25343d4aca01)) by @yeongseon.

### Changed

- **SQL compilation** — A compatibility helper preserves expanding, literal-execution and output-parameter flags when rebinding SQL expressions. ([48ae253](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/48ae2537157029ddfc2cf2a5033d95d3240af001)) by @yeongseon.

### Documentation

- **Alembic migrations** — The migration guide includes deployment and rollback checklists, with an advisory CLI for potentially unsafe DDL. ([7966d02](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/7966d027d11699c3498e38a5599ba82eeb0ed94c)) by @yeongseon.

### Tests

- **Pooling** — Concurrent sync and async pool tests cover capacity, overflow, timeouts and recycling in their respective pools. ([87abc6f](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/87abc6f3092080447ccf2836aa4b37cc1a25cb06)) by @yeongseon.

## [1.3.0] - 2026-04-19

This Beta release improves schema reflection and Alembic diagnostics, rejects unsupported SQL joins before execution, and adds stronger packaging and integration checks.

### Added

- **Reflection** — Capture `ON DELETE` and `ON UPDATE` actions in `get_foreign_keys()` results ([#135](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/135), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

- **Compiler** — Reject unsupported `FULL OUTER JOIN` and `LATERAL` with `CompileError` instead of emitting invalid SQL ([#138](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/138), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

- **Alembic** — Column type changes and renames now produce a clear error. Changes to nullability and server defaults remain supported ([#136](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/136), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

- **Diagnostics** — Add a reflection probe that compares table metadata against ORM definitions and log previously silent reflection fallbacks ([#127](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/127), [#131](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/131), [93c7564](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/93c75644d9e09cc4efda267f89033d607971e550)) by @yeongseon.

### Changed

- **Support** — Document Beta status and `pycubrid>=1.2.0` for full sync feature parity. At the v1.3.0 tag, package metadata still accepts `pycubrid>=1.0,<2.0`; the lower bound rises in v1.4.0, not this release ([339d9af](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/339d9af89d6abc4348a6a8f3934b396980eb53be), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

### Fixed

- **Reflection** — Restrict `has_index()` checks to the requested table, avoiding cross-table false positives ([a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

- **Isolation** — Return and restore canonical isolation-level names, including level 4 (`REPEATABLE READ SCHEMA, READ COMMITTED INSTANCES`) instead of an ambiguous alias ([#140](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/140), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

### Documentation

- **Limitations** — The guides explain async support and private SQLAlchemy API dependencies. The inspector returns no CHECK constraints. The tagged guide describes them as parsed without enforcement ([#128](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/128), [#132](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/132), [#139](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/139), [a25d895](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/a25d8951a8019594e453d664264c69852f20ae91)) by @yeongseon.

- **Guides** — Refresh architecture, development and support documentation for the current module layout ([#129](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/129), [93c7564](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/93c75644d9e09cc4efda267f89033d607971e550)) by @yeongseon.

### CI

- **Release checks** — Validate built wheels/sdists and tag/version/changelog consistency; run async integration tests in regular CI ([#122](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/122), [#124](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/124), [#130](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/130), [93c7564](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/93c75644d9e09cc4efda267f89033d607971e550)) by @yeongseon.

### Tests

- **Regressions** — Check dialect registration, `SHOW CREATE TABLE` parsing, Alembic autogenerate diffs, version-specific reflection snapshots, and multi-table `UPDATE` SQL ([#123](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/123), [#125](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/125), [#126](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/126), [#134](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/134), [#137](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/137), [93c7564](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/93c75644d9e09cc4efda267f89033d607971e550)) by @yeongseon.

## [1.2.3] - 2026-04-19

Install 1.2.3 or later to obtain the reflection fixes and driver entry points missing from the 1.2.2 PyPI wheel.

### Fixed

- **Packaged dialects** — The 1.2.3 wheel includes cubrid.pycubrid, cubrid.aiopycubrid and all source fixes from the 1.2.2 tag. The 1.2.2 wheel remains available on PyPI. ([#120](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/120), [#121](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/121)) by @yeongseon.

## [1.2.2] - 2026-04-19

Install 1.2.3 or later. The 1.2.2 PyPI wheel lacks the fixes present at this Git tag and is missing both pycubrid dialect entry points.

### Fixed

- **Tagged reflection changes** — The tagged code hides implicit primary- and foreign-key indexes, and reads foreign keys and unique constraints from SHOW CREATE TABLE. This avoids unnecessary Alembic constraint and index operations. ([#120](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/120), [#121](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/121)) by @yeongseon.

- **Tagged type comparison** — Alembic treats CUBRID’s VARCHAR(1073741823) as equivalent to unbounded String, Text or CLOB when comparing reflected columns. ([#121](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/121)) by @yeongseon.

## [1.2.1] - 2026-04-19

This patch fixes async engine creation and JSON column inserts and includes a runnable async example.

### Fixed

- **Async engines** — create_async_engine() selects AsyncAdaptedQueuePool for the async pycubrid dialect. ([#116](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/116), [#119](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/119)) by @yeongseon.

- **JSON inserts** — The dialect initializes the JSON serializer and deserializer so inserting an ORM object with a JSON column no longer raises AttributeError. ([#117](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/117), [#119](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/119)) by @yeongseon.

### Documentation

- **Async example** — samples/async_basic.py demonstrates the driver. The integration suite adds end-to-end async cases. ([#119](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/119)) by @yeongseon.

## [1.2.0] - 2026-04-18

Applications using CUBRID 10.2 or later can declare, inspect and query JSON columns with SQLAlchemy.

### Added

- **JSON columns** — Generic SQLAlchemy JSON maps to CUBRID JSON in DDL and reflection. Use keys, array indexes or tuple paths to compile a JSON_EXTRACT expression. Embedded quotes in keys are escaped. ([#115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/115)) by @yeongseon.

- **Typed JSON results** — Read JSON values as booleans, integers, decimals, floats or strings. Typed access converts a JSON null into SQL NULL. ([#115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/115)) by @yeongseon.

### Fixed

- **Version reporting** — The module version matches package metadata. CI reads it without installing runtime dependencies. ([#115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/115)) by @yeongseon.

### Tests

- **Regression coverage** — JSON tests cover path compilation and typed extraction. Bulk-insert integration tests now resolve ORM annotations declared at module scope. ([#115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/115)) by @yeongseon.

## [1.1.0] - 2026-04-18

Applications can use native asyncio with pycubrid and opt into SQLAlchemy’s async engine and session APIs.

### Upgrade notes

- **Async driver** — Install pycubrid 1.1.0 or later with pycubrid.aio. The optional extra at this tag still permits >=1.0,<2.0, so installing it alone may leave an older driver. Use SQLAlchemy 2.0–2.1. ([#110](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/110)) by @yeongseon.

### Added

- **Async connections** — Pass a cubrid+aiopycubrid:// URL to create_async_engine() and use AsyncSession for database work. Offline tests exercise the adapter. ([#110](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/110)) by @yeongseon.

### Changed

- **Bulk writes** — The dialect enables SQLAlchemy’s insertmanyvalues path for eligible inserts without RETURNING. The tagged suite includes a live bulk-insert case. ([2fd04f5](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/2fd04f5ce999fe4d49347fab228ad1f1190ded8e), [bdcdfdf](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/bdcdfdff2e15a07ce9266de1e10ea33cc26d8a74)) by @yeongseon.

### Fixed

- **View definitions** — When SHOW CREATE VIEW yields no row, reflection returns an empty string. ([08f8867](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/08f886727ba0bb7743af91c9869a79e7d6b602a6)) by @yeongseon.

## [1.0.0] - 2026-04-11

The first stable release publishes a compatibility policy and updates the optional pycubrid dependency.

### Upgrade notes

- **Environments** — Use Python 3.10–3.14, SQLAlchemy >=2.0,<2.2 and Alembic >=1.7. The documented server versions are CUBRID 10.2, 11.0, 11.2 and 11.4. The optional pycubrid range is now >=1.0,<2.0. ([#103](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/103)) by @yeongseon.

- **1.x policy** — At release, breaking public API changes were reserved for a major version. A [later policy revision](https://github.com/cubrid-lab/sqlalchemy-cubrid/blob/main/RELEASING.md#public-api-compatibility-in-1x) changed the rule for dialect extensions. ([#103](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/103), [#1115](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/1115)) by @yeongseon.

- **SQL limits** — SQLAlchemy `Sequence` is unsupported; use AUTO_INCREMENT for generated keys and SMALLINT for Boolean values. RETURNING, lateral joins and writable CTEs are unsupported at this tag, and releasing a savepoint emits no SQL. ([#103](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/103)) by @yeongseon.

### Changed

- **Typing and compiler compatibility** — The dialect adds type annotations across its modules, accepts SQLAlchemy’s join-linter argument and uses the supported warning API. ([#103](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/103)) by @yeongseon.

### Documentation

- **Getting started** — The documentation site adds quickstart and architecture guides, type tables and machine-readable documentation. ([#84](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/84), [#86](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/86), [#94](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/94), [#98](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/98)) by @yeongseon.

## [0.8.0] - 2026-04-04

The support matrix records the environments and dialect features covered ahead of 1.0.

### Upgrade notes

- **Version ranges** — The documented range spans Python 3.10–3.14, SQLAlchemy 2.0–2.1 and CUBRID 10.2–11.4. The existing optional driver minimum remains pycubrid 0.6.0. Its fetchall() result is expected to be a list of tuples. ([#82](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/82), [#72](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/72), [c598b07](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/c598b0749e84166f45e4f67ef3109d1171605d55)) by @yeongseon.

### Documentation

- **SQL support** — The matrix covers ORM, Core, reflection, migrations, upserts, MERGE, REPLACE, windows and CTEs. JSON mapping, RETURNING and native enum mapping are unavailable at this tag. Use VARCHAR with CHECK for enums and SMALLINT for Boolean values. ([#82](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/82)) by @yeongseon.

- **Dependency pin** — The matrix identifies private SQLAlchemy APIs used by the dialect and explains the upper bound of <2.2. ([#82](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/82)) by @yeongseon.

## [0.7.1] - 2026-03-13

This first non-development PyPI release fixes UTC timestamps and view inspection, makes MERGE executable, and reduces repeated reflection work.

### Upgrade notes

- **pycubrid** — Install pycubrid>=0.6.0 when using the optional driver extra. The earlier PyPI uploads were development builds. ([#72](https://github.com/cubrid-lab/sqlalchemy-cubrid/issues/72), [c598b07](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/c598b0749e84166f45e4f67ef3109d1171605d55)) by @yeongseon.

### Changed

- **Versioning** — The project adopts 0.x numbering before 1.0 and updates its package classifiers and changelog link. ([f6171f1](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/f6171f1f3598f14feb804bce9b1fb2097d60436e), [#77](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/77)) by @yeongseon.

### Fixed

- **SQL execution** — func.utc_timestamp() returns a full UTC datetime, and SQLAlchemy can execute the dialect’s MERGE construct. ([ff9bded](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ff9bdedcd6c0d5829597885bb5bf000615c4f28c), [6adcadd](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/6adcadde7bb10798a739279bf557bc8f86b87eaa)) by @yeongseon.

- **Inspection** — has_table() recognizes views. Index reflection correctly excludes primary-key indexes. ([ff9bded](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ff9bdedcd6c0d5829597885bb5bf000615c4f28c)) by @yeongseon.

### Performance

- **Compilation and reflection** — INSERT and REPLACE participate in statement caching. Index reflection batches its primary-key lookup, and column reflection reuses compiled patterns. ([#76](https://github.com/cubrid-lab/sqlalchemy-cubrid/pull/76)) by @yeongseon.

## [0.7.0] - 2026-03-12

Applications can connect with the pure-Python pycubrid driver while retaining the dialect’s SQL compilation, type mapping and reflection.

### Added

- **Driver setup** — Install `pip install "sqlalchemy-cubrid[pycubrid]"` and use a cubrid+pycubrid:// URL. Pool health checks use SELECT 1. ([1fd8a1e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1fd8a1e4ef8237a989b2d814755bde2de2fdbb7a)) by @yeongseon.

- **Generated keys** — The driver-specific execution context reads cursor.lastrowid. If the attribute is absent, it queries LAST_INSERT_ID(). ([1fd8a1e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1fd8a1e4ef8237a989b2d814755bde2de2fdbb7a)) by @yeongseon.

### Documentation

- **Getting started** — The README and connection guide cover the new driver. The release also adds German, Hindi, Russian and Chinese README files. ([1fd8a1e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1fd8a1e4ef8237a989b2d814755bde2de2fdbb7a), [6a31942](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/6a31942994cea0af74f27b2605e0a99aa868f85a)) by @yeongseon.

### Tests

- **Driver behavior** — Offline tests exercise URLs, connection setup, isolation levels, ping and last-insert IDs. ([1fd8a1e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1fd8a1e4ef8237a989b2d814755bde2de2fdbb7a)) by @yeongseon.

## [0.6.0] - 2026-03-12

The dialect exposes CUBRID monetary and object-reference types and renders collection types in Alembic-generated migrations.

### Upgrade notes

- **Driver and SQLAlchemy support** — The recorded test run used SQLAlchemy 2.0.48. Compatibility with the 2.1 beta was unverified, and this tag provides only a synchronous driver path. ([9ce99b0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/9ce99b03eb551573d8b831d5f1d780976dafd80b)) by @yeongseon.

### Added

- **Types** — Use MONETARY for currency-bearing values and OBJECT for CUBRID object references. ([9ce99b0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/9ce99b03eb551573d8b831d5f1d780976dafd80b)) by @yeongseon.

- **Migration generation** — Alembic renders SET, MULTISET and SEQUENCE with the required imports. Collection comparisons preserve element order for SEQUENCE and ignore order for SET and MULTISET. ([9ce99b0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/9ce99b03eb551573d8b831d5f1d780976dafd80b)) by @yeongseon.

### Documentation

- **ORM cookbook** — The new guide covers ORM usage, collection types and dialect-specific DML, with chaining examples for merge(). ([9ce99b0](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/9ce99b03eb551573d8b831d5f1d780976dafd80b)) by @yeongseon.

## [0.5.0] - 2026-03-12

Applications can compile REPLACE statements and recursive CTEs, and use CUBRID query tracing to inspect an execution plan.

### Added

- **Writes** — Use replace(table).values(...) for REPLACE INTO. Duplicate-key updates accept literal, expression and subquery values. The MySQL VALUES() function is unavailable in this path. ([650bd49](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/650bd49cf291511357e5d02676ff00303997738b)) by @yeongseon.

- **Query tracing** — trace_query(connection, statement) uses SET TRACE ON and SHOW TRACE. The release includes recursive CTE compilation tests and Docker-backed integration cases. ([650bd49](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/650bd49cf291511357e5d02676ff00303997738b)) by @yeongseon.

### Documentation

- **Query limits** — The v0.5.0 guide records a LATERAL syntax error on CUBRID 11.2. The dialect did not provide MySQL-style MATCH … AGAINST or full-text indexes in the tested environment. ([650bd49](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/650bd49cf291511357e5d02676ff00303997738b)) by @yeongseon.

## [0.4.0] - 2026-03-12

Connection pools can check a connection before checkout and recognize more dropped connections from driver errors.

### Added

- **Connection health** — Enable pool_pre_ping to call the driver’s ping method. The dialect recognizes disconnect messages and numeric CCI codes, including codes embedded in exception text. ([abeb09e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/abeb09e39f3eee77204411f21babbb44b15b1dbc)) by @yeongseon.

### Documentation

- **Pool configuration** — The connection guide explains recycling, pre-ping and broker timeouts. A driver compatibility guide records the combinations tested at the time. ([abeb09e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/abeb09e39f3eee77204411f21babbb44b15b1dbc)) by @yeongseon.

### CI

- **Compatibility matrix** — The integration workflow pairs Python 3.10, 3.12 and 3.14 with CUBRID 10.2, 11.0, 11.2 and 11.4. The package also lists Python 3.14. ([abeb09e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/abeb09e39f3eee77204411f21babbb44b15b1dbc)) by @yeongseon.

## [0.3.2] - 2026-03-12

The README now directs readers to dedicated CUBRID setup, usage and development guides.

### Documentation

- **Connection and types** — Find driver setup, troubleshooting, isolation levels, type mappings and collection examples in the connection, isolation and type guides. ([475d9d2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/475d9d27a500d49d4a69d92d0e621958db475d0c)) by @yeongseon.

- **SQL and migrations** — The DML guide covers upserts, MERGE, locking and hints. The Alembic guide covers migration setup, limitations and batch workarounds. ([475d9d2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/475d9d27a500d49d4a69d92d0e621958db475d0c)) by @yeongseon.

- **Development** — The development guide brings together local setup, Docker, tests and CI. The Sphinx index links the new guides. ([475d9d2](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/475d9d27a500d49d4a69d92d0e621958db475d0c)) by @yeongseon.

## [0.3.1] - 2026-03-12

The samples now use SQLAlchemy 2.0 and default to localhost. Packaging and documentation use the project’s newer configuration.

### Changed

- **Samples** — The connection sample uses a context manager and text() statements. The data-type example uses MetaData.create_all(). ([833e514](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/833e514f5fbc16ef295325b9e844ec4f3a524068)) by @yeongseon.

### Removed

- **Packaging** — pyproject.toml replaces the old setup and requirements files. CI now runs lint without a duplicate pre-commit workflow. ([c54dd6e](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/c54dd6e5ebc30ad582af35141397e0102842e956), [44278ba](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/44278baa78e800edc63bfae3895ead35259fbf14)) by @yeongseon.

### Documentation

- **Reference and security policy** — Sphinx adds DML and Alembic API pages. Its release value (1.2.1) and the security policy’s 1.0.x–1.2.x entries follow the numbering in use at the time. ([833e514](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/833e514f5fbc16ef295325b9e844ec4f3a524068)) by @yeongseon.

## [0.3.0] - 2026-03-12

This release adds a CUBRID migration implementation for Alembic and expands offline SQL compilation tests.

### Added

- **Alembic** — Install `pip install "sqlalchemy-cubrid[alembic]"` for the registered CUBRID implementation. It treats DDL as nontransactional. ([0f223e9](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/0f223e95b7e80db3acdf72e7f534abad8cb92240)) by @yeongseon.

### Tests

- **Offline coverage** — Tests cover Alembic registration and imports, plus compiler edge cases. Reported offline coverage reached 99%. ([0f223e9](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/0f223e95b7e80db3acdf72e7f534abad8cb92240), [49474ed](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/49474edc93ab185e3faf86db56ec9bc6c9e43a87)) by @yeongseon.

## [0.2.0] - 2026-03-12

CUBRID queries can lock selected rows, use window functions, and merge or update rows through dialect-specific helpers.

### Added

- **Writes** — Use `sqlalchemy_cubrid.insert()` for ON DUPLICATE KEY UPDATE and `merge()` for matched updates or unmatched inserts. Empty inserts and default values are also supported. ([377ea42](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/377ea42e502feb4fa540ef562bb1d02e97176338), [05266e4](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/05266e483ffa16e6bbe12a7ff0a68ebe02d5def9), [ba0ba63](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/ba0ba634b591d22abc326b27c737c04861bdee98)) by @yeongseon.

- **Queries** — Compile FOR UPDATE, window functions with OVER, explicit NULL ordering and GROUP_CONCAT. The dialect also recognizes TRUNCATE in its autocommit detection. ([1f9f59a](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/1f9f59aa5f7502abf7ff9d6d526ecaf3b885803a), [982f182](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/982f1823d2ce54723065f1471b6d33693d4a261c), [377ea42](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/377ea42e502feb4fa540ef562bb1d02e97176338)) by @yeongseon.

- **Schema changes** — Create or drop tables conditionally, set table and column comments in DDL, and read comments back with the inspector. ([12284a3](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/12284a36b4b20438edc9a46e7489588b4a6715bb), [88dde27](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/88dde27b51756b2a62b1dc52b81d7d03f2947060)) by @yeongseon.

### Documentation

- **Index hints** — The feature guide shows how to add CUBRID index hints with SQLAlchemy’s existing query APIs. ([0c26715](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/0c26715e3972e34f5cc256ce4cbff77cc6b639df)) by @yeongseon.

## [0.1.0] - 2026-03-12

This release ports the dialect to SQLAlchemy 2.0, including statement caching, transaction management and generated keys.

### Upgrade notes

- **Dependencies** — Use Python 3.10 or later. The package requires `sqlalchemy>=2.0,<2.2`. Projects on Python 3.6–3.9 or SQLAlchemy 1.3 must update before installing. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

### Added

- **Schema inspection** — The inspector attempts to look up foreign keys and unique constraints through db_constraint. Schema and CHECK-constraint lists are empty, and table comments return no text. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

### Changed

- **Transactions** — New connections disable driver autocommit so SQLAlchemy controls commit and rollback. Releasing a savepoint emits no SQL. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

### Fixed

- **Inserts** — Table creation emits `AUTO_INCREMENT`. After an insert, the dialect reads the generated key from the connection, with a `SELECT LAST_INSERT_ID()` fallback. DML `RETURNING` remains disabled. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

- **SQL compilation** — CAST expressions and length-qualified CHAR types render correctly. LIMIT and OFFSET accept SQLAlchemy 2.0 expression objects. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

- **Python compatibility** — Two crashes are fixed: list compilation no longer uses the Python 2 `basestring` type, and string type representations no longer call `inspect.getargspec`, which Python 3.11 removed. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

### Security

- **Table lookup** — Table-existence checks pass the table name as a bound parameter. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

### Tests

- **Dialect coverage** — The test suite exercises SQL compilation, types, reflection and transactions offline, with a separate Docker-backed integration suite. ([00eccac](https://github.com/cubrid-lab/sqlalchemy-cubrid/commit/00eccac300e8)) by @yeongseon.

## [0.0.1] - 2022-01-01

### Added
- Initial release with basic CUBRID dialect for SQLAlchemy 1.3.
