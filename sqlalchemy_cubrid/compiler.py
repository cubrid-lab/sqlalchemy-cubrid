# sqlalchemy_cubrid/compiler.py
# Copyright (C) 2021-2026 by sqlalchemy-cubrid authors and contributors
# <see AUTHORS file>
#
# This module is part of sqlalchemy-cubrid and is released under
# the MIT License: http://www.opensource.org/licenses/mit-license.php

"""CUBRID SQL, DDL, and type compilers for SQLAlchemy 2.0."""

from __future__ import annotations

import itertools
from typing import Any, Iterable, Iterator, Protocol, cast

from sqlalchemy.exc import CompileError
from sqlalchemy.schema import CreateIndex
from sqlalchemy.sql import compiler, dml, elements, operators, schema, selectable
from sqlalchemy.sql.expression import text as text_clause
from sqlalchemy.sql import sqltypes

from sqlalchemy_cubrid._compat import (
    bind_with_type,
    get_distinct,
    get_for_update_arg,
    get_limit_clause,
    get_offset_clause,
    is_literal_value,
)

# CUBRID's LIMIT is ``offset, row_count`` with no bare-OFFSET form, so an offset
# without a limit needs a row_count meaning "all remaining rows". CUBRID computes
# ``offset + row_count`` internally and overflow-checks it against the signed
# BIGINT max, so the sentinel cannot be 2^63-1 (any positive offset overflows:
# errno -458). 2^62 is effectively unbounded (~4.6e18 rows) yet leaves ~4.6e18
# rows of offset headroom before the sum overflows. Do NOT reuse the VARCHAR-
# length 2^30-1: it is a string bound and silently caps rows (#414).
_CUBRID_OFFSET_NO_LIMIT_ROW_COUNT: int = 4611686018427387904


class _BaseDMLCompiler(Protocol):
    """Typed boundaries for base hooks unannotated in SQLAlchemy 2.0/2.1.

    Named arguments match the installed framework signatures. ``kw`` remains
    SQLAlchemy's open-ended compilation-option mapping.
    """

    def visit_insert(
        self,
        insert_stmt: dml.Insert,
        visited_bindparam: list[str] | None = None,
        visiting_cte: selectable.CTE | None = None,
        **kw: Any,
    ) -> str: ...

    def visit_delete(
        self, delete_stmt: dml.Delete, visiting_cte: selectable.CTE | None = None, **kw: Any
    ) -> str: ...

    def update_post_criteria_clause(self, update_stmt: dml.Update, **kw: Any) -> str | None: ...

    def _render_cte_clause(
        self, nesting_level: int | None = None, include_following_stack: bool = False
    ) -> str:
        """Render the pending WITH clause (private SQLAlchemy hook).

        ``visit_replace()`` records its result to find where the INSERT verb
        starts, so REPLACE keeps a leading WITH clause intact (#591).
        """


class _BaseSelectCompiler(Protocol):
    """Private SQLAlchemy SELECT-compiler hooks wrapped to parenthesize booleans.

    CUBRID rejects a bare ``EXISTS``, ``NOT`` or ``AND``/``OR`` expression as a
    SELECT column, ORDER BY item or function argument, so the overrides below
    call these hooks and add parentheses (#966, #968, #970).
    """

    def _label_select_column(self, select: Any, column: Any, *args: Any, **kw: Any) -> Any: ...

    def visit_unary(
        self,
        unary: Any,
        add_to_result_map: Any = None,
        result_map_targets: tuple[Any, ...] = (),
        **kw: Any,
    ) -> str: ...

    def visit_expression_clauselist(self, clauselist: Any, **kw: Any) -> str: ...

    def function_argspec(self, func: Any, **kw: Any) -> str:
        """Render a SQL function's argument list (SQLAlchemy compiler hook, used for #968)."""

    def visit_over(self, over: Any, **kw: Any) -> str:
        """Render a window function (SQLAlchemy compiler hook, used for #970)."""

    def visit_withingroup(self, withingroup: Any, **kw: Any) -> str:
        """Render WITHIN GROUP (SQLAlchemy compiler hook, used for #970)."""

    def visit_clauselist(self, clauselist: Any, **kw: Any) -> str:
        """Render a delimited list (SQLAlchemy compiler hook, used for #970)."""

    def visit_aggregateorderby(self, aggregateorderby: Any, **kw: Any) -> str:
        """Render aggregate_order_by() (SQLAlchemy 2.1 compiler hook, used for #991)."""


class _BaseDDLCompiler(Protocol):
    def visit_create_index(
        self,
        create: CreateIndex,
        include_schema: bool = False,
        include_table_schema: bool = True,
        **kw: Any,
    ) -> str: ...


def _de_clone(elements: Iterable[Any]) -> Iterator[Any]:
    """The original of each FROM object, as SQLAlchemy's join linting uses."""
    for element in elements:
        yield element._de_clone()


class CubridCompiler(compiler.SQLCompiler):
    """SQLCompiler subclass for CUBRID."""

    # WITH clause returned by the latest _render_cte_clause() call; read by
    # visit_replace() to find where SQLAlchemy wrote the INSERT verb (#591).
    _cubrid_last_cte_clause: str | None = None

    def visit_sysdate_func(self, fn: Any, **kw: Any) -> str:
        return "SYSDATE"

    def visit_utc_timestamp_func(self, fn: Any, **kw: Any) -> str:
        return "UTC_TIMESTAMP()"

    def visit_cardinality_func(self, fn: Any, **kw: Any) -> str:
        """Raise clear error for CARDINALITY() which is broken in CUBRID 11.x.

        CUBRID documents CARDINALITY() but the server returns runtime errors.
        See: https://github.com/cubrid-lab/.github/issues/3
        """
        raise CompileError(
            "CUBRID does not support CARDINALITY() at runtime (server bug). "
            "Workaround: use a subquery with COUNT(*) after unnesting the "
            "collection via TABLE(column), e.g.: "
            "SELECT (SELECT COUNT(*) FROM TABLE(t.tags) AS u) FROM t"
        )

    def visit_group_concat_func(self, fn: Any, **kw: Any) -> str:
        """Render GROUP_CONCAT aggregate function.

        CUBRID supports GROUP_CONCAT([DISTINCT] expr [ORDER BY ...] [SEPARATOR '...']).
        Write ``DISTINCT`` with ``col.distinct()``. On SQLAlchemy 2.1, write ``ORDER BY``
        with ``.aggregate_order_by(col)`` (#991). Otherwise, and for ``SEPARATOR``, put
        the modifiers in a single ``literal_column()`` argument, for example
        ``func.group_concat(literal_column("name ORDER BY name SEPARATOR ';'"))``;
        a separate ``SEPARATOR`` argument renders ``expr, SEPARATOR '...'``, which
        CUBRID rejects.
        """
        # function_argspec() already supplies the argument-list parentheses;
        # another pair breaks DISTINCT, ORDER BY and SEPARATOR (#990).
        return "GROUP_CONCAT" + self.function_argspec(fn, **kw)

    def visit_is_distinct_from_binary(self, binary: Any, operator: Any, **kw: Any) -> str:
        # CUBRID has no SQL-standard IS [NOT] DISTINCT FROM syntax, but
        # supports the null-safe equal operator <=>.  Unlike MySQL, CUBRID
        # rejects ``NOT (a <=> b)`` in a SELECT projection, so negate the
        # guaranteed 0/1 result with an equality comparison instead.
        return "(%s <=> %s) = 0" % (
            self.process(binary.left, **kw),
            self.process(binary.right, **kw),
        )

    def visit_is_not_distinct_from_binary(self, binary: Any, operator: Any, **kw: Any) -> str:
        return "%s <=> %s" % (
            self.process(binary.left, **kw),
            self.process(binary.right, **kw),
        )

    # ``col.is_(True)`` and friends (#465). Without a native BOOLEAN,
    # SQLAlchemy renders ``IS 1`` / ``IS NOT 0``, which CUBRID rejects: its
    # ``IS`` only takes ``[NOT] NULL`` or ``[NOT] TRUE/FALSE``, and since 11.2
    # ``IS TRUE`` needs a logical operand (``b IS TRUE`` fails for a SMALLINT
    # column), while ``(x = 1) IS NOT TRUE`` is rejected in a SELECT list.
    # ``IS`` against a value is null-safe equality, so render it with ``<=>``
    # as IS [NOT] DISTINCT FROM: ``b IS TRUE`` is 1 only for 1 and 0 (never
    # NULL) for 0 and NULL, and ``b IS NOT TRUE`` is its exact complement.
    # ``IS [NOT] NULL`` keeps its own syntax.

    def visit_is__binary(self, binary: Any, operator: Any, **kw: Any) -> str:
        if isinstance(binary.right, elements.Null):
            return "%s IS NULL" % self.process(binary.left, **kw)
        return self.visit_is_not_distinct_from_binary(binary, operator, **kw)

    def visit_is_not_binary(self, binary: Any, operator: Any, **kw: Any) -> str:
        if isinstance(binary.right, elements.Null):
            return "%s IS NOT NULL" % self.process(binary.left, **kw)
        return self.visit_is_distinct_from_binary(binary, operator, **kw)

    # CUBRID rejects ``EXISTS (...)``, ``NOT (...)`` and ``a AND b`` / ``a OR b``
    # as a bare SELECT-list item ("SELECT EXISTS (SELECT 1)" is a syntax error),
    # as an ORDER BY item, as an ORDER BY or PARTITION BY item of a window or
    # WITHIN GROUP, and as a CAST or function argument anywhere in a statement,
    # but accepts each inside parentheses, so ``query(q.exists()).scalar()``
    # failed (#966), as did ``order_by(a & b)`` (#968) and
    # ``where(func.coalesce(and_(...), 0) == 1)`` (#970). A CAST or function
    # groups its own direct operands wherever it appears, and a CASE groups its
    # THEN and ELSE values (#982) and a simple-case value (#987). One SELECT column or
    # BY item is tracked at a time: the item and its wrappers (labels, type
    # coercions, sort modifiers) are matched by identity, so the same expression
    # in WHERE, HAVING, ON, a CASE condition or as another operand renders as
    # before, even when it is the same object. CUBRID rejects a search condition
    # as a GROUP BY item even inside parentheses, so GROUP BY items stay
    # unchanged.

    _cubrid_item: frozenset[int] = frozenset()
    # the ORDER BY / PARTITION BY lists of the windows and WITHIN GROUP clauses
    # being rendered, matched by identity
    _cubrid_by_lists: frozenset[int] = frozenset()

    @staticmethod
    def _cubrid_chain(expression: Any) -> list[Any]:
        """The expression, then what it renders through labels, coercions and sort modifiers."""
        chain = [expression]
        while True:
            # An ORDER BY label arrives wrapped in a _label_reference; when the
            # label is not selected, its whole expression renders there.
            if isinstance(expression, (elements.Label, elements._label_reference)):
                expression = expression.element
            elif isinstance(expression, elements.TypeCoerce):
                expression = expression.clause
            elif isinstance(expression, elements.UnaryExpression) and expression.modifier in (
                operators.asc_op,
                operators.desc_op,
                operators.nulls_first_op,
                operators.nulls_last_op,
            ):
                expression = expression.element
            else:
                return chain
            chain.append(expression)

    @staticmethod
    def _cubrid_is_condition(expression: Any) -> bool:
        if isinstance(expression, elements.UnaryExpression):
            return expression.operator is operators.exists or expression.operator is operators.inv
        return isinstance(expression, elements.BooleanClauseList) and expression.operator in (
            operators.and_,
            operators.or_,
        )

    def _cubrid_operand(self, operand: Any, **kw: Any) -> str:
        """Render a direct operand of a CAST or function, or a CASE value or result."""
        text = str(operand._compiler_dispatch(self, **kw))
        end = self._cubrid_chain(operand)[-1]
        # The current item groups itself, e.g. a Boolean TypeDecorator column
        # whose column_expression() wraps it in a function.
        if self._cubrid_is_condition(end) and id(end) not in self._cubrid_item:
            return "(%s)" % text
        return text

    def _cubrid_items(self, items: Iterable[Any], separator: str, **kw: Any) -> str:
        """Render SELECT-list-like items one at a time, each tracked as the current item."""
        rendered = []
        previous = self._cubrid_item
        try:
            for item in items:
                self._cubrid_item = frozenset(map(id, self._cubrid_chain(item)))
                text = item._compiler_dispatch(self, **kw)
                if text:
                    rendered.append(text)
        finally:
            self._cubrid_item = previous
        return separator.join(rendered)

    def _label_select_column(self, select: Any, column: Any, *args: Any, **kw: Any) -> Any:
        previous = self._cubrid_item
        self._cubrid_item = frozenset(map(id, self._cubrid_chain(column)))
        try:
            return cast(_BaseSelectCompiler, super())._label_select_column(
                select, column, *args, **kw
            )
        finally:
            self._cubrid_item = previous

    def order_by_clause(self, select: Any, **kw: Any) -> str:
        # SQLAlchemy's order_by_clause, rendering one item at a time.
        text = self._cubrid_items(select._order_by_clauses, ", ", **kw)
        return " ORDER BY " + text if text else ""

    def _cubrid_with_by_lists(
        self, lists: Iterable[Any], visit: Any, element: Any, **kw: Any
    ) -> str:
        previous = self._cubrid_by_lists
        self._cubrid_by_lists = previous | {id(clause) for clause in lists if clause is not None}
        try:
            return str(visit(element, **kw))
        finally:
            self._cubrid_by_lists = previous

    def visit_over(self, over: Any, **kw: Any) -> str:
        return self._cubrid_with_by_lists(
            (over.partition_by, over.order_by),
            cast(_BaseSelectCompiler, super()).visit_over,
            over,
            **kw,
        )

    def visit_withingroup(self, withingroup: Any, **kw: Any) -> str:
        return self._cubrid_with_by_lists(
            (withingroup.order_by,),
            cast(_BaseSelectCompiler, super()).visit_withingroup,
            withingroup,
            **kw,
        )

    def visit_clauselist(self, clauselist: Any, **kw: Any) -> str:
        if id(clauselist) not in self._cubrid_by_lists:
            return cast(_BaseSelectCompiler, super()).visit_clauselist(clauselist, **kw)
        # SQLAlchemy's visit_clauselist, rendering one window item at a time.
        separator = " " if clauselist.operator is None else compiler.OPERATORS[clauselist.operator]
        return self._cubrid_items(clauselist.clauses, separator, **kw)

    def visit_unary(
        self,
        unary: Any,
        add_to_result_map: Any = None,
        result_map_targets: tuple[Any, ...] = (),
        **kw: Any,
    ) -> str:
        text = cast(_BaseSelectCompiler, super()).visit_unary(
            unary, add_to_result_map, result_map_targets, **kw
        )
        if id(unary) in self._cubrid_item and (
            unary.operator is operators.exists or unary.operator is operators.inv
        ):
            return "(%s)" % text
        return text

    def visit_expression_clauselist(self, clauselist: Any, **kw: Any) -> str:
        text = cast(_BaseSelectCompiler, super()).visit_expression_clauselist(clauselist, **kw)
        if id(clauselist) in self._cubrid_item and clauselist.operator in (
            operators.and_,
            operators.or_,
        ):
            return "(%s)" % text
        return text

    def visit_aggregateorderby(self, aggregateorderby: Any, **kw: Any) -> str:
        # SQLAlchemy 2.1 aggregate_order_by(). Of CUBRID's aggregates only
        # GROUP_CONCAT takes an ORDER BY in its argument list (#991).
        if getattr(aggregateorderby.element, "func", None) is not None:
            # A FunctionFilter (func.f(x).filter(c)): CUBRID has no FILTER clause (#995).
            raise CompileError(
                "CUBRID does not support FILTER with aggregate_order_by(); "
                "it has no FILTER (WHERE ...) clause"
            )
        if getattr(aggregateorderby.element, "name", "").lower() != "group_concat":
            raise CompileError(
                "CUBRID supports aggregate_order_by() only for GROUP_CONCAT; "
                "no other CUBRID aggregate function takes an ORDER BY"
            )
        return cast(_BaseSelectCompiler, super()).visit_aggregateorderby(aggregateorderby, **kw)

    def function_argspec(self, func: Any, **kw: Any) -> str:
        # SQLAlchemy renders the arguments as a parenthesized, comma-separated list.
        arguments = (self._cubrid_operand(argument, **kw) for argument in func.clauses)
        text = ", ".join(text for text in arguments if text)
        # SQLAlchemy 2.1 wraps an aggregate_order_by() function's arguments in an
        # element whose iteration yields only the arguments (#991).
        order_by = getattr(func.clauses, "aggregate_order_by", None)
        if order_by is not None:
            text += " ORDER BY " + self._cubrid_items(order_by.clauses, ", ", **kw)
        return "(%s)" % text

    def visit_cast(self, cast: Any, **kw: Any) -> str:
        # https://www.cubrid.org/manual/en/11.0/sql/function/typecast_fn.html#cast
        type_ = self.process(cast.typeclause, **kw)
        if type_ is None:
            return self.process(cast.clause.self_group(), **kw)
        return f"CAST({self._cubrid_operand(cast.clause, **kw)} AS {type_})"

    def visit_case(self, clause: Any, **kw: Any) -> str:
        # SQLAlchemy's visit_case, grouping a boolean simple-case value (#987)
        # and THEN or ELSE value (#982) like a CAST or function argument; WHEN
        # conditions render as before.
        text = "CASE "
        if clause.value is not None:
            text += self._cubrid_operand(clause.value, **kw) + " "
        for condition, result in clause.whens:
            text += "WHEN %s THEN %s " % (
                condition._compiler_dispatch(self, **kw),
                self._cubrid_operand(result, **kw),
            )
        if clause.else_ is not None:
            text += "ELSE %s " % self._cubrid_operand(clause.else_, **kw)
        return text + "END"

    def default_from(self) -> str:
        # CUBRID rejects a FROM-less SELECT that carries a WHERE clause
        # (e.g. ``SELECT 1 WHERE ? = ?``). ``db_root`` is a single-row system
        # table present across all supported CUBRID versions, so it serves the
        # same role as Oracle's ``DUAL``.
        return " FROM db_root"

    def render_bind_cast(self, type_: Any, dbapi_type: Any, sqltext: str) -> str:
        # CUBRID coerces a bound parameter in ``NUMERIC(p,s) + ?`` arithmetic to
        # an integer, silently dropping the fractional scale (a SQL literal or an
        # explicit CAST keeps it). Only NUMERIC/DECIMAL binds with a known scale
        # are cast; everything else is passed through unchanged so the global
        # RENDER_CASTS bind typing does not alter other parameter behaviour.
        if (
            isinstance(dbapi_type, sqltypes.Numeric)
            and dbapi_type.precision is not None
            and dbapi_type.scale is not None
        ):
            rendered_type = self.dialect.type_compiler_instance.process(dbapi_type)
            return f"CAST({sqltext} AS {rendered_type})"
        return sqltext

    def render_literal_value(self, value: Any, type_: Any) -> str:
        # SQLAlchemy's base render_literal_value escapes single quotes, which is
        # correct for CUBRID. Backslash handling depends on the server's
        # `no_backslash_escapes` setting (default `yes` => backslash is literal).
        rendered = str(super().render_literal_value(value, type_))
        if getattr(self.dialect, "no_backslash_escapes", True):
            # Default CUBRID behavior: backslash is a literal character, do NOT
            # double it. Doing so would silently corrupt data (e.g. C:\temp).
            return rendered
        # Legacy escape mode (no_backslash_escapes=no): backslash is an escape
        # character, so it must be doubled to be preserved as a literal.
        rendered = rendered.replace("\\", "\\\\")
        return rendered

    def get_select_precolumns(self, select: Any, **kw: Any) -> str:
        if bool(get_distinct(select)):
            return "DISTINCT "
        return ""

    def visit_join(
        self,
        join: Any,
        asfrom: bool = False,
        from_linter: Any = None,
        **kwargs: Any,
    ) -> str:
        # https://www.cubrid.org/manual/en/11.0/sql/query/select.html#join-query
        if getattr(join, "full", False):
            raise CompileError("CUBRID does not support FULL OUTER JOIN")
        if from_linter:
            # Record the join edges like the base class, so SQLAlchemy's
            # cartesian-product warning sees joined FROM items (#870).
            from_linter.edges.update(
                itertools.product(
                    _de_clone(join.left._from_objects), _de_clone(join.right._from_objects)
                )
            )
        return "".join(
            (
                self.process(join.left, asfrom=True, from_linter=from_linter, **kwargs),
                (join.isouter and " LEFT OUTER JOIN " or " INNER JOIN "),
                self.process(join.right, asfrom=True, from_linter=from_linter, **kwargs),
                " ON ",
                self.process(join.onclause, from_linter=from_linter, **kwargs),
            )
        )

    def visit_lateral(self, lateral_: Any, **kw: Any) -> str:
        raise CompileError("CUBRID does not support LATERAL")

    @staticmethod
    def _check_returning(stmt: dml.UpdateBase, operation: str) -> None:
        """Raise CompileError if RETURNING is requested (not supported by CUBRID).

        CUBRID does not support INSERT/UPDATE/DELETE ... RETURNING.
        For auto-increment PK retrieval on INSERT, the dialect uses
        LAST_INSERT_ID() automatically via ``result.inserted_primary_key``.
        """
        if getattr(stmt, "_returning", None):
            raise CompileError(
                f"CUBRID does not support {operation} ... RETURNING. "
                "For auto-increment PK retrieval on INSERT, use "
                "result.inserted_primary_key (uses LAST_INSERT_ID() automatically)."
            )

    def visit_insert(
        self,
        insert_stmt: dml.Insert,
        visited_bindparam: list[str] | None = None,
        visiting_cte: selectable.CTE | None = None,
        **kw: Any,
    ) -> str:
        self._check_returning(insert_stmt, "INSERT")
        result = cast(_BaseDMLCompiler, super()).visit_insert(
            insert_stmt, visited_bindparam, visiting_cte, **kw
        )
        # SQLAlchemy's insertmanyvalues row-expansion miscounts parameters when a
        # target column's type wraps its bind in a bind_expression (e.g. a
        # TypeDecorator rendering CAST(? AS ...)), emitting more placeholders than
        # params ("wrong number of parameters"). Drop the insertmanyvalues plan for
        # such statements so execution falls back to ordinary DBAPI executemany;
        # the normal fast path is untouched (#421).
        if self._insertmanyvalues is not None and self._insert_has_bind_expression(insert_stmt):
            self._insertmanyvalues = None
        return result

    @staticmethod
    def _insert_has_bind_expression(insert_stmt: Any) -> bool:
        table = getattr(insert_stmt, "table", None)
        if table is None:
            return False
        return any(
            type(column.type).bind_expression is not sqltypes.TypeEngine.bind_expression
            for column in table.c
        )

    def visit_update(
        self, update_stmt: dml.Update, visiting_cte: selectable.CTE | None = None, **kw: Any
    ) -> str:
        self._check_returning(update_stmt, "UPDATE")
        return super().visit_update(update_stmt, visiting_cte, **kw)

    def visit_delete(
        self, delete_stmt: dml.Delete, visiting_cte: selectable.CTE | None = None, **kw: Any
    ) -> str:
        self._check_returning(delete_stmt, "DELETE")
        return cast(_BaseDMLCompiler, super()).visit_delete(delete_stmt, visiting_cte, **kw)

    def for_update_clause(self, select: Any, **kw: Any) -> str:  # pyright: ignore[reportIncompatibleMethodOverride]
        """Render FOR UPDATE clause.

        CUBRID supports::

            SELECT ... FOR UPDATE
            SELECT ... FOR UPDATE OF col1, col2

        CUBRID does NOT support NOWAIT or SKIP LOCKED.
        """
        for_update_arg = get_for_update_arg(select)
        if for_update_arg is None:
            return ""
        if for_update_arg.nowait:
            raise CompileError("CUBRID does not support FOR UPDATE NOWAIT")
        if for_update_arg.skip_locked:
            raise CompileError("CUBRID does not support FOR UPDATE SKIP LOCKED")
        if for_update_arg.read:
            raise CompileError("CUBRID does not support FOR SHARE / FOR KEY SHARE")
        if getattr(for_update_arg, "key_share", False):
            raise CompileError("CUBRID does not support FOR KEY SHARE")
        text = " FOR UPDATE"
        if for_update_arg.of:
            text += " OF " + ", ".join(self.process(col, **kw) for col in for_update_arg.of)
        return text

    def limit_clause(self, select: Any, **kw: Any) -> str:
        # https://www.cubrid.org/manual/en/11.0/sql/query/select.html#limit-clause
        # SA 2.0: _limit_clause / _offset_clause are ClauseElements, not raw ints.
        limit_clause = get_limit_clause(select)
        offset_clause = get_offset_clause(select)
        if limit_clause is None and offset_clause is None:
            return ""
        literal = offset_clause is not None and self._limit_values_as_literals()

        def render(clause: Any) -> str:
            if literal and select._simple_int_clause(clause):
                clause = clause.render_literal_execute()
            return str(self.process(clause, **kw))

        if limit_clause is None:
            assert offset_clause is not None
            return " \n LIMIT %s, %s" % (render(offset_clause), _CUBRID_OFFSET_NO_LIMIT_ROW_COUNT)
        if offset_clause is not None:
            return " \n LIMIT %s, %s" % (render(offset_clause), render(limit_clause))
        return " \n LIMIT %s" % (render(limit_clause),)

    def _limit_values_as_literals(self) -> bool:
        """True when plain integer ``LIMIT offset, count`` values must be inlined.

        CUBRIDdb releases older than 11.3 (the PyPI ``CUBRID-Python`` 9.3.x line)
        send every bound parameter to the server as a string, and CUBRID then
        applies a bound two-value ``LIMIT ?, ?`` incorrectly: ``(1, 2)`` returned
        four rows instead of two, with no error. A single bound ``LIMIT ?``
        returned the right rows, so only the two-value form, rendered whenever an
        offset is present, has its integers written into the SQL at execution time
        (``render_literal_execute``). Such a statement cannot run through
        ``executemany()``. The dialect sets the flag at first connect for those
        drivers only (#1299).
        """
        return bool(getattr(self.dialect, "_limit_values_as_literals", False))

    def fetch_clause(
        self,
        select: Any,
        fetch_clause: Any = None,
        require_offset: bool = False,
        use_literal_execute_for_simple_int: bool = False,
        **kw: Any,
    ) -> str:
        """Render ``Select.fetch()`` as CUBRID ``LIMIT`` (#867).

        CUBRID has no ``OFFSET ... ROWS`` / ``FETCH FIRST ... ROWS ONLY``, and
        no ``LIMIT`` form for ``PERCENT`` or ``WITH TIES``.
        """
        if fetch_clause is None:
            fetch_clause = select._fetch_clause
            options = select._fetch_clause_options or {}
        else:
            options = {}
        if options.get("percent"):
            raise CompileError("CUBRID does not support FETCH FIRST ... PERCENT")
        if options.get("with_ties"):
            raise CompileError("CUBRID does not support FETCH FIRST ... WITH TIES")

        offset_clause = select._offset_clause
        literal = use_literal_execute_for_simple_int or (
            offset_clause is not None and self._limit_values_as_literals()
        )

        def render(clause: Any) -> str:
            if literal and select._simple_int_clause(clause):
                clause = clause.render_literal_execute()
            return str(self.process(clause, **kw))

        if fetch_clause is None:
            if offset_clause is None:
                return ""
            return " \n LIMIT %s, %s" % (render(offset_clause), _CUBRID_OFFSET_NO_LIMIT_ROW_COUNT)
        if offset_clause is not None:
            return " \n LIMIT %s, %s" % (render(offset_clause), render(fetch_clause))
        return " \n LIMIT %s" % (render(fetch_clause),)

    def update_limit_clause(self, update_stmt: Any) -> str | None:  # pyright: ignore[reportIncompatibleMethodOverride]
        # https://www.cubrid.org/manual/en/11.0/sql/query/update.html
        limit = update_stmt.kwargs.get(f"{self.dialect.name}_limit", None)
        if limit is not None:
            if type(limit) is not int or limit < 0:
                raise CompileError("cubrid_limit must be a non-negative integer, got %r" % (limit,))
            return f"LIMIT {limit}"
        return None

    def update_post_criteria_clause(self, update_stmt: dml.Update, **kw: Any) -> str | None:
        # SA 2.1 replaced the dialect-level ``update_limit_clause`` hook with
        # ``update_post_criteria_clause``. Only SA 2.1 calls this method, and
        # its base compiler always defines the hook; SA 2.0 never calls it.
        parts: list[str] = []
        base = cast(_BaseDMLCompiler, super()).update_post_criteria_clause(update_stmt, **kw)
        if base:
            parts.append(base)
        limit_text = self.update_limit_clause(update_stmt)
        if limit_text:
            parts.append(limit_text)
        return " ".join(parts) if parts else None

    def update_from_clause(
        self,
        update_stmt: Any,
        from_table: Any,
        extra_froms: Any,
        from_hints: Any,
        **kw: Any,
    ) -> str:
        raise CompileError(
            "CUBRID does not support UPDATE ... FROM (multi-table UPDATE). "
            "Use a subquery in the SET clause instead."
        )

    def visit_on_duplicate_key_update(self, on_duplicate: Any, **kw: Any) -> str:
        """Render ON DUPLICATE KEY UPDATE clause.

        CUBRID 11.4 does **not** support the ``VALUES(col)`` function in
        ``ON DUPLICATE KEY UPDATE`` (unlike MySQL).  When the user references
        ``stmt.inserted.col``, we look up the INSERT bind parameter for that
        column (already registered in ``self.binds``) and re-emit it so the
        driver sends the value twice: once for the INSERT slot and once for
        the UPDATE slot.
        """
        from sqlalchemy.sql import coercions, elements, roles, visitors

        statement = self.current_executable
        table = getattr(statement, "table", None)
        if table is None:
            return "ON DUPLICATE KEY UPDATE"

        # Inline multi-row VALUES (``insert(t).values([{...}, {...}])``) carries
        # several candidate rows in one statement. CUBRID has no ``VALUES(col)`` /
        # row-alias syntax to reference "this row's inserted value" in ON
        # DUPLICATE KEY UPDATE, so a per-row ``inserted.col`` reference is not
        # expressible (one trailing bind would set every conflicting row to a
        # single row's value — silent corruption). executemany differs: it sends
        # a single-row statement per parameter set and stays correct (#371).
        is_inline_multi_values = bool(getattr(statement, "_multi_values", ()))

        if on_duplicate._parameter_ordering:
            parameter_ordering = [
                coercions.expect(roles.DMLColumnRole, key)
                for key in on_duplicate._parameter_ordering
            ]
            ordered_keys = set(parameter_ordering)
            cols = [table.c[key] for key in parameter_ordering if key in table.c] + [
                c for c in table.c if c.key not in ordered_keys
            ]
        else:
            cols = list(table.c)

        clauses = []
        on_duplicate_update = {
            coercions.expect_as_key(roles.DMLColumnRole, key): value
            for key, value in on_duplicate.update.items()
        }

        # Cache of INSERT bind parameters keyed by both column key and
        # column name so ``stmt.inserted.col`` lookup works regardless of
        # whether the ColumnClause carries the Python key or the DB name.
        _insert_binds: dict[str, Any] = {}
        for bkey, bp in self.binds.items():
            for c in table.c:
                if bkey == c.key or bkey == c.name:
                    _insert_binds[c.key] = bp
                    _insert_binds[c.name] = bp

        for column in (col for col in cols if col.key in on_duplicate_update):
            val = on_duplicate_update[column.key]
            if is_literal_value(val):
                val = elements.BindParameter(None, val, type_=column.type)
                value_text = self.process(val.self_group(), **{**kw, "use_schema": False})
            else:

                def replace(
                    element: Any,
                    captured_column: Any = column,
                    insert_binds: dict[str, Any] = _insert_binds,
                    **kw: Any,
                ) -> Any | None:
                    if isinstance(element, elements.BindParameter) and element.type._isnull:
                        return bind_with_type(element, captured_column.type)
                    elif (
                        isinstance(element, elements.ColumnClause)
                        and element.table is on_duplicate.inserted_alias
                    ):
                        if is_inline_multi_values:
                            raise CompileError(
                                "CUBRID cannot reference the inserted value of "
                                "column '%s' (stmt.inserted.%s) in ON DUPLICATE "
                                "KEY UPDATE for a multi-row VALUES INSERT: CUBRID "
                                "has no VALUES(col) / row-alias syntax, so there "
                                "is no single value to bind per conflicting row. "
                                "Use executemany (pass the row list to "
                                "Connection.execute instead of .values([...])), a "
                                "single-row INSERT, a literal/expression update, "
                                "or MERGE." % (element.name, element.name)
                            )
                        # Re-use the INSERT bind parameter so the value
                        # appears twice in the positional parameter list.
                        # This only works for single-row INSERT — multi-row
                        # INSERT uses suffixed keys (val_m0, val_m1) that
                        # cannot be mapped to a single UPDATE bind.
                        if element.name in insert_binds:
                            return insert_binds[element.name]
                        raise CompileError(
                            "CUBRID ON DUPLICATE KEY UPDATE: cannot resolve "
                            "INSERT bind parameter for column '%s'. "
                            "stmt.inserted references are only supported for "
                            "single-row INSERT. For multi-row INSERT, use "
                            "literal values instead: "
                            "on_duplicate_key_update(col='value')" % element.name
                        )
                    else:
                        return None

                val = visitors.replacement_traverse(val, {}, replace)
                value_text = self.process(val.self_group(), **{**kw, "use_schema": False})

            name_text = self.preparer.quote(column.name)
            clauses.append(f"{name_text} = {value_text}")

        non_matching = set(on_duplicate_update) - {c.key for c in cols}
        if non_matching:
            from sqlalchemy import util

            table_name = getattr(table, "name", "<unknown>")
            util.warn(
                "Additional column names not matching "
                "any column keys in table '%s': %s"
                % (
                    table_name,
                    (", ".join("'%s'" % c for c in non_matching)),
                )
            )

        if not clauses:
            raise CompileError("ON DUPLICATE KEY UPDATE has no effective columns to update")

        return f"ON DUPLICATE KEY UPDATE {', '.join(clauses)}"

    def _validate_merge_params(self, merge_stmt: Any) -> None:
        """Validate MERGE statement has required components."""
        from sqlalchemy import exc

        if merge_stmt._target is None:
            raise exc.CompileError("MERGE statement requires a target table")
        if merge_stmt._using_source is None:
            raise exc.CompileError("MERGE statement requires a USING source")
        if merge_stmt._on_condition is None:
            raise exc.CompileError("MERGE statement requires an ON condition")
        if merge_stmt._when_matched is None and merge_stmt._when_not_matched is None:
            raise exc.CompileError(
                "MERGE statement must include WHEN MATCHED and/or WHEN NOT MATCHED"
            )

    def visit_merge(self, merge_stmt: Any, **kw: Any) -> str:
        from sqlalchemy import exc
        from sqlalchemy.sql import elements

        self._validate_merge_params(merge_stmt)

        target = merge_stmt._target
        source = merge_stmt._using_source
        on_condition = merge_stmt._on_condition
        when_matched = merge_stmt._when_matched
        when_not_matched = merge_stmt._when_not_matched

        target_columns = getattr(target, "c", None)

        def _resolve_target_column(column_key: Any, *, by_name: bool = False) -> Any | None:
            if isinstance(column_key, str):
                if target_columns is not None and column_key in target_columns:
                    return target_columns[column_key]
                return None
            if hasattr(column_key, "name"):
                name = column_key.name
                if target_columns is None:
                    return column_key
                owner = getattr(column_key, "table", None)
                if not by_name and owner is not None and hasattr(target, "corresponding_column"):
                    # A column bound to a table must come from the target (or
                    # an alias of it), not just share a name with one of its
                    # columns: source.c.name is not target.c.name (#847).
                    owned = target.corresponding_column(column_key)
                    if owned is not None:
                        return owned
                    if name in target_columns:
                        owner_name = getattr(owner, "name", None) or repr(owner)
                        raise exc.CompileError(
                            f"MERGE: assignment key column '{name}' belongs to "
                            f"'{owner_name}', not the MERGE target; use the target's "
                            f"column or the string '{name}'"
                        )
                    raise exc.CompileError(f"MERGE: column '{name}' not found in target table")
                if by_name:
                    for col in target_columns:
                        if getattr(col, "name", None) == name:
                            return col
                    raise exc.CompileError(f"MERGE: column '{name}' not found in target table")
                if name in target_columns:
                    return target_columns[name]
                raise exc.CompileError(f"MERGE: column '{name}' not found in target table")
            return None

        def _render_column_name(column_key: Any, resolved: Any | None = None) -> str:
            # If we resolved a target column, always use its actual DB name
            if resolved is not None and hasattr(resolved, "name"):
                return self.preparer.quote(resolved.name)
            if isinstance(column_key, str):
                return self.preparer.quote(column_key)
            if hasattr(column_key, "name"):
                return self.preparer.quote(column_key.name)
            return self.process(column_key, **kw)

        def _render_value(value: Any, target_column: Any | None) -> str:
            if is_literal_value(value):
                value = elements.BindParameter(
                    None,
                    value,
                    type_=getattr(target_column, "type", None),
                )
            return self.process(value.self_group(), use_schema=False, **kw)

        lines = [
            f"MERGE INTO {self.process(target, asfrom=True, **kw)}",
            f"USING {self.process(source, asfrom=True, **kw)}",
            f"ON ({self.process(on_condition, **kw)})",
        ]

        if when_matched is not None:
            matched_values = when_matched.get("values") or {}
            if not matched_values:
                raise exc.CompileError(
                    "MERGE WHEN MATCHED clause requires at least one UPDATE value"
                )

            set_clauses = []
            for column_key, value in matched_values.items():
                target_column = _resolve_target_column(column_key)
                if target_column is None and isinstance(column_key, str):
                    raise exc.CompileError(
                        f"MERGE WHEN MATCHED: column '{column_key}' not found in target table"
                    )
                set_clauses.append(
                    f"{_render_column_name(column_key, target_column)} = {_render_value(value, target_column)}"
                )

            matched_clause = f"WHEN MATCHED THEN UPDATE SET {', '.join(set_clauses)}"  # nosec B608
            matched_where = when_matched.get("where")
            if matched_where is not None:
                matched_clause += f" WHERE {self.process(matched_where, **kw)}"

            delete_where = when_matched.get("delete_where")
            if delete_where is not None:
                matched_clause += f" DELETE WHERE {self.process(delete_where, **kw)}"

            lines.append(matched_clause)

        if when_not_matched is not None:
            insert_columns = when_not_matched.get("columns") or []
            insert_values = when_not_matched.get("values") or []

            if not insert_columns or not insert_values:
                raise exc.CompileError(
                    "MERGE WHEN NOT MATCHED clause requires INSERT columns and values"
                )
            if len(insert_columns) != len(insert_values):
                raise exc.CompileError(
                    "MERGE WHEN NOT MATCHED INSERT columns and values must match"
                )

            rendered_columns = []
            rendered_values = []
            # The column-list shorthand, when_not_matched_then_insert([src.c.a, ...]),
            # inserts source columns into the same-named target columns, so its keys
            # are matched by name on purpose (#847).
            by_name = bool(when_not_matched.get("by_name"))
            for column_key, value in zip(insert_columns, insert_values):
                target_column = _resolve_target_column(column_key, by_name=by_name)
                if target_column is None and isinstance(column_key, str):
                    raise exc.CompileError(
                        f"MERGE WHEN NOT MATCHED: column '{column_key}' not found in target table"
                    )
                rendered_columns.append(_render_column_name(column_key, target_column))
                rendered_values.append(_render_value(value, target_column))

            not_matched_clause = (
                "WHEN NOT MATCHED THEN INSERT "
                f"({', '.join(rendered_columns)}) "
                f"VALUES ({', '.join(rendered_values)})"
            )
            insert_where = when_not_matched.get("where")
            if insert_where is not None:
                not_matched_clause += f" WHERE {self.process(insert_where, **kw)}"

            lines.append(not_matched_clause)

        return "\n".join(lines)

    def _render_cte_clause(
        self, nesting_level: int | None = None, include_following_stack: bool = False
    ) -> str:
        clause = cast(_BaseDMLCompiler, super())._render_cte_clause(
            nesting_level=nesting_level, include_following_stack=include_following_stack
        )
        self._cubrid_last_cte_clause = clause
        return clause

    def visit_replace(self, replace_stmt: Any, **kw: Any) -> str:
        # SQLAlchemy's visit_insert writes the "INSERT " verb first, then the
        # prefixes, "INTO" and the rest; the only text it may put in front of the
        # verb is the WITH clause, prepended by its last _render_cte_clause() call.
        # Swap the verb at that exact offset instead of searching the SQL text,
        # which can hold "INSERT INTO" in prefixes, comments, literals or
        # identifiers (#591).
        outer_cte_clause = self._cubrid_last_cte_clause
        self._cubrid_last_cte_clause = None
        try:
            text = cast(_BaseDMLCompiler, super()).visit_insert(replace_stmt, **kw)
            cte_clause = self._cubrid_last_cte_clause
        finally:
            self._cubrid_last_cte_clause = outer_cte_clause
        verb_at = len(cte_clause) if cte_clause and text.startswith(cte_clause) else 0
        if not text.startswith("INSERT ", verb_at):
            raise CompileError(f"Could not locate the INSERT verb to emit REPLACE: {text!r}")
        return text[:verb_at] + "REPLACE" + text[verb_at + len("INSERT") :]

    def _render_json_extract_from_binary(
        self, binary: elements.BinaryExpression[Any], operator: Any, **kw: Any
    ) -> str:
        if binary.type._type_affinity is sqltypes.JSON:
            return "JSON_EXTRACT(%s, %s)" % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
            )

        # When the target type is not JSON, convert JSON 'null' to SQL NULL
        case_expression = "CASE JSON_EXTRACT(%s, %s) WHEN 'null' THEN NULL" % (
            self.process(binary.left, **kw),
            self.process(binary.right, **kw),
        )

        if binary.type._type_affinity is sqltypes.Boolean:
            type_expression = (
                "WHEN 'true' THEN 1 WHEN 'false' THEN 0 ELSE CAST(JSON_EXTRACT(%s, %s) AS INTEGER)"
            ) % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
            )
        elif binary.type._type_affinity is sqltypes.Integer:
            type_expression = "ELSE CAST(JSON_EXTRACT(%s, %s) AS INTEGER)" % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
            )
        elif (
            isinstance(binary.type, sqltypes.Numeric)
            and not isinstance(binary.type, sqltypes.Float)
            and binary.type.precision is not None
            and binary.type.scale is not None
        ):
            # as_numeric(p, s): cast to NUMERIC(p,s) so the driver returns a
            # Decimal with the requested scale (MySQL renders DECIMAL(p, s)).
            type_expression = "ELSE CAST(JSON_EXTRACT(%s, %s) AS NUMERIC(%d,%d))" % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
                binary.type.precision,
                binary.type.scale,
            )
        elif binary.type._type_affinity is sqltypes.Numeric or (
            # SA 2.1 split Float out of the Numeric affinity; treat both as DOUBLE.
            # A Numeric without both precision and scale also stays DOUBLE, since
            # a bare CUBRID NUMERIC means NUMERIC(15,0) and would truncate.
            binary.type._type_affinity is sqltypes.Float
        ):
            type_expression = "ELSE CAST(JSON_EXTRACT(%s, %s) AS DOUBLE)" % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
            )
        else:
            type_expression = "ELSE JSON_UNQUOTE(JSON_EXTRACT(%s, %s))" % (
                self.process(binary.left, **kw),
                self.process(binary.right, **kw),
            )

        return case_expression + " " + type_expression + " END"

    def visit_json_getitem_op_binary(
        self, binary: elements.BinaryExpression[Any], operator: Any, **kw: Any
    ) -> str:
        return self._render_json_extract_from_binary(binary, operator, **kw)

    def visit_json_path_getitem_op_binary(
        self, binary: elements.BinaryExpression[Any], operator: Any, **kw: Any
    ) -> str:
        return self._render_json_extract_from_binary(binary, operator, **kw)


class CubridDDLCompiler(compiler.DDLCompiler):
    """DDLCompiler subclass for CUBRID.

    Handles AUTO_INCREMENT for autoincrement columns and column defaults.
    """

    def get_column_specification(self, column: Any, **kw: Any) -> str:
        """Build column DDL specification.

        CUBRID syntax::

            column_name TYPE [NOT NULL] [AUTO_INCREMENT] [DEFAULT value]
        """
        colspec = [
            self.preparer.format_column(column),
            self.dialect.type_compiler_instance.process(column.type, type_expression=column),
        ]

        if not column.nullable:
            colspec.append("NOT NULL")

        # An Identity() is stored as column.server_default but is CUBRID's
        # AUTO_INCREMENT, not a literal DEFAULT — treat it like no server_default
        # here so the autoincrement column still emits AUTO_INCREMENT (#388).
        server_default_is_identity = isinstance(column.server_default, schema.Identity)
        if (
            column.table is not None
            and column is column.table._autoincrement_column
            and (column.server_default is None or server_default_is_identity)
        ):
            colspec.append("AUTO_INCREMENT")
        else:
            default = self.get_column_default_string(column)
            if default is not None:
                colspec.append("DEFAULT " + default)

        if column.comment is not None:
            literal = self.sql_compiler.render_literal_value(
                column.comment,
                sqltypes.String(),
            )
            colspec.append("COMMENT " + literal)

        return " ".join(colspec)

    def post_create_table(self, table: Any) -> str:  # pyright: ignore[reportIncompatibleMethodOverride]
        table_opts = []
        if table.comment is not None:
            literal = self.sql_compiler.render_literal_value(
                table.comment,
                sqltypes.String(),
            )
            table_opts.append(f"\n COMMENT = {literal}")
        return "".join(table_opts)

    def visit_set_table_comment(self, create: Any, **kw: Any) -> str:
        return "ALTER TABLE %s COMMENT = %s" % (
            self.preparer.format_table(create.element),
            self.sql_compiler.render_literal_value(
                create.element.comment,
                sqltypes.String(),
            ),
        )

    def visit_drop_table_comment(self, drop: Any, **kw: Any) -> str:
        return "ALTER TABLE %s COMMENT = ''" % (self.preparer.format_table(drop.element),)

    def visit_set_column_comment(self, create: Any, **kw: Any) -> str:
        return "ALTER TABLE %s MODIFY %s %s COMMENT %s" % (
            self.preparer.format_table(create.element.table),
            self.preparer.format_column(create.element),
            self.dialect.type_compiler_instance.process(
                create.element.type,
                type_expression=create.element,
            ),
            self.sql_compiler.render_literal_value(
                create.element.comment,
                sqltypes.String(),
            ),
        )

    def visit_create_index(
        self,
        create: CreateIndex,
        include_schema: bool = False,
        include_table_schema: bool = True,
        **kw: Any,
    ) -> str:
        """Handle CUBRID FK auto-index collision for UNIQUE indexes.

        CUBRID creates a non-unique B-tree index for every FK column set.
        A subsequent non-unique ``CREATE INDEX`` on the same columns is
        accepted (redundant but harmless).  However, ``CREATE UNIQUE INDEX``
        fails with::

            Index "fk_..." already defined for class "dba.table". (errno=-272)

        ``ALTER TABLE ... ADD CONSTRAINT UNIQUE`` also fails on the same
        column set, so the only way to get uniqueness on FK columns is via
        an inline ``UNIQUE`` keyword in ``CREATE TABLE``.

        This hook only intervenes for **UNIQUE** indexes that exactly match
        an FK column set — raising a clear ``CompileError`` with guidance.
        Non-unique indexes are passed through to CUBRID as-is.

        Closes #355.

        CUBRID (10.2 through 11.4) also has no ``CREATE INDEX IF NOT EXISTS``;
        a requested ``if_not_exists`` raises ``CompileError`` like
        ``if_exists`` in :meth:`visit_drop_index` (#540).
        """
        if create.if_not_exists:
            raise CompileError(
                "CUBRID does not support CREATE INDEX IF NOT EXISTS; "
                "check inspect(conn).has_index() before creating, "
                "or use Index.create(checkfirst=True), instead"
            )
        index = create.element
        table = index.table

        if index.unique and table is not None:
            idx_col_names = tuple(c.name for c in index.columns)
            for fk in table.foreign_key_constraints:
                fk_col_names = tuple(c.parent.name for c in fk.elements)
                if idx_col_names == fk_col_names:
                    cols = ", ".join(idx_col_names)
                    if len(idx_col_names) == 1:
                        hint = (
                            "Declare the column with unique=True "
                            "instead of using a separate Index(..., unique=True)."
                        )
                    else:
                        hint = (
                            "Use a table-level UniqueConstraint(%s) "
                            "instead of Index(..., unique=True)." % cols
                        )
                    raise CompileError(
                        "CUBRID cannot create a UNIQUE index on columns "
                        "that already have an FK auto-index (%s). %s" % (cols, hint)
                    )

        length = index.dialect_options["cubrid"].get("length")
        where = index.dialect_options["cubrid"].get("where")
        if length is None:
            text = cast(_BaseDDLCompiler, super()).visit_create_index(
                create,
                include_schema=include_schema,
                include_table_schema=include_table_schema,
                **kw,
            )
        else:
            text = self._create_prefix_length_index(
                index, length, include_schema, include_table_schema
            )
        if where is not None:
            # CUBRID filtered index: CREATE INDEX ... (cols) WHERE <cond> (#869).
            if index.unique:
                raise CompileError("CUBRID does not support a UNIQUE filtered index (cubrid_where)")
            if isinstance(where, str):
                where = text_clause(where)
            text += " WHERE " + self.sql_compiler.process(
                where, include_table=False, literal_binds=True
            )
        return text

    def _create_prefix_length_index(
        self, index: Any, length: Any, include_schema: bool, include_table_schema: bool
    ) -> str:
        """Render ``CREATE INDEX`` with ``cubrid_length`` key prefixes (#869).

        *length* is one prefix length for every column key or a mapping of
        column name to length; CUBRID writes the prefix as ``col(n)``, before
        ``DESC``.
        """
        self._verify_index_table(index)
        if isinstance(length, dict):
            # Every mapped key must be a plain column key of the index, or the
            # prefix would silently disappear (#869).
            plain = {
                getattr(expr, "element", expr).name
                for expr in index.expressions
                if isinstance(getattr(expr, "element", expr), elements.ColumnClause)
            }
            # Keep each key with its own value: sorting stringified keys and
            # then indexing the mapping with them leaks a KeyError for a
            # non-string key (or reads another entry's value) before the
            # CompileError below is built.
            invalid = sorted(
                (
                    (key, value)
                    for key, value in length.items()
                    if type(value) is not int or value < 1
                ),
                key=lambda item: (str(item[0]), repr(item[0])),
            )
            if invalid:
                raise CompileError(
                    "cubrid_length needs a positive integer per column key; got %s for %s"
                    % (
                        ", ".join(repr(value) for _key, value in invalid),
                        ", ".join(
                            key if isinstance(key, str) else repr(key) for key, _value in invalid
                        ),
                    )
                )
            unknown = sorted(str(key) for key in length if key not in plain)
            if unknown:
                raise CompileError(
                    "cubrid_length names %s, which %s not a plain column key of index %r"
                    % (", ".join(unknown), "is" if len(unknown) == 1 else "are", index.name)
                )
        keys = []
        for expr in index.expressions:
            column, modifier = expr, ""
            if isinstance(expr, elements.UnaryExpression) and expr.modifier in (
                operators.desc_op,
                operators.asc_op,
            ):
                column = expr.element
                modifier = " DESC" if expr.modifier is operators.desc_op else " ASC"
            rendered = self.sql_compiler.process(column, include_table=False, literal_binds=True)
            name = column.name if isinstance(column, elements.ColumnClause) else None
            prefix = length.get(name) if isinstance(length, dict) else length
            if prefix is not None:
                if name is None or type(prefix) is not int or prefix < 1:
                    raise CompileError(
                        "cubrid_length needs a positive integer per column key, got %r for %r"
                        % (prefix, rendered)
                    )
                rendered += "(%d)" % prefix
            keys.append(rendered + modifier)
        return "CREATE %sINDEX %s ON %s (%s)" % (
            "UNIQUE " if index.unique else "",
            self._prepared_index_name(index, include_schema=include_schema),
            self.preparer.format_table(index.table, use_schema=include_table_schema),
            ", ".join(keys),
        )

    def visit_drop_index(self, drop: Any, **kw: Any) -> str:
        """Emit ``DROP INDEX <name> ON <table>``.

        CUBRID (10.2 through 11.4) rejects a bare ``DROP INDEX <name>`` with a
        -493 syntax error: an index is scoped to its table, so the table is
        required. CUBRID also has no ``DROP INDEX IF EXISTS``; a requested
        ``if_exists`` raises ``CompileError`` rather than emitting SQL the
        server rejects or silently dropping the guard (a compiler cannot check
        existence). Callers that need the guard can check
        ``inspect(conn).has_index(table, name)`` first.

        Closes #533.
        """
        index = drop.element
        if index.name is None:
            raise CompileError("DROP INDEX requires that the index have a name")
        if index.table is None:
            raise CompileError(
                "CUBRID DROP INDEX requires the index's table "
                "(DROP INDEX <name> ON <table>); index %r is not bound to a table" % index.name
            )
        if drop.if_exists:
            raise CompileError(
                "CUBRID does not support DROP INDEX IF EXISTS; "
                "check inspect(conn).has_index() before dropping instead"
            )
        return "\nDROP INDEX %s ON %s" % (
            self._prepared_index_name(index, include_schema=False),
            self.preparer.format_table(index.table),
        )


class CubridTypeCompiler(compiler.GenericTypeCompiler):
    """TypeCompiler for CUBRID data types."""

    def visit_BOOLEAN(self, type_: Any, **kw: Any) -> str:
        # CUBRID has no native BOOLEAN; map to SMALLINT.
        return self.visit_SMALLINT(type_)

    def _render_native_enum(self, type_: Any) -> str:
        # CUBRID native ENUM('a', 'b', ...) — supported on 10.2–11.4. Labels
        # are string literals, escaped as render_literal_value() does (#863).
        double_backslashes = not getattr(self.dialect, "no_backslash_escapes", True)

        def _quote(element: str) -> str:
            element = element.replace("'", "''")
            if double_backslashes:
                element = element.replace("\\", "\\\\")
            return "'" + element + "'"

        return "ENUM(%s)" % ", ".join(_quote(e) for e in type_.enums)

    def visit_enum(self, type_: Any, **kw: Any) -> str:
        # sqltypes.Enum dispatches here (__visit_name__ is lowercase "enum").
        if getattr(type_, "native_enum", True):
            return self._render_native_enum(type_)
        return super().visit_enum(type_, **kw)

    def visit_ENUM(self, type_: Any, **kw: Any) -> str:
        # The dialect-level ENUM type (and ischema reflection) land here.
        return self._render_native_enum(type_)

    @staticmethod
    def _validate_numeric_precision_scale(type_: Any, ddl_name: str) -> None:
        precision = type_.precision
        scale = type_.scale
        if precision is None:
            if scale is not None:
                raise CompileError(
                    f"CUBRID {ddl_name} scale ({scale}) requires a precision; "
                    f"specify both precision and scale, e.g. {ddl_name}(15, {scale})"
                )
            return
        if precision < 1 or precision > 38:
            raise CompileError(
                f"CUBRID does not support {ddl_name} precision {precision}; "
                "use a precision between 1 and 38"
            )

    def _compile_numeric(self, type_: Any, ddl_name: str) -> str:
        self._validate_numeric_precision_scale(type_, ddl_name)
        if type_.precision is None:
            return ddl_name
        elif type_.scale is None:
            return f"{ddl_name}({type_.precision})"
        else:
            return f"{ddl_name}({type_.precision}, {type_.scale})"

    def visit_NUMERIC(self, type_: Any, **kw: Any) -> str:
        return self._compile_numeric(type_, "NUMERIC")

    def visit_DECIMAL(self, type_: Any, **kw: Any) -> str:
        return self._compile_numeric(type_, "DECIMAL")

    def visit_FLOAT(self, type_: Any, **kw: Any) -> str:
        if type_.precision is None:
            return "FLOAT"
        else:
            return f"FLOAT({type_.precision})"

    def visit_DOUBLE(self, type_: Any, **kw: Any) -> str:
        return "DOUBLE"

    visit_double = visit_DOUBLE

    def visit_MONETARY(self, type_: Any, **kw: Any) -> str:
        return "MONETARY"

    def visit_SMALLINT(self, type_: Any, **kw: Any) -> str:
        return "SMALLINT"

    def visit_BIGINT(self, type_: Any, **kw: Any) -> str:
        return "BIGINT"

    def visit_BIT(self, type_: Any, **kw: Any) -> str:
        ddl_name = "BIT VARYING" if type_.varying else "BIT"
        hint = "an unlimited BIT VARYING" if type_.varying else "the default BIT(1)"
        self._reject_nonpositive_length(
            type_, ddl_name, default_hint=f"omit the length to get {hint}"
        )
        if type_.varying:
            compiled = "BIT VARYING"
            if type_.length is not None:
                compiled += f"({type_.length})"
        else:
            compiled = f"BIT({type_.length})"
        return compiled

    def visit_datetime(self, type_: Any, **kw: Any) -> str:
        if getattr(type_, "timezone", False):
            return "DATETIMETZ"
        return "DATETIME"

    def visit_DATETIME(self, type_: Any, **kw: Any) -> str:
        if getattr(type_, "timezone", False):
            return "DATETIMETZ"
        return "DATETIME"

    def visit_DATE(self, type_: Any, **kw: Any) -> str:
        return "DATE"

    def visit_TIME(self, type_: Any, **kw: Any) -> str:
        return "TIME"

    def visit_TIMESTAMP(self, type_: Any, **kw: Any) -> str:
        if getattr(type_, "timezone", False):
            return "TIMESTAMPLTZ"
        return "TIMESTAMP"

    def visit_TIMESTAMPTZ(self, type_: Any, **kw: Any) -> str:
        return "TIMESTAMPTZ"

    def visit_TIMESTAMPLTZ(self, type_: Any, **kw: Any) -> str:
        return "TIMESTAMPLTZ"

    def visit_DATETIMETZ(self, type_: Any, **kw: Any) -> str:
        return "DATETIMETZ"

    def visit_DATETIMELTZ(self, type_: Any, **kw: Any) -> str:
        return "DATETIMELTZ"

    @staticmethod
    def _reject_nonpositive_length(
        type_: Any, ddl_name: str, default_hint: str | None = None
    ) -> None:
        # ``length=None`` means "not specified" and gets the documented default;
        # explicit zero/negative lengths are invalid CUBRID DDL and must fail locally.
        length = type_.length
        if length is not None and length <= 0:
            if default_hint is None:
                default_hint = f"omit the length to get the default {ddl_name}(4096)"
            raise CompileError(
                f"CUBRID does not support {ddl_name}({length}); use a length of at least 1, "
                f"or {default_hint}"
            )

    def visit_VARCHAR(self, type_: Any, **kw: Any) -> str:
        if hasattr(type_, "national") and type_.national:
            return self.visit_NVARCHAR(type_)
        self._reject_nonpositive_length(type_, "VARCHAR")
        if type_.length is not None:
            return "VARCHAR(%d)" % type_.length
        else:
            return "VARCHAR(4096)"

    def visit_CHAR(self, type_: Any, **kw: Any) -> str:
        if hasattr(type_, "national") and type_.national:
            return self.visit_NCHAR(type_)
        self._reject_nonpositive_length(
            type_, "CHAR", default_hint="omit the length to emit bare CHAR"
        )
        if type_.length is not None:
            return f"CHAR({type_.length})"
        else:
            return "CHAR"

    def visit_NVARCHAR(self, type_: Any, **kw: Any) -> str:
        self._reject_nonpositive_length(type_, "NCHAR VARYING")
        if type_.length is not None:
            return f"NCHAR VARYING({type_.length})"
        else:
            return "NCHAR VARYING(4096)"

    def visit_NCHAR(self, type_: Any, **kw: Any) -> str:
        self._reject_nonpositive_length(
            type_, "NCHAR", default_hint="omit the length to emit bare NCHAR"
        )
        if type_.length is not None:
            return f"NCHAR({type_.length})"
        else:
            return "NCHAR"

    def visit_OBJECT(self, type_: Any, **kw: Any) -> str:
        return "OBJECT"

    def visit_large_binary(self, type_: Any, **kw: Any) -> str:
        return self.visit_BLOB(type_)

    def visit_text(self, type_: Any, **kw: Any) -> str:
        return self.visit_STRING(type_)

    # CUBRID has no TEXT type ("TEXT is not defined"). GenericTypeCompiler
    # routes ``UnicodeText`` (visit_unicode_text) and ``sqltypes.TEXT`` to
    # visit_TEXT, so map both to STRING like ``Text`` (#534). CUBRID strings
    # use the database charset, so there is no separate national text type.
    def visit_TEXT(self, type_: Any, **kw: Any) -> str:
        return self.visit_STRING(type_)

    def visit_unicode_text(self, type_: Any, **kw: Any) -> str:
        return self.visit_STRING(type_)

    # CUBRID has no BINARY/VARBINARY ("BINARY" is a syntax error, "VARBINARY"
    # is not defined). Map them to CUBRID's bit strings, whose length is in
    # bits: BINARY(n) -> BIT(n*8), VARBINARY(n) -> BIT VARYING(n*8) (#545).
    # Both drivers bind and return BIT values as ``bytes``.
    def visit_BINARY(self, type_: Any, **kw: Any) -> str:
        self._reject_nonpositive_length(
            type_, "BINARY", default_hint="omit the length to get the default BINARY(1)"
        )
        return "BIT(%d)" % ((type_.length or 1) * 8)

    def visit_VARBINARY(self, type_: Any, **kw: Any) -> str:
        self._reject_nonpositive_length(
            type_, "VARBINARY", default_hint="omit the length to emit bare BIT VARYING"
        )
        if type_.length is None:
            return "BIT VARYING"
        return "BIT VARYING(%d)" % (type_.length * 8)

    # CUBRID has no UUID type. ``sa.UUID`` gets the same CHAR(32) storage as
    # ``sa.Uuid``; the dialect has no native UUID support, so SQLAlchemy's
    # Uuid bind/result processors convert to and from 32-char hex (#545).
    def visit_UUID(self, type_: Any, **kw: Any) -> str:
        return "CHAR(32)"

    def visit_BLOB(self, type_: Any, **kw: Any) -> str:
        return "BLOB"

    def visit_CLOB(self, type_: Any, **kw: Any) -> str:
        return "CLOB"

    def visit_STRING(self, type_: Any, **kw: Any) -> str:
        if hasattr(type_, "national") and type_.national:
            return self.visit_NVARCHAR(type_)
        return "STRING"

    def visit_SET(self, type_: Any, **kw: Any) -> str:
        return self._visit_collection(type_, "SET", **kw)

    def visit_MULTISET(self, type_: Any, **kw: Any) -> str:
        return self._visit_collection(type_, "MULTISET", **kw)

    def visit_SEQUENCE(self, type_: Any, **kw: Any) -> str:
        return self._visit_collection(type_, "SEQUENCE", **kw)

    def _visit_collection(self, type_: Any, collection_type: str, **kw: Any) -> str:
        """Compile CUBRID collection types (SET, MULTISET, LIST/SEQUENCE).

        See: https://www.cubrid.org/manual/en/11.0/sql/datatype.html#collection-types
        """
        parts = []
        for value in type_._ddl_values:
            if isinstance(value, str):
                parts.append(value)
            else:
                parts.append(self.process(value, **kw))
        return f"{collection_type}({','.join(parts)})"

    def visit_JSON(self, type_: Any, **kw: Any) -> str:
        return "JSON"
