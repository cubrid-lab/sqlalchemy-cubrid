# Verification guide

> Moved from the root [AGENTS.md](../../AGENTS.md) to keep that file short. Scope: a separate CUBRID server for checks.
> The root file still applies. Where a rule below says "this file", it means AGENTS.md and its guides.

## A separate server for checking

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
