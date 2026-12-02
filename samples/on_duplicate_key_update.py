#!/usr/bin/env python3
"""Demonstrate CUBRID INSERT ... ON DUPLICATE KEY UPDATE.

This example creates a uniquely named table and removes it after execution.

Requirements:
    pip install "sqlalchemy-cubrid[pycubrid]"

Usage:
    python samples/on_duplicate_key_update.py

    Set CUBRID_SAMPLE_URL to override the default database URL.
"""

from __future__ import annotations

import os
import uuid

from sqlalchemy import Column, Integer, MetaData, String, Table, create_engine, select

from sqlalchemy_cubrid import insert


DEFAULT_DB_URL = "cubrid+pycubrid://dba:@127.0.0.1:33000/testdb"
DB_URL = os.environ.get("CUBRID_SAMPLE_URL") or DEFAULT_DB_URL


def main() -> None:
    engine = create_engine(DB_URL, echo=True)

    metadata = MetaData()
    table_name = f"upsert_sample_{uuid.uuid4().hex[:8]}"

    users = Table(
        table_name,
        metadata,
        Column("id", Integer, primary_key=True),
        Column("name", String(100)),
        Column("email", String(150), unique=True),
    )
    table_created = False

    try:
        with engine.begin() as conn:
            metadata.create_all(conn, checkfirst=False)
            table_created = True

            # First insert: creates a new user.
            stmt = insert(users).values(
                id=1,
                name="Alice",
                email="alice@example.com",
            )
            conn.execute(stmt)
            print("Inserted Alice.")

            # Second insert: same primary key causes a conflict.
            stmt = insert(users).values(
                id=1,
                name="Updated Alice",
                email="alice@example.com",
            )
            stmt = stmt.on_duplicate_key_update(name=stmt.inserted.name)
            conn.execute(stmt)
            print("Updated Alice using ON DUPLICATE KEY UPDATE.")

            # Verify the updated record.
            result = conn.execute(select(users.c.id, users.c.name, users.c.email))

            row = result.one()

            assert (row.id, row.name, row.email) == (
                1,
                "Updated Alice",
                "alice@example.com",
            )

            print(f"id={row.id}, name={row.name}, email={row.email}")
    finally:
        try:
            if table_created:
                with engine.begin() as conn:
                    metadata.drop_all(conn, tables=[users], checkfirst=False)
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
