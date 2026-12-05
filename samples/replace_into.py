# samples/replace_into.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Example: replace a row when a primary-key conflict occurs.

WARNING:
    Run this example only against a disposable CUBRID database.
    It creates and drops a uniquely named sample-owned table.

REPLACE INTO deletes the conflicting row and inserts the new row; it is not
an in-place UPDATE.
Install the recommended pure-Python driver with:
    pip install "sqlalchemy-cubrid[pycubrid]"

Set CUBRID_SAMPLE_URL to a disposable CUBRID database URL before running.
"""

import os
from uuid import uuid4

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, select
from sqlalchemy_cubrid import replace

DEFAULT_DB_URL = "cubrid+pycubrid://dba:@127.0.0.1:33000/testdb"
DB_URL = os.environ.get("CUBRID_SAMPLE_URL") or DEFAULT_DB_URL


def main() -> None:
    engine = create_engine(DB_URL)
    table_name = f"sample_replace_into_{uuid4().hex}"
    metadata = MetaData()

    users = Table(
        table_name,
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(50), nullable=False),
    )
    table_created = False

    try:
        with engine.begin() as conn:
            users.create(conn)
            table_created = True

            conn.execute(users.insert().values(id=1, name="Alice"))
            conn.execute(replace(users).values(id=1, name="Bob"))

            rows = conn.execute(select(users)).all()
            print("REPLACE INTO deletes the conflicting row and inserts the new row.")
            print("Rows after REPLACE INTO:")
            for row in rows:
                print(row)

    finally:
        try:
            if table_created:
                with engine.begin() as conn:
                    users.drop(conn)
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
