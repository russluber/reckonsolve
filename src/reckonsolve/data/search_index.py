"""Rebuildable FTS5 projection derived from canonical Prediction history."""

from __future__ import annotations

import sqlite3
from collections import Counter
from collections.abc import Iterable, Sequence

from reckonsolve.clock import format_utc, parse_utc
from reckonsolve.domain.search import (
    SearchDocument,
    SearchSourceKind,
    normalize_search_literal,
)

from .batches import id_batches, read_journal_corrections
from .forecast_contracts import check_forecast_contract_integrity, quantile_tables_exist
from .migrations import Migration, validate_current_archive

SEARCH_PROJECTION_VERSION = 3


class SearchIndexError(sqlite3.DatabaseError):
    """Base class for explicit search capability and repair failures."""


class SearchIndexUnavailableError(SearchIndexError):
    """The running SQLite library does not provide the required FTS5 module."""


class SearchIndexRepairRequiredError(SearchIndexError):
    """The derived index is absent, inconsistent, or otherwise needs rebuilding."""


class SearchIndexBusyError(SearchIndexError):
    """Another local connection temporarily prevents a search read or repair."""


def require_fts5(connection: sqlite3.Connection) -> None:
    """Prove FTS5 exists without changing the canonical database schema."""

    try:
        connection.execute(
            "CREATE VIRTUAL TABLE temp.reckonsolve_fts5_probe USING fts5(body)"
        )
        connection.execute("DROP TABLE temp.reckonsolve_fts5_probe")
    except sqlite3.Error as error:
        raise SearchIndexUnavailableError(
            "This Python SQLite build does not provide the FTS5 search module."
        ) from error


def initialize_search_index(
    connection: sqlite3.Connection, migrations: Sequence[Migration]
) -> bool:
    """Bring a migrated search projection to its expected version before use."""

    object_names = _search_object_names(connection)
    if not object_names:
        return False
    _require_complete_search_schema(object_names)
    if connection.in_transaction:
        raise SearchIndexError(
            "Search-index initialization cannot start inside another transaction."
        )

    connection.execute("BEGIN IMMEDIATE")
    try:
        validate_current_archive(connection, migrations)
        state = connection.execute(
            """
            SELECT projection_version, document_count
            FROM search_index_state
            WHERE singleton_id = 1
            """
        ).fetchone()
        if (
            state is None
            or int(state[0]) != SEARCH_PROJECTION_VERSION
            or int(state[1]) != _search_document_count(connection)
        ):
            _rebuild_validated_index(connection)
        else:
            _refresh_validated_documents(connection)
        try:
            check_search_index(connection)
        except SearchIndexRepairRequiredError:
            # Counts and the projection-version marker cannot detect an
            # equal-sized but incorrect projection. Canonical history is
            # authoritative, so restart/recovery repairs that case before
            # an apparently successful search can return false emptiness.
            _rebuild_validated_index(connection)
            check_search_index(connection)
        connection.execute("COMMIT")
    except BaseException as error:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        if isinstance(error, SearchIndexError):
            raise
        if isinstance(error, sqlite3.Error):
            raise SearchIndexRepairRequiredError(
                "The local search index could not be initialized from canonical data."
            ) from error
        raise
    return True


def refresh_pending_search_documents(connection: sqlite3.Connection) -> None:
    """Replace all dirty Prediction projections inside the caller's transaction."""

    check_forecast_contract_integrity(connection)
    _refresh_validated_documents(connection)


def _refresh_validated_documents(connection: sqlite3.Connection) -> None:
    """Called only after admission in the same write transaction."""
    identifiers = tuple(
        int(row[0])
        for row in connection.execute(
            "SELECT prediction_id FROM search_dirty_predictions ORDER BY prediction_id"
        )
    )
    if not identifiers:
        return
    _require_recorded_document_count(connection)
    for batch in id_batches(connection, identifiers):
        # FTS5 indexes the body only. Delete once per group to avoid scanning
        # every fragment separately for every owner of a renamed tag.
        predicate = (
            "= ?" if len(batch) == 1 else "IN (" + ", ".join("?" for _ in batch) + ")"
        )
        connection.execute(
            f"DELETE FROM prediction_search WHERE prediction_id {predicate}", batch
        )
        for identifier in batch:
            _insert_documents(
                connection, project_prediction_documents(connection, identifier)
            )
        connection.execute(
            f"DELETE FROM search_dirty_predictions WHERE prediction_id {predicate}",
            batch,
        )
    _record_document_count(connection)


def rebuild_search_index(connection: sqlite3.Connection) -> None:
    """Discard and deterministically reproduce every derived document."""

    check_forecast_contract_integrity(connection)
    _rebuild_validated_index(connection)


def _rebuild_validated_index(connection: sqlite3.Connection) -> None:
    connection.execute("DELETE FROM prediction_search")
    prediction_rows = connection.execute(
        "SELECT id FROM predictions ORDER BY id"
    ).fetchall()
    for row in prediction_rows:
        _insert_documents(
            connection,
            project_prediction_documents(connection, int(row[0])),
        )
    connection.execute("DELETE FROM search_dirty_predictions")
    document_count = _search_document_count(connection)
    connection.execute(
        """
        UPDATE search_index_state
        SET projection_version = ?, document_count = ?
        WHERE singleton_id = 1
        """,
        (SEARCH_PROJECTION_VERSION, document_count),
    )
    if connection.execute("SELECT changes()").fetchone()[0] != 1:
        raise SearchIndexRepairRequiredError(
            "The search projection version record is missing."
        )


def check_search_index(
    connection: sqlite3.Connection,
    *,
    verify_projection: bool = True,
) -> None:
    """Verify FTS internals and optionally compare every derived document."""

    _require_complete_search_schema(_search_object_names(connection))
    state = connection.execute(
        """
        SELECT projection_version, document_count
        FROM search_index_state
        WHERE singleton_id = 1
        """
    ).fetchone()
    if state is None or int(state[0]) != SEARCH_PROJECTION_VERSION:
        raise SearchIndexRepairRequiredError(
            "The search index uses an incompatible projection version."
        )
    if connection.execute("SELECT 1 FROM search_dirty_predictions LIMIT 1").fetchone():
        raise SearchIndexRepairRequiredError(
            "The search index has pending canonical changes."
        )
    if int(state[1]) != _search_document_count(connection):
        raise SearchIndexRepairRequiredError(
            "The search index has missing or unexpected documents."
        )
    try:
        connection.execute(
            "INSERT INTO prediction_search(prediction_search) VALUES('integrity-check')"
        )
    except sqlite3.Error as error:
        raise SearchIndexRepairRequiredError(
            "SQLite reported that the local full-text index is inconsistent."
        ) from error

    if not verify_projection:
        return
    # Compare multisets per owner. Only a single Prediction's expected
    # documents need to survive in Python, including duplicate counts.
    actual = iter(
        connection.execute("""
        SELECT prediction_id, source_kind, source_record_id, source_version_id,
               source_sequence, occurred_at, is_superseded, body
        FROM prediction_search ORDER BY CAST(prediction_id AS INTEGER)
    """)
    )
    row = next(actual, None)
    for (identifier,) in connection.execute("SELECT id FROM predictions ORDER BY id"):
        expected = Counter(
            _document_comparison_key(document)
            for document in project_prediction_documents(connection, identifier)
        )
        while row is not None and row["prediction_id"] == identifier:
            key = tuple(row)
            if not expected[key]:
                raise SearchIndexRepairRequiredError(
                    "The search index does not match canonical Prediction history."
                )
            expected[key] -= 1
            row = next(actual, None)
        if any(expected.values()):
            raise SearchIndexRepairRequiredError(
                "The search index does not match canonical Prediction history."
            )
    if row is not None:
        raise SearchIndexRepairRequiredError("The search index has unowned documents.")


_VERSIONED_SOURCES = frozenset(
    (
        SearchSourceKind.QUESTION,
        SearchSourceKind.RESOLUTION_CRITERIA,
        SearchSourceKind.JOURNAL,
        SearchSourceKind.RESOLUTION_NOTES,
        SearchSourceKind.POSTMORTEM,
        SearchSourceKind.INVALIDATION_REASON,
    )
)


def project_prediction_documents(
    connection: sqlite3.Connection,
    prediction_id: int,
) -> tuple[SearchDocument, ...]:
    """Deduplicate wording for retrieval, never for navigation to saved versions."""
    return _read_documents(connection, prediction_id, passage_kind=None)


def read_passage_versions(
    connection: sqlite3.Connection,
    prediction_id: int,
    kind: SearchSourceKind,
) -> tuple[SearchDocument, ...]:
    """Read the canonical source in the same checked snapshot as Detail."""
    return _read_documents(connection, prediction_id, passage_kind=kind)


def _read_documents(
    connection: sqlite3.Connection,
    prediction_id: int,
    *,
    passage_kind: SearchSourceKind | None,
) -> tuple[SearchDocument, ...]:
    prediction = connection.execute(
        """
        SELECT id, question, background, resolution_criteria, created_at, updated_at
        FROM predictions
        WHERE id = ?
        """,
        (prediction_id,),
    ).fetchone()
    if prediction is None:
        return ()

    created_at = parse_utc(str(prediction["created_at"]))
    updated_at = parse_utc(str(prediction["updated_at"]))
    documents: list[SearchDocument] = []
    # Current values are emitted first. A Definition belongs to the Prediction,
    # while each Journal entry has its own independent edit chain.
    seen: set[tuple[SearchSourceKind, int, str]] = set()

    def add(
        source_kind: SearchSourceKind,
        source_record_id: int,
        text: object,
        *,
        source_version_id: int | None = None,
        source_sequence: int | None = None,
        occurred_at=created_at,
        is_superseded: bool = False,
    ) -> None:
        if passage_kind is not None and source_kind is not passage_kind:
            return
        body = "" if text is None else str(text)
        if passage_kind is None and source_kind in _VERSIONED_SOURCES:
            owner = (
                source_record_id
                if source_kind is SearchSourceKind.JOURNAL
                else prediction_id
            )
            key = source_kind, owner, normalize_search_literal(body)
            if is_superseded and key in seen:
                return
            seen.add(key)
        if not body:
            return
        documents.append(
            SearchDocument(
                prediction_id=prediction_id,
                source_kind=source_kind,
                source_record_id=source_record_id,
                source_version_id=source_version_id,
                source_sequence=source_sequence,
                occurred_at=occurred_at,
                is_superseded=is_superseded,
                text=body,
            )
        )

    add(SearchSourceKind.QUESTION, prediction_id, prediction["question"])
    add(
        SearchSourceKind.BACKGROUND,
        prediction_id,
        prediction["background"],
        occurred_at=updated_at,
    )
    add(
        SearchSourceKind.RESOLUTION_CRITERIA,
        prediction_id,
        prediction["resolution_criteria"],
        occurred_at=updated_at,
    )

    if passage_kind in (None, SearchSourceKind.TAG):
        for row in connection.execute(
            """
            SELECT tag.id, tag.display_name
            FROM tags AS tag
            JOIN prediction_tags AS link ON link.tag_id = tag.id
            WHERE link.prediction_id = ?
            ORDER BY tag.normalized_name, tag.id
            """,
            (prediction_id,),
        ).fetchall():
            add(SearchSourceKind.TAG, int(row["id"]), row["display_name"])

    if passage_kind in (None, SearchSourceKind.FORECAST_RATIONALE):
        revision_tables = ("forecast_revisions",)
        if quantile_tables_exist(connection):
            revision_tables += ("numeric_quantile_revisions",)
        for table in revision_tables:
            for row in connection.execute(
                f"""
                SELECT id, sequence, created_at, rationale
                FROM {table}
                WHERE prediction_id = ? AND rationale IS NOT NULL
                ORDER BY sequence
                """,
                (prediction_id,),
            ).fetchall():
                add(
                    SearchSourceKind.FORECAST_RATIONALE,
                    int(row["id"]),
                    row["rationale"],
                    source_sequence=int(row["sequence"]),
                    occurred_at=parse_utc(str(row["created_at"])),
                )

    if passage_kind in (None, SearchSourceKind.FORECAST_REVIEW):
        quantile_join, quantile_sequence = _quantile_anchor_sql(connection, "review")
        for row in connection.execute(
            f"""
            SELECT
                review.id, review.created_at, review.note,
                COALESCE(binary_revision.sequence{quantile_sequence}, NULL) AS sequence
            FROM forecast_reviews AS review
            LEFT JOIN forecast_revisions AS binary_revision
                ON binary_revision.id = review.forecast_revision_id
                AND binary_revision.prediction_id = review.prediction_id
            {quantile_join}
            WHERE review.prediction_id = ? AND review.note IS NOT NULL
            ORDER BY review.id
            """,
            (prediction_id,),
        ).fetchall():
            add(
                SearchSourceKind.FORECAST_REVIEW,
                int(row["id"]),
                row["note"],
                source_sequence=int(row["sequence"]),
                occurred_at=parse_utc(str(row["created_at"])),
            )

    if passage_kind in (None, SearchSourceKind.JOURNAL):
        _append_journal_documents(connection, prediction_id, add)
    if passage_kind in (
        None,
        SearchSourceKind.QUESTION,
        SearchSourceKind.RESOLUTION_CRITERIA,
    ):
        _append_definition_history_documents(connection, prediction_id, add)
    if passage_kind in (
        None,
        SearchSourceKind.RESOLUTION_NOTES,
        SearchSourceKind.POSTMORTEM,
        SearchSourceKind.OUTCOME_CORRECTION_REASON,
    ):
        _append_resolution_documents(connection, prediction_id, add)
    if passage_kind in (None, SearchSourceKind.ONE_SHOT_CORRECTION_NOTE):
        _append_one_shot_correction_notes(connection, prediction_id, add)
    if passage_kind in (None, SearchSourceKind.INVALIDATION_REASON):
        _append_invalidation_documents(connection, prediction_id, add)

    return tuple(documents)


def _append_one_shot_correction_notes(connection, prediction_id: int, add) -> None:
    if not connection.execute(
        "SELECT 1 FROM sqlite_schema WHERE name = 'one_shot_corrections'"
    ).fetchone():
        return
    for row in connection.execute(
        "SELECT id, sequence, corrected_at, note FROM one_shot_corrections WHERE prediction_id = ? AND note IS NOT NULL ORDER BY sequence",
        (prediction_id,),
    ):
        add(
            SearchSourceKind.ONE_SHOT_CORRECTION_NOTE,
            int(row["id"]),
            row["note"],
            source_sequence=int(row["sequence"]),
            occurred_at=parse_utc(str(row["corrected_at"])),
        )


def _append_journal_documents(connection, prediction_id: int, add) -> None:
    quantile_join, quantile_sequence = _quantile_anchor_sql(connection, "entry")
    rows = connection.execute(
        f"""
        SELECT
            entry.id, entry.body, entry.created_at,
            COALESCE(binary_revision.sequence{quantile_sequence}, NULL) AS sequence
        FROM journal_entries AS entry
        LEFT JOIN forecast_revisions AS binary_revision
            ON binary_revision.id = entry.forecast_revision_id
            AND binary_revision.prediction_id = entry.prediction_id
        {quantile_join}
        WHERE entry.prediction_id = ?
        ORDER BY entry.id
        """,
        (prediction_id,),
    ).fetchall()
    if not rows:
        return
    corrections = read_journal_corrections(connection, prediction_id)
    for row in rows:
        entry_id = int(row["id"])
        created_at = parse_utc(str(row["created_at"]))
        versions: list[tuple[int | None, str]] = [(None, str(row["body"]))]
        versions.extend(
            (correction.correction_id, correction.body)
            for correction in corrections.get(entry_id, ())
        )
        current_version_id, current_text = versions[-1]
        add(
            SearchSourceKind.JOURNAL,
            entry_id,
            current_text,
            source_version_id=current_version_id,
            source_sequence=int(row["sequence"]),
            occurred_at=created_at,
        )
        for version_id, text in versions[:-1]:
            add(
                SearchSourceKind.JOURNAL,
                entry_id,
                text,
                source_version_id=version_id,
                source_sequence=int(row["sequence"]),
                occurred_at=created_at,
                is_superseded=True,
            )


def _quantile_anchor_sql(connection, alias: str) -> tuple[str, str]:
    if not quantile_tables_exist(connection):
        return "", ""
    return (
        f"LEFT JOIN numeric_quantile_revisions AS quantile_revision ON quantile_revision.id = {alias}.quantile_revision_id AND quantile_revision.prediction_id = {alias}.prediction_id",
        ", quantile_revision.sequence",
    )


def _append_definition_history_documents(
    connection,
    prediction_id: int,
    add,
) -> None:
    rows = connection.execute(
        """
        SELECT
            id, changed_at, old_question, new_question,
            old_resolution_criteria, new_resolution_criteria
        FROM prediction_definition_changes
        WHERE prediction_id = ?
        ORDER BY id
        """,
        (prediction_id,),
    ).fetchall()
    for kind, fields in (
        (SearchSourceKind.QUESTION, ("old_question", "new_question")),
        (
            SearchSourceKind.RESOLUTION_CRITERIA,
            ("old_resolution_criteria", "new_resolution_criteria"),
        ),
    ):
        for row in rows:
            for field in fields:
                add(
                    kind,
                    int(row["id"]),
                    row[field],
                    source_sequence=int(row["id"]),
                    occurred_at=parse_utc(str(row["changed_at"])),
                    is_superseded=True,
                )


def _append_resolution_documents(connection, prediction_id: int, add) -> None:
    # One-Shot terminal prose follows its transcription snapshot chain, not
    # the deadline-based terminal correction tables.
    has_one_shot = connection.execute(
        "SELECT 1 FROM sqlite_schema WHERE name = 'one_shot_forecast_times'"
    ).fetchone()
    if (
        has_one_shot
        and connection.execute(
            "SELECT 1 FROM one_shot_forecast_times WHERE prediction_id = ?",
            (prediction_id,),
        ).fetchone()
    ):
        for table in ("resolutions", "numeric_resolutions"):
            original = connection.execute(
                f"SELECT * FROM {table} WHERE prediction_id = ?", (prediction_id,)
            ).fetchone()
            if original is None:
                continue
            versions = [
                (
                    None,
                    0,
                    original["resolution_notes"],
                    original["postmortem"],
                    original["resolved_at"],
                )
            ]
            versions.extend(
                (
                    row["id"],
                    row["sequence"],
                    row["new_resolution_notes"],
                    row["new_postmortem"],
                    row["corrected_at"],
                )
                for row in connection.execute(
                    "SELECT * FROM one_shot_corrections WHERE prediction_id = ? AND (new_outcome IS NOT NULL OR new_actual_scaled IS NOT NULL) ORDER BY sequence",
                    (prediction_id,),
                )
            )
            for kind, index in (
                (SearchSourceKind.RESOLUTION_NOTES, 2),
                (SearchSourceKind.POSTMORTEM, 3),
            ):
                _append_terminal_field_versions(
                    add, kind, original["id"], versions, value_index=index
                )
        return
    for resolution_table, correction_table, parent_column, actual_flag in (
        (
            "resolutions",
            "binary_trajectory_resolution_corrections",
            "resolution_id",
            "(outcome_changed OR effective_time_changed)",
        ),
        (
            "numeric_resolutions",
            "numeric_quantile_resolution_corrections",
            "numeric_resolution_id",
            "(actual_value_changed OR effective_time_changed)",
        ),
    ):
        resolution = connection.execute(
            f"""
            SELECT id, resolved_at, resolution_notes, postmortem
            FROM {resolution_table}
            WHERE prediction_id = ?
            """,
            (prediction_id,),
        ).fetchone()
        if resolution is None:
            continue
        resolution_id = int(resolution["id"])
        corrections = connection.execute(
            f"""
            SELECT
                id, sequence, new_resolution_notes, new_postmortem,
                correction_reason, corrected_at, {actual_flag} AS outcome_changed
            FROM {correction_table}
            WHERE {parent_column} = ?
            ORDER BY sequence
            """,
            (resolution_id,),
        ).fetchall()
        versions: list[tuple[int | None, int, object, object, object]] = [
            (
                None,
                0,
                resolution["resolution_notes"],
                resolution["postmortem"],
                resolution["resolved_at"],
            )
        ]
        for correction in corrections:
            versions.append(
                (
                    int(correction["id"]),
                    int(correction["sequence"]),
                    correction["new_resolution_notes"],
                    correction["new_postmortem"],
                    correction["corrected_at"],
                )
            )
            if bool(correction["outcome_changed"]):
                add(
                    SearchSourceKind.OUTCOME_CORRECTION_REASON,
                    int(correction["id"]),
                    correction["correction_reason"],
                    source_sequence=int(correction["sequence"]),
                    occurred_at=parse_utc(str(correction["corrected_at"])),
                )
        _append_terminal_field_versions(
            add,
            SearchSourceKind.RESOLUTION_NOTES,
            resolution_id,
            versions,
            value_index=2,
        )
        _append_terminal_field_versions(
            add,
            SearchSourceKind.POSTMORTEM,
            resolution_id,
            versions,
            value_index=3,
        )


def _append_invalidation_documents(connection, prediction_id: int, add) -> None:
    invalidation = connection.execute(
        """
        SELECT id, invalidated_at, reason
        FROM prediction_invalidations
        WHERE prediction_id = ?
        """,
        (prediction_id,),
    ).fetchone()
    if invalidation is None:
        return
    invalidation_id = int(invalidation["id"])
    versions: list[tuple[int | None, int, object, object]] = [
        (None, 0, invalidation["reason"], invalidation["invalidated_at"])
    ]
    for correction in connection.execute(
        """
        SELECT id, sequence, new_reason, corrected_at
        FROM invalidation_reason_corrections
        WHERE invalidation_id = ?
        ORDER BY sequence
        """,
        (invalidation_id,),
    ).fetchall():
        versions.append(
            (
                int(correction["id"]),
                int(correction["sequence"]),
                correction["new_reason"],
                correction["corrected_at"],
            )
        )
    current_version_id, current_sequence, current_value, current_time = versions[-1]
    add(
        SearchSourceKind.INVALIDATION_REASON,
        invalidation_id,
        current_value,
        source_version_id=current_version_id,
        source_sequence=current_sequence,
        occurred_at=parse_utc(str(current_time)),
    )
    for version_id, sequence, value, occurred_at in versions[:-1]:
        add(
            SearchSourceKind.INVALIDATION_REASON,
            invalidation_id,
            value,
            source_version_id=version_id,
            source_sequence=sequence,
            occurred_at=parse_utc(str(occurred_at)),
            is_superseded=True,
        )


def _append_terminal_field_versions(
    add,
    source_kind: SearchSourceKind,
    source_record_id: int,
    versions: list[tuple[int | None, int, object, object, object]],
    *,
    value_index: int,
) -> None:
    current = versions[-1]
    current_value = current[value_index]
    add(
        source_kind,
        source_record_id,
        current_value,
        source_version_id=current[0],
        source_sequence=current[1],
        occurred_at=parse_utc(str(current[4])),
    )
    for version in versions[:-1]:
        value = version[value_index]
        add(
            source_kind,
            source_record_id,
            value,
            source_version_id=version[0],
            source_sequence=version[1],
            occurred_at=parse_utc(str(version[4])),
            is_superseded=True,
        )


def _insert_documents(
    connection: sqlite3.Connection,
    documents: Iterable[SearchDocument],
) -> None:
    connection.executemany(
        """
        INSERT INTO prediction_search (
            prediction_id, source_kind, source_record_id,
            source_version_id, source_sequence, occurred_at,
            is_superseded, body
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            (
                document.prediction_id,
                document.source_kind.value,
                document.source_record_id,
                document.source_version_id,
                document.source_sequence,
                None
                if document.occurred_at is None
                else format_utc(document.occurred_at),
                int(document.is_superseded),
                document.text,
            )
            for document in documents
        ),
    )


def _document_comparison_key(document: SearchDocument) -> tuple[object, ...]:
    return (
        document.prediction_id,
        document.source_kind.value,
        document.source_record_id,
        document.source_version_id,
        document.source_sequence,
        None if document.occurred_at is None else format_utc(document.occurred_at),
        document.is_superseded,
        document.text,
    )


def _search_object_names(connection: sqlite3.Connection) -> set[str]:
    names = connection.execute(
        """
        SELECT name
        FROM sqlite_schema
        WHERE name IN (
            'search_index_state',
            'search_dirty_predictions',
            'prediction_search',
            'prediction_search_vocabulary'
        )
        """
    ).fetchall()
    return {str(row[0]) for row in names}


def _require_complete_search_schema(object_names: set[str]) -> None:
    required = {
        "search_index_state",
        "search_dirty_predictions",
        "prediction_search",
        "prediction_search_vocabulary",
    }
    if object_names != required:
        raise SearchIndexRepairRequiredError(
            "The local search schema is incomplete and requires repair."
        )


def _search_document_count(connection: sqlite3.Connection) -> int:
    return int(
        connection.execute("SELECT COUNT(*) FROM prediction_search").fetchone()[0]
    )


def _require_recorded_document_count(connection: sqlite3.Connection) -> None:
    state = connection.execute(
        """
        SELECT projection_version, document_count
        FROM search_index_state
        WHERE singleton_id = 1
        """
    ).fetchone()
    if (
        state is None
        or int(state[0]) != SEARCH_PROJECTION_VERSION
        or int(state[1]) != _search_document_count(connection)
    ):
        raise SearchIndexRepairRequiredError(
            "The local search index is inconsistent and requires repair."
        )


def _record_document_count(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        UPDATE search_index_state
        SET document_count = ?
        WHERE singleton_id = 1 AND projection_version = ?
        """,
        (_search_document_count(connection), SEARCH_PROJECTION_VERSION),
    )
    if connection.execute("SELECT changes()").fetchone()[0] != 1:
        raise SearchIndexRepairRequiredError(
            "The search projection version record is missing or incompatible."
        )
