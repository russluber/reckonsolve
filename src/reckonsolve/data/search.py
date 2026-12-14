"""Purpose-specific read access to the derived Prediction search projection."""

from __future__ import annotations

import sqlite3
from collections import Counter
from dataclasses import dataclass
from datetime import date
from itertools import groupby

from reckonsolve.clock import parse_utc
from reckonsolve.domain.browser import PredictionBrowserSnapshot
from reckonsolve.domain.predictions import (
    BinaryOutcome,
    PredictionStatus,
    PredictionType,
)
from reckonsolve.domain.search import (
    ParsedSearchText,
    SearchClause,
    SearchDocument,
    SearchFragmentCandidate,
    SearchPrediction,
    SearchSourceKind,
    normalize_search_literal,
    search_tokens,
)

from .batches import id_batches
from .database import Database
from .forecast_contracts import (
    binary_corrections_relation,
    map_stored_contract,
)
from .one_shot_archive import read_archive as read_one_shot_archive
from .quantile_archive import read_archive as read_quantile_archive
from .search_index import (
    SEARCH_PROJECTION_VERSION,
    SearchIndexBusyError,
    SearchIndexError,
    SearchIndexRepairRequiredError,
)
from .terminal_history import effective_postmortem_sql


@dataclass(slots=True)
class _CandidateAccumulator:
    row_id: int
    document: SearchDocument
    matched_clause_indexes: set[int]
    relevance: float


class SearchRepository:
    """Retrieve explainable fragments without exposing FTS syntax to callers."""

    def __init__(self, database: Database) -> None:
        self._database = database

    def find_candidates(
        self,
        parsed_text: ParsedSearchText,
        *,
        include_superseded: bool,
    ) -> tuple[
        dict[int, SearchPrediction],
        tuple[SearchFragmentCandidate, ...],
        tuple[str, ...],
    ]:
        """Return every candidate needed for Prediction-level coverage ranking."""

        try:
            return self._find_candidates(
                parsed_text,
                include_superseded=include_superseded,
            )
        except SearchIndexError:
            raise
        except sqlite3.Error as error:
            _raise_if_search_busy(error)
            raise SearchIndexRepairRequiredError(
                "The local search index could not complete this query."
            ) from error

    def _find_candidates(
        self,
        parsed_text: ParsedSearchText,
        *,
        include_superseded: bool,
    ) -> tuple[
        dict[int, SearchPrediction],
        tuple[SearchFragmentCandidate, ...],
        tuple[str, ...],
    ]:
        """Read through the shared caller-snapshot implementation."""
        records = {}
        with self._database.read_snapshot(one_shots=records) as connection:
            return read_search_candidates(
                connection,
                parsed_text,
                one_shots=records,
                include_superseded=include_superseded,
            )

    def suggest_spelling(
        self,
        parsed_text: ParsedSearchText,
        *,
        include_superseded: bool,
    ) -> str | None:
        """Suggest one corpus word for a simple one-edit zero-result query."""

        try:
            return self._suggest_spelling(
                parsed_text,
                include_superseded=include_superseded,
            )
        except SearchIndexError:
            raise
        except sqlite3.Error as error:
            _raise_if_search_busy(error)
            raise SearchIndexRepairRequiredError(
                "The local search index could not derive a spelling suggestion."
            ) from error

    def _suggest_spelling(
        self,
        parsed_text: ParsedSearchText,
        *,
        include_superseded: bool,
    ) -> str | None:
        """Read through the shared caller-snapshot implementation."""
        with self._database.read_snapshot() as connection:
            return read_spelling_suggestion(
                connection, parsed_text, include_superseded=include_superseded
            )


def _fts_query(clause: SearchClause) -> str:
    phrase = '"' + " ".join(clause.tokens).replace('"', '""') + '"'
    return phrase + ("*" if clause.is_prefix and not clause.is_phrase else "")


def _merge_candidate(
    candidates: dict[int, _CandidateAccumulator],
    row,
    *,
    clause_index: int | None,
) -> None:
    row_id = int(row["rowid"])
    existing = candidates.get(row_id)
    if existing is None:
        existing = _CandidateAccumulator(
            row_id=row_id,
            document=_map_document(row),
            matched_clause_indexes=set(),
            relevance=float(row["relevance"]),
        )
        candidates[row_id] = existing
    else:
        existing.relevance = min(existing.relevance, float(row["relevance"]))
    if clause_index is not None:
        existing.matched_clause_indexes.add(clause_index)


def _map_document(row) -> SearchDocument:
    return SearchDocument(
        prediction_id=int(row["prediction_id"]),
        source_kind=SearchSourceKind(str(row["source_kind"])),
        source_record_id=int(row["source_record_id"]),
        source_version_id=(
            None if row["source_version_id"] is None else int(row["source_version_id"])
        ),
        source_sequence=(
            None if row["source_sequence"] is None else int(row["source_sequence"])
        ),
        occurred_at=(
            None if row["occurred_at"] is None else parse_utc(str(row["occurred_at"]))
        ),
        is_superseded=bool(int(row["is_superseded"])),
        text=str(row["body"]),
    )


def _select_predictions(
    connection,
    prediction_ids: list[int],
    one_shots: dict,
) -> dict[int, SearchPrediction]:
    predictions = {}
    for batch in id_batches(connection, tuple(prediction_ids)):
        predictions.update(_select_prediction_batch(connection, batch, one_shots))
    if len(predictions) != len(prediction_ids):
        raise SearchIndexRepairRequiredError("Search refers to a missing Prediction.")
    return predictions


def _select_prediction_batch(
    connection: sqlite3.Connection, batch: tuple[int, ...], one_shots: dict
) -> dict[int, SearchPrediction]:
    placeholders = ",".join("?" for _ in batch)
    rows = connection.execute(
        f"""
        SELECT
            prediction.id AS prediction_id, contract.forecast_model, contract.scoring_contract, contract.forecast_deadline_at,
            prediction.question,
            prediction.prediction_type,
            prediction.status,
            prediction.created_at,
            prediction.forecast_deadline,
            prediction.expected_resolution,
            current_revision.probability_percent,
            current_revision.created_at AS latest_revision_at,
            (SELECT MAX(review.created_at)
             FROM forecast_reviews AS review
             WHERE review.prediction_id = prediction.id) AS latest_review_at,
            COALESCE(
                (SELECT resolution.resolved_at
                 FROM resolutions AS resolution
                 WHERE resolution.prediction_id = prediction.id),
                (SELECT invalidation.invalidated_at
                 FROM prediction_invalidations AS invalidation
                 WHERE invalidation.prediction_id = prediction.id)
            ) AS terminal_decision_at,
            CASE
                WHEN prediction.status = 'resolved'
                    AND NOT EXISTS (
                        SELECT 1 FROM postmortem_completions AS completion
                        WHERE completion.prediction_id = prediction.id
                    )
                    AND (
                        SELECT {effective_postmortem_sql(connection)}
                        FROM resolutions AS resolution
                        WHERE resolution.prediction_id = prediction.id
                    ) IS NULL
                THEN 1 ELSE 0
            END AS needs_postmortem,
            (
                SELECT COALESCE(
                    (
                        SELECT correction.new_outcome
                            FROM {binary_corrections_relation(connection)} AS correction
                        WHERE correction.resolution_id = resolution.id
                        ORDER BY correction.sequence DESC
                        LIMIT 1
                    ),
                    resolution.outcome
                )
                FROM resolutions AS resolution
                WHERE resolution.prediction_id = prediction.id
            ) AS binary_outcome
        FROM predictions AS prediction
        JOIN prediction_forecast_contracts AS contract ON contract.prediction_id = prediction.id
            AND contract.forecast_model = 'binary-trajectory-v1'
        JOIN forecast_revisions AS current_revision
            ON current_revision.id = (
                SELECT candidate.id
                FROM forecast_revisions AS candidate
                WHERE candidate.prediction_id = prediction.id
                ORDER BY candidate.sequence DESC
                LIMIT 1
            )
        WHERE prediction.prediction_type = 'binary'
          AND prediction.id IN ({placeholders})
        """,
        batch,
    )
    tag_rows = connection.execute(
        f"""
        SELECT link.prediction_id, tag.display_name
        FROM tags AS tag
        JOIN prediction_tags AS link ON link.tag_id = tag.id
        WHERE link.prediction_id IN ({placeholders})
        ORDER BY tag.normalized_name, tag.id, link.prediction_id
        """,
        batch,
    )
    tags_by_prediction: dict[int, list[str]] = {}
    for tag_row in tag_rows:
        prediction_id = int(tag_row["prediction_id"])
        tags_by_prediction.setdefault(prediction_id, []).append(
            str(tag_row["display_name"])
        )

    predictions: dict[int, SearchPrediction] = {}
    for row in rows:
        prediction_id = int(row["prediction_id"])
        prediction_type = PredictionType(str(row["prediction_type"]))
        predictions[prediction_id] = SearchPrediction(
            forecast_contract=map_stored_contract(row),
            prediction_id=prediction_id,
            question=str(row["question"]),
            prediction_type=prediction_type,
            status=PredictionStatus(str(row["status"])),
            created_at=parse_utc(str(row["created_at"])),
            forecast_deadline=(
                None
                if row["forecast_deadline"] is None
                else date.fromisoformat(str(row["forecast_deadline"]))
            ),
            tags=tuple(tags_by_prediction.get(prediction_id, ())),
            latest_revision_at=parse_utc(str(row["latest_revision_at"])),
            expected_resolution=(
                None
                if row["expected_resolution"] is None
                else date.fromisoformat(str(row["expected_resolution"]))
            ),
            latest_review_at=(
                None
                if row["latest_review_at"] is None
                else parse_utc(str(row["latest_review_at"]))
            ),
            terminal_decision_at=(
                None
                if row["terminal_decision_at"] is None
                else parse_utc(str(row["terminal_decision_at"]))
            ),
            needs_postmortem=bool(row["needs_postmortem"]),
            probability_percent=(
                None
                if row["probability_percent"] is None
                else int(row["probability_percent"])
            ),
            binary_outcome=(
                None
                if row["binary_outcome"] is None
                else BinaryOutcome(str(row["binary_outcome"]))
            ),
        )
    for item in (
        *read_quantile_archive(connection, tags_by_prediction, prediction_ids=batch),
        *read_one_shot_archive(
            connection,
            one_shots=one_shots,
            tags_by_prediction=tags_by_prediction,
            prediction_ids=batch,
        ),
    ):
        binary_outcome = None
        if (
            item.forecast_contract.is_one_shot
            and item.prediction_type is PredictionType.BINARY
        ):
            binary_outcome = one_shots[item.prediction_id].effective.answer
        predictions[item.prediction_id] = SearchPrediction(
            prediction_id=item.prediction_id,
            question=item.question,
            probability_percent=item.probability_percent,
            prediction_type=item.prediction_type,
            status=item.status,
            created_at=item.created_at,
            forecast_deadline=None,
            tags=item.tags,
            latest_revision_at=item.latest_revision_at,
            expected_resolution=item.expected_resolution,
            latest_review_at=item.latest_review_at,
            terminal_decision_at=item.terminal_decision_at,
            numeric_unit=item.numeric_unit,
            forecast_contract=item.forecast_contract,
            numeric_quantiles=item.numeric_quantiles,
            numeric_actual_value=item.numeric_actual_value,
            needs_postmortem=item.needs_postmortem,
            binary_outcome=binary_outcome,
        )
    return predictions


def _require_ready_index(connection) -> None:
    try:
        state = connection.execute(
            """
            SELECT projection_version, document_count
            FROM search_index_state
            WHERE singleton_id = 1
            """
        ).fetchone()
        dirty = connection.execute(
            "SELECT 1 FROM search_dirty_predictions LIMIT 1"
        ).fetchone()
        actual_document_count = int(
            connection.execute("SELECT COUNT(*) FROM prediction_search").fetchone()[0]
        )
    except Exception as error:
        raise SearchIndexRepairRequiredError(
            "The local search index is unavailable and requires repair."
        ) from error
    if (
        state is None
        or int(state[0]) != SEARCH_PROJECTION_VERSION
        or int(state[1]) != actual_document_count
        or dirty is not None
    ):
        raise SearchIndexRepairRequiredError(
            "The local search index is stale and requires repair."
        )


def _edit_distance_at_most_one(left: str, right: str) -> bool:
    if left == right:
        return True
    if abs(len(left) - len(right)) > 1:
        return False
    if len(left) == len(right):
        differences = [
            index
            for index, (a, b) in enumerate(zip(left, right, strict=True))
            if a != b
        ]
        if len(differences) == 1:
            return True
        return (
            len(differences) == 2
            and differences[1] == differences[0] + 1
            and left[differences[0]] == right[differences[1]]
            and left[differences[1]] == right[differences[0]]
        )
    shorter, longer = (left, right) if len(left) < len(right) else (right, left)
    short_index = 0
    long_index = 0
    skipped = False
    while short_index < len(shorter) and long_index < len(longer):
        if shorter[short_index] == longer[long_index]:
            short_index += 1
            long_index += 1
        elif skipped:
            return False
        else:
            skipped = True
            long_index += 1
    return True


def _raise_if_search_busy(error: sqlite3.Error) -> None:
    error_code = getattr(error, "sqlite_errorcode", None)
    if (
        isinstance(error_code, int)
        and error_code & 0xFF in {sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED}
    ) or "locked" in str(error).casefold():
        raise SearchIndexBusyError(
            "The local database is temporarily busy with another connection."
        ) from error


def read_search_candidates(
    connection: sqlite3.Connection,
    parsed_text: ParsedSearchText,
    *,
    include_superseded: bool,
    one_shots: dict,
    browser: PredictionBrowserSnapshot | None = None,
) -> tuple[
    dict[int, SearchPrediction], tuple[SearchFragmentCandidate, ...], tuple[str, ...]
]:
    """Load facts in the existing checked snapshot; open no nested transaction."""
    if parsed_text.is_blank:
        return {}, (), ()
    _require_ready_index(connection)
    candidates: dict[int, _CandidateAccumulator] = {}
    for clause_index, clause in enumerate(parsed_text.clauses):
        for row in connection.execute(
            """
            SELECT
                rowid, prediction_id, source_kind, source_record_id,
                source_version_id, source_sequence, occurred_at,
                is_superseded, body,
                bm25(prediction_search) AS relevance
            FROM prediction_search
            WHERE prediction_search MATCH ?
                AND (? = 1 OR is_superseded = 0)
            """,
            (_fts_query(clause), int(include_superseded)),
        ):
            _merge_candidate(candidates, row, clause_index=clause_index)

    if parsed_text.clauses:
        question_rows = connection.execute(
            """
            SELECT
                rowid, prediction_id, source_kind, source_record_id,
                source_version_id, source_sequence, occurred_at,
                is_superseded, body, 0.0 AS relevance
            FROM prediction_search
            WHERE source_kind = 'question' AND is_superseded = 0
            """
        )
        all_clause_indexes = range(len(parsed_text.clauses))
        for row in question_rows:
            if parsed_text.literal_text in normalize_search_literal(str(row["body"])):
                for clause_index in all_clause_indexes:
                    _merge_candidate(
                        candidates,
                        row,
                        clause_index=clause_index,
                    )
    else:
        # Punctuation-only text has no FTS tokens, so a bounded scan of
        # derived documents preserves ordinary literal behavior.
        rows = connection.execute(
            """
            SELECT
                rowid, prediction_id, source_kind, source_record_id,
                source_version_id, source_sequence, occurred_at,
                is_superseded, body, 0.0 AS relevance
            FROM prediction_search
            WHERE (? = 1 OR is_superseded = 0)
            """,
            (int(include_superseded),),
        )
        for row in rows:
            if parsed_text.literal_text in normalize_search_literal(str(row["body"])):
                _merge_candidate(candidates, row, clause_index=None)

    prediction_ids = sorted(
        {candidate.document.prediction_id for candidate in candidates.values()}
    )
    if browser is None:
        predictions = _select_predictions(connection, prediction_ids, one_shots)
        available_tags = tuple(
            str(row[0])
            for row in connection.execute(
                """
                SELECT display_name
                FROM tags
                WHERE EXISTS (
                    SELECT 1 FROM prediction_tags
                    WHERE prediction_tags.tag_id = tags.id
                )
                ORDER BY normalized_name, id
                """
            )
        )
    else:
        # Journal already has current summaries. Only materialize search facts
        # for owners with at least one candidate fragment.
        wanted = set(prediction_ids)
        predictions = {
            item.prediction_id: SearchPrediction(
                prediction_id=item.prediction_id,
                question=item.question,
                prediction_type=item.prediction_type,
                status=item.status,
                created_at=item.created_at,
                forecast_deadline=item.forecast_deadline,
                tags=item.tags,
                forecast_contract=item.forecast_contract,
            )
            for item in browser.predictions
            if item.prediction_id in wanted
        }
        if len(predictions) != len(wanted):
            raise SearchIndexRepairRequiredError(
                "Search refers to a missing Prediction."
            )
        available_tags = browser.available_tags
    fragment_candidates = []
    for candidate in candidates.values():
        normalized = normalize_search_literal(candidate.document.text)
        fragment_candidates.append(
            SearchFragmentCandidate(
                row_id=candidate.row_id,
                document=candidate.document,
                matched_clause_indexes=frozenset(candidate.matched_clause_indexes),
                relevance=candidate.relevance,
                literal_match=(parsed_text.literal_text in normalized),
                exact_text_match=(parsed_text.literal_text == normalized),
            )
        )
    return predictions, tuple(fragment_candidates), available_tags


def read_spelling_suggestion(
    connection: sqlite3.Connection,
    parsed_text: ParsedSearchText,
    *,
    include_superseded: bool,
) -> str | None:
    """Load facts in the existing checked snapshot; open no nested transaction."""
    if len(parsed_text.clauses) != 1:
        return None
    clause = parsed_text.clauses[0]
    if clause.is_phrase or len(clause.tokens) != 1:
        return None
    query_word = clause.tokens[0]
    if len(query_word) < 4:
        return None
    _require_ready_index(connection)
    rows = connection.execute(
        """
        SELECT body
        FROM prediction_search
        WHERE (? = 1 OR is_superseded = 0)
        """,
        (int(include_superseded),),
    )
    length = len(query_word)
    vocabulary: Counter[str] = Counter()
    # Adjacent identical fragments (e.g. retained rationales) count separately,
    # but only need one tokenization. Keep no body cache or sorted copy.
    for body, copies in groupby(row[0] for row in rows):
        frequency = sum(1 for _ in copies)
        for token in search_tokens(body):
            if abs(len(token) - length) <= 1 and token != query_word:
                vocabulary[token] += frequency
    return min(
        (word for word in vocabulary if _edit_distance_at_most_one(query_word, word)),
        key=lambda word: (-vocabulary[word], word),
        default=None,
    )
