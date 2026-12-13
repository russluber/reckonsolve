from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import pytest
from supported_fixtures import create_binary, create_numeric

from reckonsolve.application.errors import SearchUnavailableError
from reckonsolve.application.predictions import PredictionOperations
from reckonsolve.data.database import Database
from reckonsolve.data.search_index import SearchIndexRepairRequiredError
from reckonsolve.domain.browser import ArchiveDateMeaning, ArchiveTagMatchMode
from reckonsolve.domain.predictions import (
    BinaryOutcome,
    PredictionStatus,
    PredictionType,
)
from reckonsolve.domain.search import SearchMatchMode, SearchSourceKind

NOW = datetime(2026, 8, 27, 18, tzinfo=UTC)


@dataclass(frozen=True)
class FixedClock:
    instant: datetime = NOW

    def now(self) -> datetime:
        return self.instant


def _operations(database: Database) -> PredictionOperations:
    return PredictionOperations(database, FixedClock(), UTC)


def _matching_ids(results) -> list[int]:
    return [hit.prediction.prediction_id for hit in results.hits]


def test_binary_search_projects_every_source_and_hides_superseded_text_by_default(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    created = create_binary(
        operations,
        "Will the café orbital launch succeed?",
        60,
        rationale="Astronaut testimony supports the forecast.",
        background="The zephyr dossier contains the background evidence.",
        resolution_criteria="Use the originalcriterion launch certificate.",
        tags=("Spaceflight",),
    )
    operations = PredictionOperations(
        database, FixedClock(NOW + timedelta(minutes=1)), UTC
    )
    revised = operations.revise_forecast(
        created.prediction_id,
        70,
        rationale="Telemetry shows the booster is healthy.",
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.add_forecast_review(
        created.prediction_id,
        note="Reviewnote deliberately retains this probability.",
        expected_revision_id=revised.current_revision_id,
        expected_metadata_version=revised.metadata_version,
    )
    journal = operations.add_journal_entry(
        created.prediction_id,
        "Oldjournal reported a preliminary weather window.",
        expected_revision_id=revised.current_revision_id,
        expected_metadata_version=revised.metadata_version,
    )
    corrected_journal = operations.correct_journal_entry(
        created.prediction_id,
        journal.entry_id,
        "Currentjournal reports a confirmed weather window.",
        expected_correction_id=None,
    )
    updated = operations.update_metadata(
        created.prediction_id,
        question="Will the café orbital mission succeed?",
        background=created.background,
        resolution_criteria="Use the currentcriterion mission certificate.",
        forecast_deadline=created.forecast_deadline,
        expected_resolution=created.expected_resolution,
        tags=created.tags,
        expected_metadata_version=created.metadata_version,
        confirm_meaning_change=True,
    )
    resolved = operations.resolve_prediction(
        created.prediction_id,
        BinaryOutcome.NO,
        use_recorded_time=True,
        resolution_notes="Originalnotes came from the first bulletin.",
        postmortem="Originalpostmortem focused on launch weather.",
        expected_revision_id=updated.current_revision_id,
        expected_metadata_version=updated.metadata_version,
    )
    correction = operations.correct_binary_resolution(
        created.prediction_id,
        BinaryOutcome.YES,
        resolution_notes="Currentnotes use the certified bulletin.",
        postmortem="Currentpostmortem emphasizes source verification.",
        correction_reason="Certificationreason explains the corrected outcome.",
        expected_correction_id=None,
    )
    assert corrected_journal.current_correction_id is not None
    assert correction.current_correction_id is not None
    assert resolved.resolution is not None

    expected_current_sources = {
        "mission": SearchSourceKind.QUESTION,
        "spaceflight": SearchSourceKind.TAG,
        "zephyr": SearchSourceKind.BACKGROUND,
        "currentcriterion": SearchSourceKind.RESOLUTION_CRITERIA,
        "astronaut": SearchSourceKind.FORECAST_RATIONALE,
        "telemetry": SearchSourceKind.FORECAST_RATIONALE,
        "reviewnote": SearchSourceKind.FORECAST_REVIEW,
        "currentjournal": SearchSourceKind.JOURNAL,
        "currentnotes": SearchSourceKind.RESOLUTION_NOTES,
        "currentpostmortem": SearchSourceKind.POSTMORTEM,
        "certificationreason": SearchSourceKind.OUTCOME_CORRECTION_REASON,
    }
    for query, source_kind in expected_current_sources.items():
        results = operations.search_predictions(query)
        assert _matching_ids(results) == [created.prediction_id]
        assert results.hits[0].best_match.document.source_kind is source_kind
        assert not results.hits[0].best_match.document.is_superseded

    presentation = operations.search_predictions("currentpostmortem")
    result_prediction = presentation.hits[0].prediction
    assert result_prediction.probability_percent == 70
    assert result_prediction.binary_outcome is BinaryOutcome.YES
    assert result_prediction.tags == ("Spaceflight",)
    assert presentation.available_tags == ("Spaceflight",)

    for historical_query in (
        "launch",
        "originalcriterion",
        "oldjournal",
        "originalnotes",
        "originalpostmortem",
    ):
        assert operations.search_predictions(historical_query).hits == ()
        historical = operations.search_predictions(
            historical_query, include_superseded=True
        )
        assert _matching_ids(historical) == [created.prediction_id]
        assert historical.hits[0].best_match.document.is_superseded

    database.check_search_index()
    database.close()


def test_numeric_sources_and_actual_value_correction_reason_are_searchable(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    created = create_numeric(
        operations,
        "How many comet observations will be logged?",
        "observations",
        0,
        {5: 1, 25: 2, 50: 4, 75: 7, 95: 9},
        rationale="Initialcomet estimate uses last season.",
    )
    operations = PredictionOperations(
        database, FixedClock(NOW + timedelta(minutes=1)), UTC
    )
    revised = operations.revise_quantile_forecast(
        created.prediction_id,
        {5: 2, 25: 3, 50: 5, 75: 8, 95: 10},
        rationale="Revisednebula estimate uses current conditions.",
        expected_revision_id=created.current_revision.revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.add_numeric_forecast_review(
        created.prediction_id,
        note="Numericreview retains the interval.",
        expected_revision_id=revised.current_revision.revision_id,
        expected_metadata_version=revised.metadata_version,
    )
    operations.add_numeric_journal_entry(
        created.prediction_id,
        "Numericjournal records the observing schedule.",
        expected_revision_id=revised.current_revision.revision_id,
        expected_metadata_version=revised.metadata_version,
    )
    resolved = operations.resolve_numeric_prediction(
        created.prediction_id,
        6,
        use_recorded_time=True,
        resolution_notes="Numericnotes use the preliminary count.",
        postmortem="Numericpostmortem discusses interval width.",
        expected_revision_id=revised.current_revision.revision_id,
        expected_metadata_version=revised.metadata_version,
    )
    operations.correct_numeric_resolution(
        created.prediction_id,
        7,
        resolution_notes="Finalnumericnotes use the audited count.",
        postmortem="Finalnumericpostmortem discusses the missed signal.",
        correction_reason="Recalibrationreason documents the instrument change.",
        expected_correction_id=None,
    )
    assert resolved.resolution is not None

    for query in (
        "initialcomet",
        "revisednebula",
        "numericreview",
        "numericjournal",
        "finalnumericnotes",
        "finalnumericpostmortem",
        "recalibrationreason",
    ):
        assert _matching_ids(operations.search_predictions(query)) == [
            created.prediction_id
        ]
    presentation = operations.search_predictions("finalnumericpostmortem")
    result_prediction = presentation.hits[0].prediction
    assert tuple(map(str, result_prediction.numeric_quantiles.values)) == (
        "2",
        "3",
        "5",
        "8",
        "10",
    )
    assert result_prediction.numeric_unit == "observations"
    assert str(result_prediction.numeric_actual_value) == "7"
    assert operations.search_predictions("numericnotes").hits == ()
    assert _matching_ids(
        operations.search_predictions("numericnotes", include_superseded=True)
    ) == [created.prediction_id]

    database.check_search_index()
    database.close()


def test_invalidation_reason_corrections_obey_history_scope(tmp_path) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    created = create_binary(operations, "Will this source remain valid?", 50)
    operations.invalidate_prediction(
        created.prediction_id,
        reason="Originalinvalidreason was ambiguous.",
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.correct_invalidation_reason(
        created.prediction_id,
        "Currentinvalidreason cites the withdrawn source.",
        expected_correction_id=None,
    )

    current = operations.search_predictions("currentinvalidreason")
    assert _matching_ids(current) == [created.prediction_id]
    assert (
        current.hits[0].best_match.document.source_kind
        is SearchSourceKind.INVALIDATION_REASON
    )
    assert operations.search_predictions("originalinvalidreason").hits == ()
    assert _matching_ids(
        operations.search_predictions("originalinvalidreason", include_superseded=True)
    ) == [created.prediction_id]
    database.close()


def test_words_phrases_prefixes_literals_all_any_and_suggestions(tmp_path) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    split = create_binary(
        operations,
        "Will the café permit arrive---before the mission?",
        55,
    )
    operations.add_journal_entry(
        split.prediction_id,
        "Approved yesterday by the astronautical office.",
        expected_revision_id=split.current_revision_id,
        expected_metadata_version=split.metadata_version,
    )
    phrase = create_binary(
        operations,
        "Will the permit approved jointly remain effective?",
        65,
    )

    assert _matching_ids(operations.search_predictions("CAFÉ")) == [split.prediction_id]
    assert _matching_ids(operations.search_predictions("issio")) == [
        split.prediction_id
    ]
    assert _matching_ids(operations.search_predictions("---")) == [split.prediction_id]
    assert _matching_ids(operations.search_predictions("astron")) == [
        split.prediction_id
    ]
    for ordinary_query in ("50%", "O'Brien", "mission OR *", 'mission "'):
        operations.search_predictions(ordinary_query)
    assert _matching_ids(operations.search_predictions('"permit approved"')) == [
        phrase.prediction_id
    ]

    all_results = operations.search_predictions("mission nonexistentword")
    assert all_results.hits == ()
    assert all_results.any_word_available is True
    any_results = operations.search_predictions(
        "mission nonexistentword", match_mode=SearchMatchMode.ANY
    )
    assert _matching_ids(any_results) == [split.prediction_id]

    suggestion = operations.search_predictions("missoin")
    assert suggestion.hits == ()
    assert suggestion.suggestion == "mission"
    database.close()


def test_exact_current_question_ranks_first_and_results_group_by_prediction(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    exact = create_binary(operations, "Will launch happen", 50)
    repeated = create_binary(
        operations,
        "A different proposition",
        50,
        background="Will launch happen according to the background?",
    )
    operations.add_journal_entry(
        repeated.prediction_id,
        "Will launch happen according to the journal?",
        expected_revision_id=repeated.current_revision_id,
        expected_metadata_version=repeated.metadata_version,
    )

    results = operations.search_predictions('"will launch happen"')

    assert _matching_ids(results) == [exact.prediction_id, repeated.prediction_id]
    assert results.hits[0].best_match.exact_text_match is True
    assert results.hits[1].additional_match_count == 1
    database.close()


def test_search_applies_existing_archive_filters_before_grouped_ranking(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    binary = create_binary(
        operations,
        "Will sharedneedle remain Binary?",
        45,
        tags=("Included",),
    )
    numeric = create_numeric(
        operations,
        "How many sharedneedle items?",
        "items",
        0,
        {5: 1, 25: 1, 50: 2, 75: 3, 95: 3},
        tags=("Excluded",),
    )
    operations.invalidate_prediction(
        binary.prediction_id,
        reason="No longer valid.",
        expected_revision_id=binary.current_revision_id,
        expected_metadata_version=binary.metadata_version,
    )

    filtered = operations.search_predictions(
        "sharedneedle",
        status=PredictionStatus.OPEN,
        tag="excluded",
        prediction_type=PredictionType.NUMERIC,
    )
    no_status_match = operations.search_predictions(
        "sharedneedle",
        status=PredictionStatus.OPEN,
        tag="included",
        prediction_type=PredictionType.BINARY,
    )

    assert _matching_ids(filtered) == [numeric.prediction_id]
    assert no_status_match.hits == ()
    assert filtered.available_tags == ("Excluded", "Included")
    database.close()


def test_search_applies_rich_archive_tags_and_dates_before_ranking(tmp_path) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    binary = create_binary(
        operations,
        "Will archivehail Binary evidence remain useful?",
        45,
        expected_resolution=date(2026, 8, 25),
        tags=("Blue", "Red"),
    )
    numeric = create_numeric(
        operations,
        "How many archivehail observations will arrive?",
        "observations",
        0,
        {5: 1, 25: 1, 50: 2, 75: 3, 95: 3},
        expected_resolution=date(2026, 8, 26),
        tags=("Green", "Red"),
    )

    all_tags = operations.search_predictions(
        "archivehail",
        tags=("red", "blue"),
        tag_match_mode=ArchiveTagMatchMode.ALL,
        date_meaning=ArchiveDateMeaning.EXPECTED_RESOLUTION,
        date_start=date(2026, 8, 25),
        date_end=date(2026, 8, 25),
    )
    any_tags = operations.search_predictions(
        "archivehail",
        tags=("red", "blue"),
        tag_match_mode=ArchiveTagMatchMode.ANY,
        date_meaning=ArchiveDateMeaning.EXPECTED_RESOLUTION,
        date_start=date(2026, 8, 26),
    )

    assert _matching_ids(all_tags) == [binary.prediction_id]
    assert _matching_ids(any_tags) == [numeric.prediction_id]
    database.close()


def test_index_updates_survive_restart_and_sequential_independent_connections(
    tmp_path,
) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    first = Database.open(path)
    second = Database.open(path)
    created = create_binary(
        _operations(first), "Will independent search connections agree?", 50
    )

    assert _matching_ids(_operations(second).search_predictions("independent")) == [
        created.prediction_id
    ]
    second.close()
    first.close()

    reopened = Database.open(path)
    assert _matching_ids(_operations(reopened).search_predictions("independent")) == [
        created.prediction_id
    ]
    reopened.close()


def test_search_reads_under_a_reserved_lock_and_reports_an_exclusive_lock(
    tmp_path,
) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    first = Database.open(path)
    second = Database.open(path)
    created = create_binary(_operations(first), "Will the busy search retry?", 50)
    with second.transaction() as connection:
        connection.execute("PRAGMA busy_timeout = 1")

    with first.transaction() as connection:
        assert _matching_ids(_operations(second).search_predictions("retry")) == [
            created.prediction_id
        ]
    connection.execute("BEGIN EXCLUSIVE")
    try:
        with pytest.raises(SearchUnavailableError, match="busy"):
            _operations(second).search_predictions("retry")
    finally:
        connection.execute("ROLLBACK")

    first.close()
    second.close()


@pytest.mark.parametrize("refresh_retained", [False, True])
def test_deleting_an_untouched_prediction_removes_its_search_documents(
    tmp_path,
    refresh_retained,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    created = create_binary(operations, "Disposable searchable forecast", 50)
    retained = create_binary(operations, "Retained searchable forecast", 55)
    assert _matching_ids(operations.search_predictions("disposable")) == [
        created.prediction_id
    ]

    if refresh_retained:
        # Include a live owner in the same refresh as the disappearing owner.
        database._require_connection().execute(
            "INSERT INTO search_dirty_predictions (prediction_id) VALUES (?)",
            (retained.prediction_id,),
        )
    operations.delete_prediction(
        created.prediction_id,
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
        confirm_permanent_deletion=True,
    )

    assert operations.search_predictions("disposable").hits == ()
    assert _matching_ids(operations.search_predictions("searchable")) == [
        retained.prediction_id
    ]
    database.check_search_index()
    database.close()


def test_index_refresh_failure_rolls_back_the_canonical_write(
    tmp_path, monkeypatch
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)

    def fail_refresh(_connection) -> None:
        raise SearchIndexRepairRequiredError("forced search projection failure")

    with monkeypatch.context() as context:
        context.setattr(
            "reckonsolve.data.database._refresh_validated_documents",
            fail_refresh,
        )
        with pytest.raises(SearchIndexRepairRequiredError):
            create_binary(operations, "This write must roll back", 50)

    assert operations.browse_predictions().predictions == ()
    database.check_search_index()
    database.close()


def test_corrupt_projection_reports_repair_and_rebuild_restores_search(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)
    created = create_binary(operations, "Will repair restore the index?", 50)
    with database.transaction() as connection:
        connection.execute("DELETE FROM prediction_search")

    with pytest.raises(SearchIndexRepairRequiredError):
        database.check_search_index()
    with pytest.raises(SearchUnavailableError):
        operations.search_predictions("repair")

    operations.repair_search_index()
    assert _matching_ids(operations.search_predictions("repair")) == [
        created.prediction_id
    ]
    database.check_search_index()
    database.close()


def test_missing_search_documents_are_rebuilt_from_canonical_data_on_restart(
    tmp_path,
) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    database = Database.open(path)
    created = create_binary(
        _operations(database), "Will startup rebuild missing search documents?", 50
    )
    with database.transaction() as connection:
        connection.execute("DELETE FROM prediction_search")
    database.close()

    reopened = Database.open(path)
    assert _matching_ids(_operations(reopened).search_predictions("startup")) == [
        created.prediction_id
    ]
    reopened.check_search_index()
    reopened.close()


def test_equal_sized_incorrect_projection_is_rebuilt_on_restart(tmp_path) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    database = Database.open(path)
    created = create_binary(
        _operations(database),
        "Will canonical history repair an equal-sized projection?",
        50,
    )
    with database.transaction() as connection:
        connection.execute(
            """
            UPDATE prediction_search
            SET body = 'incorrect disposable projection'
            WHERE prediction_id = ? AND source_kind = 'question'
            """,
            (created.prediction_id,),
        )
    with pytest.raises(SearchIndexRepairRequiredError, match="does not match"):
        database.check_search_index()
    database.close()

    reopened = Database.open(path)
    assert _matching_ids(_operations(reopened).search_predictions("canonical")) == [
        created.prediction_id
    ]
    assert _operations(reopened).search_predictions("incorrect").hits == ()
    reopened.check_search_index()
    reopened.close()


def test_stale_projection_state_is_rebuilt_on_restart_and_databases_are_isolated(
    tmp_path,
) -> None:
    stable_path = tmp_path / "stable.sqlite3"
    development_path = tmp_path / "development.sqlite3"
    stable = Database.open(stable_path)
    development = Database.open(development_path)
    stable_created = create_binary(
        _operations(stable), "Stable-only searchable forecast", 50
    )
    create_binary(_operations(development), "Development-only searchable forecast", 50)
    with stable.transaction() as connection:
        connection.execute(
            "UPDATE search_index_state SET projection_version = 0 WHERE singleton_id = 1"
        )
    stable.close()

    reopened = Database.open(stable_path)
    assert _matching_ids(_operations(reopened).search_predictions("stable")) == [
        stable_created.prediction_id
    ]
    assert _operations(reopened).search_predictions("development").hits == ()
    assert _operations(development).search_predictions("stable").hits == ()
    reopened.check_search_index()
    reopened.close()
    development.close()


def test_blank_search_is_empty_and_invalid_mode_is_presentable(tmp_path) -> None:
    database = Database.open(tmp_path / "reckonsolve.sqlite3")
    operations = _operations(database)

    assert operations.search_predictions(" \n ").hits == ()
    with pytest.raises(Exception) as captured:
        operations.search_predictions("text", match_mode="all")  # type: ignore[arg-type]
    assert captured.value.__class__.__name__ == "ValidationError"

    with database.transaction() as connection:
        connection.execute(
            "UPDATE search_index_state SET projection_version = 0 WHERE singleton_id = 1"
        )
    with pytest.raises(SearchUnavailableError):
        operations.search_predictions("text")
    database.close()
