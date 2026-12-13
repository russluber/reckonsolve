"""Translate identified transient read failures without disguising other faults."""

import sqlite3
from collections.abc import Callable
from contextlib import contextmanager
from functools import wraps

from .errors import DatabaseBusyError


def expected_database_read[**P, T](operation: Callable[P, T]) -> Callable[P, T]:
    """Keep SQLite busy/locked errors inside the presentation error boundary.

    Extended SQLite error codes retain their primary code in the low byte.
    Other storage failures and compatibility refusals must keep their meaning;
    they are not evidence that rebuilding the search projection would help.
    """

    @wraps(operation)
    def perform(*args: P.args, **kwargs: P.kwargs) -> T:
        with translate_read_errors():
            return operation(*args, **kwargs)

    return perform


@contextmanager
def translate_read_errors():
    try:
        yield
    except sqlite3.Error as error:
        if not database_busy(error):
            raise
        raise DatabaseBusyError(
            "The database is busy with another Reckonsolve action. "
            "Wait a moment and try again."
        ) from error


def database_busy(error: sqlite3.Error) -> bool:
    return (getattr(error, "sqlite_errorcode", 0) & 0xFF) in (
        sqlite3.SQLITE_BUSY,
        sqlite3.SQLITE_LOCKED,
    )
