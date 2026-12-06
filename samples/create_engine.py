# samples/create_engine.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Basic example: create an engine and execute a query.

Install the recommended pure-Python driver with:
    pip install "sqlalchemy-cubrid[pycubrid]"

The default URL matches the disposable local lab in docs/LESSON_PREPARE.md.
To use a different database, set CUBRID_SAMPLE_URL in your shell and keep
real credentials out of committed files.
"""

import os

from sqlalchemy import create_engine, text

DEFAULT_DB_URL = "cubrid+pycubrid://dba@localhost:33000/testdb"


def main() -> None:
    engine = create_engine(os.environ.get("CUBRID_SAMPLE_URL") or DEFAULT_DB_URL)
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1 + 1 AS answer"))
            for row in result:
                print(row)
    finally:
        # Release the pool even when the query fails.
        engine.dispose()


if __name__ == "__main__":
    main()
