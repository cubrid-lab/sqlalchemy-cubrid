# samples/merge.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Example: update matched rows and insert unmatched rows with MERGE.

WARNING:
    Run this example only against a disposable CUBRID database.
    It creates and drops two uniquely named sample-owned tables.

Install the recommended pure-Python driver with:
    pip install "sqlalchemy-cubrid[pycubrid]"

Set CUBRID_SAMPLE_URL to a disposable CUBRID database URL before running.
"""

import os
import sys
from uuid import uuid4

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, select
from sqlalchemy_cubrid.dml import merge

DEFAULT_DB_URL = "cubrid+pycubrid://dba:@127.0.0.1:33000/testdb"
DB_URL = os.environ.get("CUBRID_SAMPLE_URL") or DEFAULT_DB_URL


def main() -> None:
    engine = create_engine(DB_URL)
    suffix = uuid4().hex
    metadata = MetaData()

    target = Table(
        f"sample_merge_target_{suffix}",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(50), nullable=False),
    )
    source = Table(
        f"sample_merge_source_{suffix}",
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(50), nullable=False),
    )
    created_tables = []

    try:
        with engine.begin() as conn:
            target.create(conn)
            created_tables.append(target)
            source.create(conn)
            created_tables.append(source)

            conn.execute(target.insert().values(id=1, name="Old name"))
            conn.execute(
                source.insert(),
                [
                    {"id": 1, "name": "Updated name"},
                    {"id": 2, "name": "New row"},
                ],
            )

            stmt = (
                merge(target)
                .using(source)
                .on(target.c.id == source.c.id)
                .when_matched_then_update({"name": source.c.name})
                .when_not_matched_then_insert({"id": source.c.id, "name": source.c.name})
            )
            conn.execute(stmt)

            rows = conn.execute(select(target).order_by(target.c.id)).all()
            print("MERGE updates the matched row and inserts the unmatched row.")
            print("Target rows after MERGE:")
            for row in rows:
                print(row)

    finally:
        operation_error = sys.exc_info()[1]
        cleanup_errors = []

        try:
            for table in reversed(created_tables):
                try:
                    with engine.begin() as conn:
                        table.drop(conn)
                except Exception as exc:
                    cleanup_errors.append((table.name, exc))

            for table_name, error in cleanup_errors:
                print(
                    f"Warning: failed to drop table {table_name}: {error}",
                    file=sys.stderr,
                )

            if cleanup_errors and operation_error is None:
                table_name, error = cleanup_errors[0]
                raise RuntimeError(
                    f"Failed to clean up table {table_name}"
                ) from error

        finally:
            disposal_error = sys.exc_info()[1]
            try:
                engine.dispose()
            except Exception as exc:
                if disposal_error is not None:
                    print(
                        f"Warning: failed to dispose engine: {exc}",
                        file=sys.stderr,
                    )
                else:
                    raise

if __name__ == "__main__":
    main()
