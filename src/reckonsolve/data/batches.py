"""Shared SQLite batch operations for repositories and the search projection."""

import sqlite3
from collections.abc import Iterator

from reckonsolve.clock import parse_utc
from reckonsolve.domain.predictions import JournalCorrection


def id_batches(
    connection: sqlite3.Connection, ids: tuple[int, ...]
) -> Iterator[tuple[int, ...]]:
    # Leave one binding for the target tag or timestamp.
    limit = max(
        1, min(500, connection.getlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER) - 1)
    )
    for start in range(0, len(ids), limit):
        yield ids[start : start + limit]


def map_journal_correction(row: sqlite3.Row) -> JournalCorrection:
    return JournalCorrection(
        correction_id=int(row["id"]),
        body=str(row["body"]),
        corrected_at=parse_utc(str(row["corrected_at"])),
    )


def read_journal_corrections(
    connection: sqlite3.Connection, prediction_id: int
) -> dict[int, tuple[JournalCorrection, ...]]:
    """Use the Prediction's entries to locate each ordered correction chain."""
    grouped: dict[int, list[JournalCorrection]] = {}
    for row in connection.execute(
        """
        SELECT c.id, c.journal_entry_id, c.body, c.corrected_at
        FROM journal_entries AS e
        JOIN journal_entry_corrections AS c
          ON c.journal_entry_id = e.id AND c.prediction_id = e.prediction_id
        WHERE e.prediction_id = ?
        ORDER BY e.id, c.sequence
        """,
        (prediction_id,),
    ):
        grouped.setdefault(row["journal_entry_id"], []).append(
            map_journal_correction(row)
        )
    return {entry_id: tuple(chain) for entry_id, chain in grouped.items()}
