# samples/cubrid_datatypes.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Example: create tables with CUBRID-specific data types.

Install the recommended pure-Python driver with:
    pip install "sqlalchemy-cubrid[pycubrid]"

The default URL matches the disposable local lab in docs/LESSON_PREPARE.md.
To use a different database, set CUBRID_SAMPLE_URL in your shell and keep
real credentials out of committed files.

This sample creates persistent users and products tables and leaves them in
place. Run it only against a disposable database, never production.
"""

import os

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine

from sqlalchemy_cubrid import BIGINT, SET, STRING, VARCHAR

DEFAULT_DB_URL = "cubrid+pycubrid://dba@localhost:33000/testdb"

metadata = MetaData()

# Table with standard SQLAlchemy types
users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String(100)),
)

# Table with CUBRID-specific types
products = Table(
    "products",
    metadata,
    Column("id", BIGINT, primary_key=True),
    Column("name", VARCHAR(200)),
    Column("description", STRING),
    Column("tags", SET(VARCHAR(50))),
)


def main() -> None:
    """Create the example tables in the configured CUBRID database."""
    engine = create_engine(os.environ.get("CUBRID_SAMPLE_URL") or DEFAULT_DB_URL)
    try:
        # Create tables (SQLAlchemy 2.0 style)
        metadata.create_all(engine)
    finally:
        # Release the pool even when table creation fails.
        engine.dispose()


if __name__ == "__main__":
    main()
