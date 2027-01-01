"""Appends a ``/* key='value',... */`` comment to each SQL statement, naming what issued it.

The plugin runner tags the queries a handler or agent issues with its plugin, so Postgres's
own views and slow query log say which plugin a statement came from. One execute wrapper goes
on every database connection as it opens, and reads what to write from a ContextVar.

home-app, a separate process, does the same for its requests and tasks in ``app.sql_tags``.
"""

import urllib.parse
from collections.abc import Callable, Generator
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

from django.db.backends.base.base import BaseDatabaseWrapper

_tags: ContextVar[dict[str, str] | None] = ContextVar("sql_tags", default=None)


def current_tags() -> dict[str, str]:
    """The tags put on queries issued now."""
    return _tags.get() or {}


@contextmanager
def query_tags(**tags: str) -> Generator[None, None, None]:
    """Add tags to the queries issued inside the block."""
    token = _tags.set({**current_tags(), **tags})
    try:
        yield
    finally:
        _tags.reset(token)


def add_sql_comment(sql: str, tags: dict[str, str], *, has_params: bool) -> str:
    """Append the tags to a statement, percent-encoded so no value can end the comment."""
    comment = ",".join(
        f"{urllib.parse.quote(key)}='{urllib.parse.quote(value)}'"
        for key, value in sorted(tags.items())
        if value
    )

    if not comment:
        return sql

    if has_params:
        # psycopg reads % as a placeholder, but only in a statement that has parameters.
        comment = comment.replace("%", "%%")

    sql = sql.rstrip()
    if sql.endswith(";"):
        return f"{sql[:-1]} /*{comment}*/;"
    return f"{sql} /*{comment}*/"


def _sql_tags_wrapper(
    execute: Callable[..., Any],
    sql: Any,
    params: Any,
    many: bool,
    context: dict[str, Any],
) -> Any:
    """Database execute wrapper that comments a statement with the current tags."""
    # psycopg also takes bytes and its own sql.Composed objects, which are left as they are.
    if isinstance(sql, str):
        sql = add_sql_comment(sql, current_tags(), has_params=params is not None)

    return execute(sql, params, many, context)


def install_sql_tags(
    sender: type[BaseDatabaseWrapper],
    connection: BaseDatabaseWrapper,
    **kwargs: Any,
) -> None:
    """Signal handler: installs the execute wrapper on each new database connection."""
    if _sql_tags_wrapper not in connection.execute_wrappers:
        connection.execute_wrappers.append(_sql_tags_wrapper)


# The runner tags queries on a plugin's behalf, so plugins get nothing from this module and
# cannot set or change their tags.
__exports__ = ()
