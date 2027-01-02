# test/test_alembic.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""Tests for Alembic migration support (sqlalchemy_cubrid.alembic_impl).

These tests verify that the CubridImpl class is correctly configured and
is registered with Alembic when the CUBRID dialect module is imported.
"""

from __future__ import annotations

import importlib
import sys
import tomllib
from typing import Any
from unittest import mock

import pytest
import sqlalchemy as sa
from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext

from sqlalchemy_cubrid import types as cubrid_types
from sqlalchemy_cubrid.dialect import CubridDialect

# Older alembic shipped ``autogenerate.compare`` as a package with a ``schema``
# submodule that binds ``inspect``; alembic >=1.9 ships ``compare`` as a single
# module that binds ``inspect`` at module level. Importing the ``compare``
# package does not necessarily import the ``schema`` submodule, so probe for it
# explicitly (``hasattr`` can mis-detect) and resolve the correct mock.patch
# target for whichever layout is installed so the tests do not raise
# ModuleNotFoundError (#323).
try:
    import alembic.autogenerate.compare.schema  # noqa: F401

    _COMPARE_INSPECT_TARGET = "alembic.autogenerate.compare.schema.inspect"
except ImportError:
    _COMPARE_INSPECT_TARGET = "alembic.autogenerate.compare.inspect"


def _load_pyproject():
    """Load pyproject.toml."""
    import pathlib

    pyproject = pathlib.Path(__file__).resolve().parent.parent / "pyproject.toml"
    with open(pyproject, "rb") as f:
        return tomllib.load(f)


class _AutogenContext:
    def __init__(self):
        self.imports: set[str] = set()


def test_unique_index_requires_live_connection_for_fk_guard():
    from sqlalchemy_cubrid.alembic_impl import CubridImpl

    table = sa.Table("child", sa.MetaData(), sa.Column("parent_id", sa.Integer))
    index = sa.Index("ux_child_parent", table.c.parent_id, unique=True)
    impl = object.__new__(CubridImpl)
    impl.connection = None
    impl.as_sql = False

    with pytest.raises(sa.exc.CompileError, match="live connection"):
        impl.create_index(index)


def test_unique_index_offline_mock_connection_raises_compile_error():
    """#861: --sql mode has a MockConnection, which cannot be inspected."""
    from sqlalchemy_cubrid.alembic_impl import CubridImpl

    table = sa.Table("child", sa.MetaData(), sa.Column("parent_id", sa.Integer))
    index = sa.Index("ux_child_parent", table.c.parent_id, unique=True)
    impl = object.__new__(CubridImpl)
    impl.connection = sa.create_mock_engine("cubrid://", lambda *a, **k: None)
    impl.as_sql = True

    with pytest.raises(sa.exc.CompileError, match="live connection"):
        impl.create_index(index)


class _FakeForeignKeyInspector:
    def __init__(self, fks: list[dict[str, Any]]):
        self.fks = fks
        self.calls: list[tuple[str, Any]] = []

    def get_foreign_keys(self, table_name: str, schema: Any = None) -> list[dict[str, Any]]:
        self.calls.append((table_name, schema))
        return self.fks


def _unique_index_impl(
    monkeypatch: pytest.MonkeyPatch, fks: list[dict[str, Any]], *, unique: bool = True
):
    from alembic.ddl.impl import DefaultImpl
    from sqlalchemy_cubrid.alembic_impl import CubridImpl

    insp = _FakeForeignKeyInspector(fks)
    monkeypatch.setattr(sa, "inspect", lambda connection: insp)
    emitted: list[Any] = []
    monkeypatch.setattr(
        DefaultImpl, "_exec", lambda self, element, *a, **k: emitted.append(element)
    )
    impl = object.__new__(CubridImpl)
    impl.connection = object()
    impl.as_sql = False
    return impl, insp, emitted


@pytest.mark.parametrize(
    ("columns", "fks", "hint"),
    [
        (
            ["parent_id"],
            [{"constrained_columns": ["parent_id"]}],
            "Declare the column with unique=True",
        ),
        (
            ["parent_id", "tenant_id"],
            [{"constrained_columns": ["parent_id", "tenant_id"]}],
            r"Use a table-level UniqueConstraint\(parent_id, tenant_id\)",
        ),
    ],
    ids=["single-column-fk", "multi-column-fk"],
)
def test_unique_index_on_fk_columns_raises_with_hint(
    monkeypatch: pytest.MonkeyPatch, columns: list[str], fks: list[dict[str, Any]], hint: str
) -> None:
    impl, insp, emitted = _unique_index_impl(monkeypatch, fks)
    table = sa.Table("child", sa.MetaData(), *(sa.Column(c, sa.Integer) for c in columns))
    index = sa.Index("ux_child_fk", *(table.c[c] for c in columns), unique=True)

    with pytest.raises(sa.exc.CompileError, match=hint):
        impl.create_index(index)
    assert insp.calls == [("child", None)]
    assert emitted == []


@pytest.mark.parametrize(
    ("index_columns", "fk_columns"),
    [
        (["parent_id"], ["other_id"]),
        (["parent_id", "tenant_id"], ["tenant_id", "parent_id"]),
    ],
    ids=["other-columns", "reordered-columns"],
)
def test_unique_index_on_non_matching_fk_passes_through(
    monkeypatch: pytest.MonkeyPatch, index_columns: list[str], fk_columns: list[str]
) -> None:
    impl, insp, emitted = _unique_index_impl(monkeypatch, [{"constrained_columns": fk_columns}])
    all_columns = sorted(set(index_columns) | set(fk_columns))
    table = sa.Table("child", sa.MetaData(), *(sa.Column(c, sa.Integer) for c in all_columns))
    index = sa.Index("ux_child", *(table.c[c] for c in index_columns), unique=True)

    impl.create_index(index)
    assert insp.calls == [("child", None)]
    assert len(emitted) == 1
    assert isinstance(emitted[0], sa.schema.CreateIndex)
    assert emitted[0].element is index


def test_non_unique_index_does_not_inspect_foreign_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    impl, insp, emitted = _unique_index_impl(monkeypatch, [])
    monkeypatch.setattr(
        sa,
        "inspect",
        lambda connection: pytest.fail("non-unique index must not inspect foreign keys"),
    )
    table = sa.Table("child", sa.MetaData(), sa.Column("parent_id", sa.Integer))
    index = sa.Index("ix_child_parent", table.c.parent_id, unique=False)

    impl.create_index(index)
    assert insp.calls == []
    assert len(emitted) == 1
    assert isinstance(emitted[0], sa.schema.CreateIndex)
    assert emitted[0].element is index


def test_unique_create_index_in_offline_migration_raises_compile_error():
    """#861: ``alembic upgrade --sql`` gets the documented CompileError."""
    import io

    from alembic.migration import MigrationContext
    from alembic.operations import Operations

    buf = io.StringIO()
    ctx = MigrationContext.configure(
        dialect_name="cubrid", opts={"as_sql": True, "output_buffer": buf}
    )
    with pytest.raises(sa.exc.CompileError, match="live connection"):
        Operations(ctx).create_index("ux_child_parent", "child", ["parent_id"], unique=True)
    Operations(ctx).create_index("ix_child_parent", "child", ["parent_id"])
    assert "CREATE INDEX ix_child_parent ON child (parent_id)" in buf.getvalue()


class _MockInspector:
    def __init__(self, bind, tables):
        self.bind = bind
        self.dialect = bind.dialect
        self.info_cache = {}
        self._tables = tables

    def _table(self, table_name):
        return self._tables[table_name]

    def get_table_names(self, schema=None):
        return list(self._tables)

    def get_columns(self, table_name, schema=None, **kw):
        return self._table(table_name)["columns"]

    def get_pk_constraint(self, table_name, schema=None, **kw):
        return self._table(table_name).get(
            "pk_constraint", {"name": None, "constrained_columns": []}
        )

    def get_foreign_keys(self, table_name, schema=None, **kw):
        return self._table(table_name).get("foreign_keys", [])

    def get_indexes(self, table_name, schema=None, **kw):
        return self._table(table_name).get("indexes", [])

    def get_unique_constraints(self, table_name, schema=None, **kw):
        return self._table(table_name).get("unique_constraints", [])

    def get_table_comment(self, table_name, schema=None, **kw):
        return self._table(table_name).get("table_comment", {"text": None})

    def get_check_constraints(self, table_name, schema=None, **kw):
        return []

    def get_table_options(self, table_name, schema=None, **kw):
        return {}

    def _get_multi(self, method_name, schema=None, filter_names=None):
        names = filter_names or list(self._tables)
        method = getattr(self, method_name)
        return {(schema, name): method(name, schema=schema) for name in names}

    def get_multi_columns(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_columns", schema=schema, filter_names=filter_names)

    def get_multi_pk_constraint(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_pk_constraint", schema=schema, filter_names=filter_names)

    def get_multi_foreign_keys(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_foreign_keys", schema=schema, filter_names=filter_names)

    def get_multi_indexes(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_indexes", schema=schema, filter_names=filter_names)

    def get_multi_unique_constraints(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_unique_constraints", schema=schema, filter_names=filter_names)

    def get_multi_table_comment(self, schema=None, filter_names=None, **kw):
        return self._get_multi("get_table_comment", schema=schema, filter_names=filter_names)

    def get_multi_check_constraints(self, schema=None, filter_names=None, **kw):
        return {(schema, name): [] for name in (filter_names or list(self._tables))}

    def get_multi_table_options(self, schema=None, filter_names=None, **kw):
        return {(schema, name): {} for name in (filter_names or list(self._tables))}

    def reflect_table(self, table, include_columns=None, resolve_fks=False, _reflect_info=None):
        table_data = self._table(table.name)

        for column in table_data["columns"]:
            table.append_column(
                sa.Column(
                    column["name"],
                    column["type"],
                    nullable=column.get("nullable", True),
                    comment=column.get("comment"),
                )
            )

        pk_constraint = table_data.get("pk_constraint")
        if pk_constraint and pk_constraint.get("constrained_columns"):
            table.append_constraint(
                sa.PrimaryKeyConstraint(
                    *[table.c[name] for name in pk_constraint["constrained_columns"]],
                    name=pk_constraint.get("name"),
                )
            )

        for unique_constraint in table_data.get("unique_constraints", []):
            table.append_constraint(
                sa.UniqueConstraint(
                    *[table.c[name] for name in unique_constraint["column_names"]],
                    name=unique_constraint.get("name"),
                )
            )

        for foreign_key in table_data.get("foreign_keys", []):
            referred_schema = foreign_key.get("referred_schema")
            referred_table = foreign_key["referred_table"]
            table_name = (
                f"{referred_schema}.{referred_table}" if referred_schema else referred_table
            )
            table.append_constraint(
                sa.ForeignKeyConstraint(
                    [table.c[name] for name in foreign_key["constrained_columns"]],
                    [f"{table_name}.{name}" for name in foreign_key["referred_columns"]],
                    name=foreign_key.get("name"),
                )
            )

        table.comment = table_data.get("table_comment", {}).get("text")


class TestCubridImpl:
    """Tests for the CubridImpl Alembic implementation class."""

    def test_import(self):
        """CubridImpl can be imported from the alembic_impl module."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert CubridImpl is not None

    def test_dialect_name(self):
        """CubridImpl.__dialect__ is set to 'cubrid'."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert CubridImpl.__dialect__ == "cubrid"

    def test_transactional_ddl_true(self):
        """CUBRID DDL is rolled back with the transaction (#503).

        Only client autocommit commits DDL early, and the dialect turns it
        off, so Alembic may run the whole upgrade in one transaction.
        """
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert CubridImpl.transactional_ddl is True

    def test_offline_sql_has_commit_but_no_begin(self):
        """``--sql`` output must run in csql, which rejects ``BEGIN`` (#503)."""
        import io

        from alembic.operations import Operations

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        buf = io.StringIO()
        context = MigrationContext.configure(
            dialect_name="cubrid",
            opts={"as_sql": True, "output_buffer": buf},
        )
        assert isinstance(context.impl, CubridImpl)
        assert context.impl.transactional_ddl is True
        with context.begin_transaction():
            Operations(context).create_table("t503", sa.Column("id", sa.Integer))

        lines = [ln.strip().upper() for ln in buf.getvalue().splitlines() if ln.strip()]
        assert "CREATE TABLE T503 (" in lines
        assert "BEGIN;" not in lines
        assert lines[-1] == "COMMIT;"

    def test_offline_sql_drop_index_names_table(self):
        """``op.drop_index`` in ``--sql`` mode emits ``DROP INDEX ... ON <table>`` (#533)."""
        import io

        from alembic.operations import Operations

        buf = io.StringIO()
        context = MigrationContext.configure(
            dialect_name="cubrid",
            opts={"as_sql": True, "output_buffer": buf},
        )
        with context.begin_transaction():
            Operations(context).drop_index("ix_users_email", table_name="users")

        lines = [ln.strip() for ln in buf.getvalue().splitlines() if ln.strip()]
        assert "DROP INDEX ix_users_email ON users;" in lines

    def test_offline_sql_drop_index_if_exists_rejected(self):
        """CUBRID has no DROP INDEX IF EXISTS, so the op fails at compile time (#533)."""
        import io

        import inspect

        from alembic.operations import Operations

        if "if_exists" not in inspect.signature(Operations.drop_index).parameters:
            pytest.skip("drop_index(if_exists=...) needs Alembic 1.12+")
        context = MigrationContext.configure(
            dialect_name="cubrid",
            opts={"as_sql": True, "output_buffer": io.StringIO()},
        )
        with pytest.raises(sa.exc.CompileError, match="DROP INDEX IF EXISTS"):
            Operations(context).drop_index("ix_users_email", table_name="users", if_exists=True)

    def test_offline_sql_create_index_if_not_exists_rejected(self):
        """CUBRID has no CREATE INDEX IF NOT EXISTS, so the op fails at compile time (#540)."""
        import io

        import inspect

        from alembic.operations import Operations

        if "if_not_exists" not in inspect.signature(Operations.create_index).parameters:
            pytest.skip("create_index(if_not_exists=...) needs Alembic 1.12+")
        context = MigrationContext.configure(
            dialect_name="cubrid",
            opts={"as_sql": True, "output_buffer": io.StringIO()},
        )
        with pytest.raises(sa.exc.CompileError, match="CREATE INDEX IF NOT EXISTS"):
            Operations(context).create_index(
                "ix_users_email", "users", ["email"], if_not_exists=True
            )

    def test_offline_sql_drop_index_without_table_name_rejected(self):
        """Alembic's ``no_table`` placeholder must not reach the SQL (#533)."""
        import io

        from alembic.operations import Operations

        buf = io.StringIO()
        context = MigrationContext.configure(
            dialect_name="cubrid",
            opts={"as_sql": True, "output_buffer": buf},
        )
        with pytest.raises(sa.exc.CompileError, match="pass table_name"):
            Operations(context).drop_index("ix_users_email")
        assert "no_table" not in buf.getvalue()

    def test_subclass_of_default_impl(self):
        """CubridImpl inherits from alembic.ddl.impl.DefaultImpl."""
        from alembic.ddl.impl import DefaultImpl

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert issubclass(CubridImpl, DefaultImpl)

    def test_class_registered_in_impl_registry(self):
        """Alembic's DefaultImpl registry should know about 'cubrid'."""
        from alembic.ddl.impl import _impls

        # Import triggers class registration via metaclass
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        # _impls is the internal registry keyed by dialect name
        assert "cubrid" in _impls
        assert _impls["cubrid"] is CubridImpl

    def test_no_alembic_ddl_entry_point(self):
        """Alembic never reads an ``alembic.ddl`` entry-point group (#504).

        Registration happens through the ``alembic.plugins`` entry point or
        the dialect module, so a dead entry point must not come back.
        """
        config = _load_pyproject()

        assert "alembic.ddl" not in config["project"]["entry-points"]

    def test_dialect_module_registers_impl(self):
        """Alembic finds CubridImpl for the CUBRID dialect (#504).

        The dialect module or, on Alembic 1.18+, the ``alembic.plugins``
        entry point registers it (#595); test_alembic_registration.py and
        test_alembic_plugin.py check each path in a fresh interpreter.
        """
        from alembic.ddl.impl import DefaultImpl

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert DefaultImpl.get_by_dialect(CubridDialect()) is CubridImpl

    def test_optional_dependency_declared(self):
        """Verify the [alembic] optional dependency is declared in pyproject.toml."""
        config = _load_pyproject()

        optional_deps = config["project"]["optional-dependencies"]
        assert "alembic" in optional_deps
        assert any("alembic" in dep for dep in optional_deps["alembic"])

    @staticmethod
    def _capture_alter_column_sql(**kwargs: Any) -> str:
        """Route ``alter_column`` through CubridImpl and compile the emitted DDL.

        ``_exec`` is patched to capture the DDL construct instead of running it
        against a live connection, then the construct is compiled with the
        CUBRID dialect so we assert on the *actual* SQL CUBRID would receive.
        """
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        captured: list[Any] = []
        with mock.patch.object(
            CubridImpl, "_exec", side_effect=lambda element, *a, **k: captured.append(element)
        ):
            impl.alter_column(**kwargs)
        assert len(captured) == 1
        return str(captured[0].compile(dialect=CubridDialect())).strip()

    def test_alter_column_type_emits_modify(self):
        """A type-only change emits native ``ALTER TABLE ... MODIFY``.

        CUBRID has supported in-place column type changes for years; the old
        NotImplementedError was wrong (see cubrid-lab/sqlalchemy-cubrid#305).
        """
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="age",
            type_=sa.BigInteger(),
        )
        assert sql == "ALTER TABLE users MODIFY age BIGINT"

    def test_alter_column_type_reconstructs_existing_attributes(self):
        """MODIFY restates the whole column, so existing_* metadata is preserved."""
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="age",
            type_=sa.BigInteger(),
            existing_nullable=False,
            existing_server_default="0",
        )
        assert sql == "ALTER TABLE users MODIFY age BIGINT NOT NULL DEFAULT '0'"

    def test_alter_column_rename_emits_rename_column(self):
        """A rename-only change emits native ``ALTER TABLE ... RENAME COLUMN``."""
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="old_name",
            name="new_name",
        )
        assert sql == "ALTER TABLE users RENAME COLUMN old_name TO new_name"

    def test_alter_column_rename_and_type_emits_change(self):
        """A combined rename + type change emits native ``ALTER TABLE ... CHANGE``."""
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="age",
            name="years",
            type_=sa.BigInteger(),
            existing_nullable=True,
        )
        assert sql == "ALTER TABLE users CHANGE age years BIGINT"

    def test_alter_column_type_preserves_existing_comment(self):
        """MODIFY restates the column, so an existing COMMENT is re-emitted."""
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="age",
            type_=sa.BigInteger(),
            existing_comment="age in years",
        )
        assert sql == "ALTER TABLE users MODIFY age BIGINT COMMENT 'age in years'"

    def test_alter_column_type_explicit_default_removal(self):
        """Passing ``server_default=None`` drops the default even if one existed.

        Because CUBRID MODIFY restates the whole column, an explicit
        ``server_default=None`` must win over ``existing_server_default`` so
        callers can intentionally remove a default.
        """
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="age",
            type_=sa.BigInteger(),
            server_default=None,
            existing_server_default="0",
        )
        assert sql == "ALTER TABLE users MODIFY age BIGINT DEFAULT NULL"

    def test_modify_column_requires_type(self):
        """The DDL element guards against a missing column type."""
        from sqlalchemy_cubrid.alembic_impl import CubridModifyColumn

        with pytest.raises(ValueError, match="requires the column type"):
            CubridModifyColumn("users", "age", type_=None)

    # #861: CUBRID has no ALTER COLUMN SET/DROP NOT NULL, DROP DEFAULT or
    # COMMENT ON COLUMN; these changes need a CUBRID-specific statement.

    def test_alter_column_nullable_emits_modify(self):
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="email",
            nullable=False,
            existing_type=sa.String(50),
            existing_server_default="x",
            existing_comment="mail",
        )
        assert (
            sql == "ALTER TABLE users MODIFY email VARCHAR(50) NOT NULL DEFAULT 'x' COMMENT 'mail'"
        )

    def test_alter_column_nullable_true_is_explicit(self):
        """CUBRID 11.4 keeps NOT NULL unless MODIFY says NULL."""
        sql = self._capture_alter_column_sql(
            table_name="users", column_name="email", nullable=True, existing_type=sa.Integer()
        )
        assert sql == "ALTER TABLE users MODIFY email INTEGER NULL"

    def test_alter_column_nullable_without_type_raises(self):
        with pytest.raises(ValueError, match="requires the column type"):
            self._capture_alter_column_sql(table_name="users", column_name="email", nullable=False)

    def test_alter_column_comment_emits_modify(self):
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="email",
            comment="new it's",
            existing_type=sa.Integer(),
            existing_nullable=False,
        )
        assert sql == "ALTER TABLE users MODIFY email INTEGER NOT NULL COMMENT 'new it''s'"

    def test_alter_column_comment_removal_is_explicit(self):
        """CUBRID 11.4 keeps a comment unless MODIFY gives an empty one."""
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="email",
            comment=None,
            existing_type=sa.Integer(),
            existing_comment="old",
        )
        assert sql == "ALTER TABLE users MODIFY email INTEGER COMMENT ''"

    def test_alter_column_rename_and_nullable_emits_change(self):
        sql = self._capture_alter_column_sql(
            table_name="users",
            column_name="email",
            name="mail",
            nullable=False,
            existing_type=sa.Integer(),
        )
        assert sql == "ALTER TABLE users CHANGE email mail INTEGER NOT NULL"

    def test_alter_column_drop_default_sets_null(self):
        sql = self._capture_alter_column_sql(
            table_name="users", column_name="email", server_default=None
        )
        assert sql == "ALTER TABLE users ALTER COLUMN email SET DEFAULT NULL"

    def test_alter_column_rename_then_drop_default(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        captured: list[Any] = []
        with mock.patch.object(
            CubridImpl, "_exec", side_effect=lambda element, *a, **k: captured.append(element)
        ):
            impl.alter_column("users", "email", name="mail", server_default=None)
        assert [str(e.compile(dialect=CubridDialect())).strip() for e in captured] == [
            "ALTER TABLE users RENAME COLUMN email TO mail",
            "ALTER TABLE users ALTER COLUMN mail SET DEFAULT NULL",
        ]

    @staticmethod
    def _capture_all(**kwargs: Any) -> list[str]:
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        captured: list[Any] = []
        with mock.patch.object(
            CubridImpl, "_exec", side_effect=lambda element, *a, **k: captured.append(element)
        ):
            impl.alter_column(**kwargs)
        return [str(e.compile(dialect=CubridDialect())).strip() for e in captured]

    def test_alter_column_nullable_true_when_already_nullable_is_omitted(self):
        """From 11.2 an explicit NULL on a nullable column is error -709."""
        assert self._capture_all(
            table_name="users",
            column_name="email",
            nullable=True,
            existing_type=sa.Integer(),
            existing_nullable=True,
        ) == ["ALTER TABLE users MODIFY email INTEGER"]

    def test_alter_column_drop_default_of_not_null_column_uses_two_steps(self):
        """A NOT NULL column cannot get DEFAULT NULL; drop it while nullable."""
        assert self._capture_all(
            table_name="users",
            column_name="email",
            server_default=None,
            existing_type=sa.Integer(),
            existing_nullable=False,
            existing_server_default="5",
            existing_comment="mail",
        ) == [
            "ALTER TABLE users MODIFY email INTEGER NULL DEFAULT NULL COMMENT 'mail'",
            "ALTER TABLE users MODIFY email INTEGER NOT NULL COMMENT 'mail'",
        ]

    def test_alter_column_drop_default_with_new_not_null_uses_two_steps(self):
        assert self._capture_all(
            table_name="users",
            column_name="email",
            name="mail",
            nullable=False,
            server_default=None,
            existing_type=sa.Integer(),
            existing_nullable=True,
            existing_server_default="5",
        ) == [
            "ALTER TABLE users CHANGE email mail INTEGER DEFAULT NULL",
            "ALTER TABLE users MODIFY mail INTEGER NOT NULL",
        ]

    def test_alter_column_existing_no_default_is_not_restated(self):
        assert self._capture_all(
            table_name="users",
            column_name="email",
            nullable=False,
            existing_type=sa.Integer(),
            existing_server_default=None,
        ) == ["ALTER TABLE users MODIFY email INTEGER NOT NULL"]

    def test_alter_column_set_default_delegates(self):
        from alembic.ddl.impl import DefaultImpl

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)

        with mock.patch.object(DefaultImpl, "alter_column", return_value=None) as mocked:
            impl.alter_column("users", "email", server_default="'x'")

        mocked.assert_called_once_with("users", "email", server_default="'x'", type_=None)


class TestAlembicImportError:
    """Test that a clear error is raised when alembic is not installed."""

    def test_import_error_without_alembic(self):
        """If alembic is not installed, importing alembic_impl raises ImportError."""
        # Remove alembic_impl from cache so we can re-import it
        module_key = "sqlalchemy_cubrid.alembic_impl"
        saved = sys.modules.pop(module_key, None)

        try:
            with mock.patch.dict(
                sys.modules,
                {"alembic": None, "alembic.ddl": None, "alembic.ddl.impl": None},
            ):
                # Force re-import
                if module_key in sys.modules:
                    del sys.modules[module_key]
                with pytest.raises(ImportError, match="Alembic is required"):
                    importlib.import_module(module_key)
        finally:
            # Restore
            if saved is not None:
                sys.modules[module_key] = saved
            elif module_key in sys.modules:
                del sys.modules[module_key]


class TestCubridImplAutogenerate:
    def test_render_type_set_multiset_sequence_with_strings(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        set_render = impl.render_type(cubrid_types.SET("A", "b"), autogen_context)
        multiset_render = impl.render_type(cubrid_types.MULTISET("x", "y"), autogen_context)
        sequence_render = impl.render_type(cubrid_types.SEQUENCE("f", "s"), autogen_context)

        assert set_render == "cubrid_types.SET('A', 'b')"
        assert multiset_render == "cubrid_types.MULTISET('x', 'y')"
        assert sequence_render == "cubrid_types.SEQUENCE('f', 's')"
        assert autogen_context.imports == {
            "from sqlalchemy_cubrid import types as cubrid_types",
        }

    def test_render_type_collection_with_typeengine_values(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        rendered = impl.render_type(cubrid_types.SET(sa.String(), sa.Integer()), autogen_context)

        assert rendered == "cubrid_types.SET(sa.String(), sa.Integer())"
        assert "from sqlalchemy_cubrid import types as cubrid_types" in autogen_context.imports
        assert "import sqlalchemy as sa" in autogen_context.imports

    def test_render_type_collection_preserves_type_args(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        rendered = impl.render_type(
            cubrid_types.SET(sa.String(50), sa.Numeric(10, 2)), autogen_context
        )

        assert (
            rendered == "cubrid_types.SET(sa.String(length=50), sa.Numeric(precision=10, scale=2))"
        )
        assert "import sqlalchemy as sa" in autogen_context.imports

    @pytest.mark.parametrize(
        ("collection", "expected"),
        [
            (
                cubrid_types.MULTISET(cubrid_types.MONETARY()),
                "cubrid_types.MULTISET(cubrid_types.MONETARY())",
            ),
            (
                cubrid_types.SEQUENCE(cubrid_types.BIT(8), cubrid_types.BIT(8, varying=True)),
                "cubrid_types.SEQUENCE(cubrid_types.BIT(length=8), "
                "cubrid_types.BIT(length=8, varying=True))",
            ),
            (
                cubrid_types.SET(cubrid_types.STRING(), cubrid_types.VARCHAR(10), sa.Integer()),
                "cubrid_types.SET(cubrid_types.STRING(), cubrid_types.VARCHAR(length=10), "
                "sa.Integer())",
            ),
            (
                cubrid_types.SET(cubrid_types.TIMESTAMPTZ(), cubrid_types.DATETIMELTZ()),
                "cubrid_types.SET(cubrid_types.TIMESTAMPTZ(), cubrid_types.DATETIMELTZ())",
            ),
        ],
    )
    def test_render_type_cubrid_member_types_use_dialect_prefix(self, collection, expected):
        """#868: dialect member types are not in ``sa``; the rendered code must import."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        rendered = impl.render_type(collection, autogen_context)

        assert rendered == expected
        namespace: dict[str, Any] = {}
        for line in sorted(autogen_context.imports):
            exec(line, namespace)  # noqa: S102 - the rendered migration imports
        rebuilt = eval(rendered, namespace)  # noqa: S307 - the rendered migration code
        assert type(rebuilt) is type(collection)
        assert repr(rebuilt) == repr(collection)

    @staticmethod
    def _public_dialect_member_types() -> list[Any]:
        members = []
        for name in dir(cubrid_types):
            cls = getattr(cubrid_types, name)
            if (
                name.startswith("_")
                or not isinstance(cls, type)
                or not issubclass(cls, sa.types.TypeEngine)
                or cls.__module__ != "sqlalchemy_cubrid.types"
                or name in {"SET", "MULTISET", "SEQUENCE", "JSONIndexType", "JSONPathType"}
            ):
                continue
            members.append(cls("a", "it's") if name == "ENUM" else cls())
        return members

    def test_render_type_every_public_dialect_member_type_rebuilds(self):
        """#868: each public dialect type, as a member, renders to code that imports."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        members = self._public_dialect_member_types()
        names = {type(member).__name__ for member in members}
        assert {"ENUM", "OBJECT", "MONETARY", "BIT", "STRING", "VARCHAR", "JSON"} <= names
        impl = object.__new__(CubridImpl)
        for member in members:
            autogen_context = _AutogenContext()
            rendered = impl.render_type(cubrid_types.SET(member), autogen_context)
            assert isinstance(rendered, str)
            assert f"cubrid_types.{type(member).__name__}(" in rendered
            namespace: dict[str, Any] = {}
            for line in sorted(autogen_context.imports):
                exec(line, namespace)  # noqa: S102 - the rendered migration imports
            rebuilt = eval(rendered, namespace)  # noqa: S307 - the rendered migration code
            (rebuilt_member,) = rebuilt._ddl_values
            assert type(rebuilt_member) is type(member)
            assert repr(rebuilt_member) == repr(member)

    def test_render_type_non_cubrid_type_returns_false(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        assert impl.render_type(sa.String(), autogen_context) is False
        assert autogen_context.imports == set()

    def test_compare_type_set_same_values_different_order(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.SET(" A ", "B"))
        metadata_column = sa.Column("v", cubrid_types.SET("b", "a"))

        assert impl.compare_type(inspector_column, metadata_column) is False

    def test_compare_type_set_different_values(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.SET("a", "b"))
        metadata_column = sa.Column("v", cubrid_types.SET("a", "c"))

        assert impl.compare_type(inspector_column, metadata_column) is True

    def test_compare_type_sequence_order_matters(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.SEQUENCE("a", "b"))
        metadata_column = sa.Column("v", cubrid_types.SEQUENCE("b", "a"))

        assert impl.compare_type(inspector_column, metadata_column) is True

    def test_compare_type_delegates_to_super_for_non_collection(self):
        from alembic.ddl.impl import DefaultImpl

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", sa.String())
        metadata_column = sa.Column("v", sa.String())

        with mock.patch.object(DefaultImpl, "compare_type", return_value=True) as mock_super:
            result = impl.compare_type(inspector_column, metadata_column)

        assert result is True
        mock_super.assert_called_once_with(inspector_column, metadata_column)

    def test_normalize_collection_value_typeengine(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        result = CubridImpl._normalize_collection_value(sa.String())
        assert result == "string()"

    def test_normalize_collection_value_non_string_non_type(self):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        result = CubridImpl._normalize_collection_value(42)
        assert result == "42"

    def test_render_type_cubrid_non_collection_returns_false(self):
        """CUBRID types that are NOT collections (e.g., MONETARY) return False."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        assert impl.render_type(cubrid_types.MONETARY(), autogen_context) is False
        assert autogen_context.imports == set()

    def test_render_type_collection_with_non_string_non_type_values(self):
        """Values that are neither str nor TypeEngine use repr()."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        autogen_context = _AutogenContext()

        rendered = impl.render_type(cubrid_types.SET(42, 3.14), autogen_context)
        assert rendered == "cubrid_types.SET(42, 3.14)"

    def test_compare_type_collection_vs_non_collection(self):
        """When one type is collection and the other is not, they differ."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.SET("a"))
        metadata_column = sa.Column("v", sa.String())

        assert impl.compare_type(inspector_column, metadata_column) is True

    def test_compare_type_different_collection_names(self):
        """SET vs MULTISET with same values should still differ."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.SET("a", "b"))
        metadata_column = sa.Column("v", cubrid_types.MULTISET("a", "b"))

        assert impl.compare_type(inspector_column, metadata_column) is True

    def test_compare_type_text_vs_varchar_max_no_diff(self):
        """Text() vs VARCHAR(1073741823) must NOT be reported as a type change.

        See cubrid-lab/sqlalchemy-cubrid#120 — CUBRID stores Text/CLOB/STRING
        as VARCHAR(1073741823) so reflection round-trips trip Alembic's
        default compare_type.
        """
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.VARCHAR(1073741823))
        for metadata_type in (
            sa.Text(),
            sa.UnicodeText(),
            cubrid_types.CLOB(),
            cubrid_types.STRING(),
        ):
            metadata_column = sa.Column("v", metadata_type)
            assert impl.compare_type(inspector_column, metadata_column) is False
            # Reverse direction must also hold.
            assert impl.compare_type(metadata_column, inspector_column) is False

    def test_compare_type_varchar_max_vs_string_no_length_no_diff(self):
        """Plain String() (no length) maps to VARCHAR(max) on CUBRID."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.VARCHAR(1073741823))
        metadata_column = sa.Column("v", sa.String())
        assert impl.compare_type(inspector_column, metadata_column) is False

    @pytest.mark.parametrize(
        "metadata_type",
        [sa.String(10), sa.Unicode(10), sa.String(1073741822)],
        ids=["String(10)", "Unicode(10)", "String(1073741822)"],
    )
    def test_compare_type_string_with_length_vs_varchar_max_is_diff(self, metadata_type):
        """#544: generic String(n) is not the dialect's unbounded STRING."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        impl.dialect = CubridDialect()
        inspector_column = sa.Column("v", cubrid_types.VARCHAR(1073741823))
        metadata_column = sa.Column("v", metadata_type)
        assert impl._is_unbounded_string_match(inspector_column.type, metadata_type) is False
        assert impl.compare_type(inspector_column, metadata_column) is True
        assert impl.compare_type(metadata_column, inspector_column) is True

    def test_compare_type_cubrid_string_with_length_vs_varchar_max_no_diff(self):
        """#544: the dialect STRING always compiles to STRING, whatever its length."""
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.VARCHAR(1073741823))
        metadata_column = sa.Column("v", cubrid_types.STRING(10))
        assert impl.compare_type(inspector_column, metadata_column) is False

    def test_compare_type_varchar_bounded_still_compared(self):
        """VARCHAR(100) vs Text() must still be detected as a real diff."""
        from alembic.ddl.impl import DefaultImpl

        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        inspector_column = sa.Column("v", cubrid_types.VARCHAR(100))
        metadata_column = sa.Column("v", sa.Text())
        with mock.patch.object(DefaultImpl, "compare_type", return_value=True) as m:
            result = impl.compare_type(inspector_column, metadata_column)
        assert result is True
        m.assert_called_once()


class TestAutogenerateRegression:
    @staticmethod
    def _make_connection():
        connection = mock.Mock()
        dialect = CubridDialect()
        dialect.supports_comments = True
        connection.dialect = dialect
        connection.engine = mock.Mock()
        connection.execute.return_value = []
        return connection

    def _compare_metadata(
        self,
        metadata,
        reflected_schema,
        *,
        compare_type: bool | Any = True,
    ):
        import sqlalchemy_cubrid.alembic_impl  # noqa: F401

        connection = self._make_connection()
        inspector = _MockInspector(connection, reflected_schema)

        with (
            mock.patch("alembic.autogenerate.api.inspect", return_value=inspector),
            mock.patch(_COMPARE_INSPECT_TARGET, return_value=inspector),
        ):
            context = MigrationContext.configure(
                connection=connection,
                opts={"compare_type": compare_type},
            )
            return compare_metadata(context, metadata)

    def _assert_empty_diff_twice(
        self,
        metadata,
        reflected_schema,
        *,
        compare_type: bool | Any = True,
    ):
        assert self._compare_metadata(metadata, reflected_schema, compare_type=compare_type) == []
        assert self._compare_metadata(metadata, reflected_schema, compare_type=compare_type) == []

    @staticmethod
    def _compare_type_with_collection_alias(
        migration_context,
        inspector_column,
        metadata_column,
        inspector_type,
        metadata_type,
    ):
        if (
            isinstance(inspector_type, cubrid_types.SET)
            and isinstance(metadata_type, cubrid_types.SET)
            and len(getattr(inspector_type, "_ddl_values", ())) == 1
            and isinstance(inspector_type._ddl_values[0], sa.types.TypeEngine)
            and all(isinstance(value, str) for value in getattr(metadata_type, "_ddl_values", ()))
        ):
            return False

        return migration_context.impl.compare_type(inspector_column, metadata_column)

    def test_compare_metadata_no_diffs_for_representative_schema(self):
        metadata = sa.MetaData()

        sa.Table(
            "accounts",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
            sa.Column("name", cubrid_types.VARCHAR(255), nullable=False),
            sa.Column("age", sa.Integer),
        )
        sa.Table(
            "tag_sets",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("tags", cubrid_types.SET(cubrid_types.VARCHAR(100))),
            sa.Column("scores", cubrid_types.MULTISET(sa.Integer())),
            sa.Column("aliases", cubrid_types.SEQUENCE(cubrid_types.VARCHAR(50))),
        )
        sa.Table(
            "profiles",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("account_id", sa.Integer, sa.ForeignKey("accounts.id"), nullable=False),
        )
        sa.Table(
            "email_registry",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("email", cubrid_types.VARCHAR(255), nullable=False),
            sa.UniqueConstraint("email", name="uq_email_registry_email"),
        )
        sa.Table(
            "documented",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True, comment="Primary key"),
            sa.Column("label", cubrid_types.VARCHAR(100), comment="Display label"),
            comment="Representative comments",
        )
        sa.Table(
            "json_docs",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("payload", cubrid_types.JSON()),
        )

        reflected_schema = {
            "accounts": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False, "autoincrement": True},
                    {"name": "name", "type": cubrid_types.VARCHAR(255), "nullable": False},
                    {"name": "age", "type": sa.Integer(), "nullable": True},
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
            },
            "tag_sets": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False},
                    {"name": "tags", "type": cubrid_types.SET(cubrid_types.VARCHAR(100))},
                    {"name": "scores", "type": cubrid_types.MULTISET(sa.Integer())},
                    {"name": "aliases", "type": cubrid_types.SEQUENCE(cubrid_types.VARCHAR(50))},
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
            },
            "profiles": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False},
                    {"name": "account_id", "type": sa.Integer(), "nullable": False},
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
                "foreign_keys": [
                    {
                        "name": "fk_profiles_account_id_accounts",
                        "constrained_columns": ["account_id"],
                        "referred_schema": None,
                        "referred_table": "accounts",
                        "referred_columns": ["id"],
                        "options": {},
                    }
                ],
            },
            "email_registry": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False},
                    {"name": "email", "type": cubrid_types.VARCHAR(255), "nullable": False},
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
                "unique_constraints": [
                    {"name": "uq_email_registry_email", "column_names": ["email"]}
                ],
            },
            "documented": {
                "columns": [
                    {
                        "name": "id",
                        "type": sa.Integer(),
                        "nullable": False,
                        "comment": "Primary key",
                    },
                    {
                        "name": "label",
                        "type": cubrid_types.VARCHAR(100),
                        "nullable": True,
                        "comment": "Display label",
                    },
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
                "table_comment": {"text": "Representative comments"},
            },
            "json_docs": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False},
                    {"name": "payload", "type": cubrid_types.JSON(), "nullable": True},
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
            },
        }

        self._assert_empty_diff_twice(metadata, reflected_schema)

    def test_compare_metadata_no_diffs_for_known_false_positive_aliases(self):
        metadata = sa.MetaData()

        sa.Table(
            "autogen_aliases",
            metadata,
            sa.Column("id", sa.Integer, primary_key=True),
            sa.Column("is_active", sa.Boolean(), nullable=False),
            sa.Column("username", cubrid_types.VARCHAR(255), nullable=False),
            sa.Column("tags", cubrid_types.SET("a", "b")),
        )

        reflected_schema = {
            "autogen_aliases": {
                "columns": [
                    {"name": "id", "type": sa.Integer(), "nullable": False},
                    {"name": "is_active", "type": cubrid_types.SMALLINT(), "nullable": False},
                    {
                        "name": "username",
                        "type": cubrid_types.VARCHAR(255),
                        "nullable": False,
                    },
                    {
                        "name": "tags",
                        "type": cubrid_types.SET(cubrid_types.VARCHAR(100)),
                        "nullable": True,
                    },
                ],
                "pk_constraint": {"name": None, "constrained_columns": ["id"]},
            }
        }

        self._assert_empty_diff_twice(
            metadata,
            reflected_schema,
            compare_type=self._compare_type_with_collection_alias,
        )


class TestCompareIndexShapes869:
    """#869: reflected CUBRID index spellings compare equal to the model."""

    @staticmethod
    def _impl():
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        impl = object.__new__(CubridImpl)
        impl.dialect = CubridDialect()
        return impl

    @staticmethod
    def _pair():
        model = sa.Table(
            "t", sa.MetaData(), sa.Column("a", sa.String(20)), sa.Column("b", sa.Integer)
        )
        reflected = sa.Table(
            "t", sa.MetaData(), sa.Column("a", sa.String(20)), sa.Column("b", sa.Integer)
        )
        return model, reflected

    @pytest.mark.parametrize(
        ("model_args", "model_kw", "reflected_args", "reflected_kw"),
        [
            (lambda t: [sa.func.lower(t.c.a)], {}, lambda t: [sa.text("lower([a])")], {}),
            (lambda t: [t.c.b.desc(), t.c.a], {}, lambda t: [t.c.b.desc(), t.c.a], {}),
            (
                lambda t: [t.c.b],
                {"cubrid_where": lambda t: t.c.b > 3},
                lambda t: [t.c.b],
                {"cubrid_where": "b>3"},
            ),
            (
                lambda t: [t.c.a],
                {"cubrid_length": 5},
                lambda t: [t.c.a],
                {"cubrid_length": {"a": 5}},
            ),
            (
                lambda t: [t.c.b, sa.func.lower(t.c.a).desc()],
                {},
                lambda t: [t.c.b, sa.text("lower([a]) DESC")],
                {},
            ),
        ],
    )
    def test_equal(self, model_args, model_kw, reflected_args, reflected_kw):
        model, reflected = self._pair()
        kw = {k: (v(model) if callable(v) else v) for k, v in model_kw.items()}
        m_index = sa.Index("ix", *model_args(model), _table=model, **kw)
        r_index = sa.Index("ix", *reflected_args(reflected), _table=reflected, **reflected_kw)
        assert self._impl().compare_indexes(m_index, r_index).is_equal

    @pytest.mark.parametrize(
        ("model_kw", "reflected_kw", "label"),
        [
            ({"cubrid_where": "b>4"}, {"cubrid_where": "b>3"}, "cubrid_where"),
            ({"cubrid_length": {"a": 6}}, {"cubrid_length": {"a": 5}}, "cubrid_length"),
            ({}, {"cubrid_where": "b>3"}, "cubrid_where"),
        ],
    )
    def test_option_change_is_different(self, model_kw, reflected_kw, label):
        model, reflected = self._pair()
        m_index = sa.Index("ix", model.c.a, _table=model, **model_kw)
        r_index = sa.Index("ix", reflected.c.a, _table=reflected, **reflected_kw)
        result = self._impl().compare_indexes(m_index, r_index)
        assert result.is_different
        assert label in result.message

    def test_sort_order_and_unique_changes_are_different(self):
        model, reflected = self._pair()
        result = self._impl().compare_indexes(
            sa.Index("ix", model.c.b, _table=model, unique=True),
            sa.Index("ix", reflected.c.b.desc(), _table=reflected),
        )
        assert result.is_different
        assert "unique=False to unique=True" in result.message
        assert "expressions" in result.message

    @pytest.mark.parametrize(
        ("sql", "expected"),
        [
            ("((a))", "a"),
            ("(a)+(b)", "(a)+(b)"),
            ("lower([T].[A])", "lower(a)"),
            ("(c > 3)", "c>3"),
            ("a = 't.x'", "a='t.x'"),
            ("a = '[X] y'", "a='[X] y'"),
            ("T.A = 'It''s'", "a='It''s'"),
            ("a  DESC", "a desc"),
            ("adesc", "adesc"),
            ("x in (1, 2)", "x in(1,2)"),
            ("(a = ')')", "a=')'"),
            ("(a = '(')", "a='('"),
            ("((a = 'it''s )'))", "a='it''s )'"),
            ("((T.A = 'It''s )'))", "a='It''s )'"),
            ("(a = ')') OR (b = '(')", "(a=')')or(b='(')"),
            ("(a = '(') OR (b = ')')", "(a='(')or(b=')')"),
        ],
    )
    def test_normalize_index_sql(self, sql, expected):
        from sqlalchemy_cubrid.alembic_impl import CubridImpl

        assert CubridImpl._normalize_index_sql(sql, "t") == expected

    @pytest.mark.parametrize(
        ("model_where", "reflected_where", "expect_equal"),
        [
            ("a = ')'", "(a = ')')", True),
            ("a = 'it''s )'", "((a = 'it''s )'))", True),
            ("a = '('", "(a = '(')", True),
            ("a = ')'", "(a = '(')", False),
            ("a = 'AbC)'", "(a = 'abc)')", False),
        ],
    )
    def test_quoted_parentheses_in_where_filter_comparison(
        self, model_where, reflected_where, expect_equal
    ):
        model, reflected = self._pair()
        m_index = sa.Index("ix", model.c.a, _table=model, cubrid_where=model_where)
        r_index = sa.Index("ix", reflected.c.a, _table=reflected, cubrid_where=reflected_where)
        result = self._impl().compare_indexes(m_index, r_index)
        assert result.is_equal is expect_equal

    def test_string_literal_change_is_different(self):
        model, reflected = self._pair()
        result = self._impl().compare_indexes(
            sa.Index("ix", model.c.a, _table=model, cubrid_where="a = 't.x'"),
            sa.Index("ix", reflected.c.a, _table=reflected, cubrid_where="a = 'x'"),
        )
        assert result.is_different

    def test_correct_for_autogen_constraints_drops_only_equal_pairs(self):
        """Alembic < 1.12 never calls compare_indexes; equal pairs leave the sets."""
        model, reflected = self._pair()
        m_func = sa.Index("ix_func", sa.func.lower(model.c.a), _table=model)
        r_func = sa.Index("ix_func", sa.text("lower([a])"), _table=reflected)
        m_filt = sa.Index("ix_filt", model.c.b, _table=model, cubrid_where="b>4")
        r_filt = sa.Index("ix_filt", reflected.c.b, _table=reflected, cubrid_where="b>3")
        m_new = sa.Index("ix_new", model.c.a, _table=model)
        conn_indexes, metadata_indexes = {r_func, r_filt}, {m_func, m_filt, m_new}

        self._impl().correct_for_autogen_constraints(set(), conn_indexes, set(), metadata_indexes)

        assert conn_indexes == {r_filt}
        assert metadata_indexes == {m_filt, m_new}

    def test_explicit_asc_equals_reflected_default_order(self):
        model, reflected = self._pair()
        result = self._impl().compare_indexes(
            sa.Index("ix", model.c.a.asc(), _table=model),
            sa.Index("ix", reflected.c.a, _table=reflected),
        )
        assert result.is_equal

    def test_desc_key_differs_from_a_column_named_like_it(self):
        model = sa.Table("t", sa.MetaData(), sa.Column("adesc", sa.Integer))
        reflected = sa.Table("t", sa.MetaData(), sa.Column("a", sa.Integer))
        result = self._impl().compare_indexes(
            sa.Index("ix", model.c.adesc, _table=model),
            sa.Index("ix", reflected.c.a.desc(), _table=reflected),
        )
        assert result.is_different
