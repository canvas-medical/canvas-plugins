"""Tests for the comments canvas_sdk.utils.sql_tags appends to SQL statements."""

from collections.abc import Generator
from types import SimpleNamespace
from typing import Any

import pytest
from django.db import connection

from canvas_sdk.utils import metrics
from canvas_sdk.utils.sql_tags import (
    _sql_tags_wrapper,
    add_sql_comment,
    current_tags,
    install_sql_tags,
    query_tags,
)


@pytest.fixture
def tagged_connection(db: None) -> Generator[None, None, None]:
    """This thread's connection with the wrapper installed, as it is on every new one."""
    install_sql_tags(type(connection), connection)
    install_sql_tags(type(connection), connection)
    yield
    connection.execute_wrappers.remove(_sql_tags_wrapper)


@pytest.mark.parametrize(
    ("sql", "expected"),
    [
        ("SELECT 1", "SELECT 1 /*event='E',plugin='a'*/"),
        ("SELECT 1;\n", "SELECT 1 /*event='E',plugin='a'*/;"),
    ],
)
def test_tags_are_appended_in_order(sql: str, expected: str) -> None:
    """Tags are sorted, and a trailing semicolon stays last."""
    tags = {"plugin": "a", "event": "E", "handler": ""}
    assert add_sql_comment(sql, tags, has_params=False) == expected


def test_a_statement_without_tags_is_unchanged() -> None:
    """No tags leave the statement as it was."""
    assert add_sql_comment("SELECT 1; ", {}, has_params=True) == "SELECT 1; "


def test_a_value_cannot_end_the_comment() -> None:
    """Quotes and comment delimiters in a value are encoded."""
    commented = add_sql_comment("SELECT 1", {"handler": "a'*/; DROP TABLE x; /*"}, has_params=False)
    assert commented.count("*/") == commented.count("/*") == 1
    assert commented.count("'") == 2


@pytest.mark.parametrize(("has_params", "encoded"), [(False, "%3C"), (True, "%%3C")])
def test_percent_signs_are_doubled_only_for_statements_with_parameters(
    has_params: bool, encoded: str
) -> None:
    """Psycopg halves them only when it fills in parameters."""
    assert (
        add_sql_comment("SELECT 1", {"route": "<"}, has_params=has_params)
        == f"SELECT 1 /*route='{encoded}'*/"
    )


def test_statements_that_are_not_strings_are_left_alone() -> None:
    """Psycopg's own statement objects reach the database as they are."""
    composed = SimpleNamespace()
    with query_tags(plugin="a"):
        sent = _sql_tags_wrapper(lambda sql, *args: sql, composed, None, False, {})
    assert sent is composed


def test_query_tags_nest() -> None:
    """Inner tags win, and leaving each block puts back what was there, error or not."""
    with query_tags(plugin="a", event="e"):
        with pytest.raises(ValueError), query_tags(plugin="b"):
            assert current_tags() == {"plugin": "b", "event": "e"}
            raise ValueError
        assert current_tags() == {"plugin": "a", "event": "e"}
    assert current_tags() == {}


def test_query_timings_still_count_tagged_queries(
    tagged_connection: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """metrics.measure reads the connection's query log, which holds each tagged statement once."""
    counts: dict[str, float] = {}

    def record(self: Any, name: str, delta: float, tags: dict[str, str]) -> None:
        counts[name] = delta

    monkeypatch.setattr(metrics.PipelineProxy, "timing", record)

    with (
        query_tags(plugin="a"),
        metrics.measure("x", track_queries=True),
        connection.cursor() as cursor,
    ):
        cursor.execute("SELECT 1")

    assert counts["plugins.query_count"] == 1
