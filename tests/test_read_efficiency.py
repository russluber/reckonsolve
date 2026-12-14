"""Regression checks for checked read scope, replay, and presentation consistency."""

import sqlite3
from collections import Counter
from contextlib import contextmanager
from datetime import UTC, timedelta
from io import StringIO

import pytest
from journal_corpus import populate_mixed_corpus

from reckonsolve.application.errors import SearchUnavailableError
from reckonsolve.application.performance import PerformanceRequest
from reckonsolve.application.predictions import PredictionOperations
from reckonsolve.cli import _build_parser, _run_list, _run_search, _run_show
from reckonsolve.data import search_index
from reckonsolve.data.database import Database, NestedTransactionError
from reckonsolve.data.forecast_contracts import ForecastContractIntegrityError
from reckonsolve.domain.browser import ArchiveMode, ArchiveQuery
from reckonsolve.domain.journal import JournalRequest, JournalView
from reckonsolve.domain.predictions import BinaryOutcome, PredictionType
from reckonsolve.domain.search import SearchSourceKind
from reckonsolve.identity import DEVELOPMENT_APPLICATION
from reckonsolve.ui.main_window import MainWindow
from reckonsolve.ui.presentation_settings import MemoryPresentationSettings
from reckonsolve.ui.tag_manager import TagManagerDialog


@pytest.fixture
def archive(tmp_path):
    db = Database.open(tmp_path / "mixed.sqlite3")
    try:
        ops, clock = populate_mixed_corpus(db, copies=1)
        yield db, ops, clock
    finally:
        db.close()


@contextmanager
def trace(db):
    statements = []
    connection = db._require_connection()
    connection.set_trace_callback(statements.append)
    try:
        yield statements
    finally:
        connection.set_trace_callback(None)


def assert_one_read(statements):
    assert [sql for sql in statements if sql.startswith("BEGIN")] == ["BEGIN"]
    assert statements.count("COMMIT") == 1
    assert (
        sum("SELECT * FROM one_shot_original_facts" in sql for sql in statements) == 1
    )


def test_sql_work_is_bounded_by_batches_not_individual_owners(tmp_path):
    def counts(copies):
        db = Database.open(tmp_path / f"mixed-{copies}.sqlite3")
        try:
            ops, _ = populate_mixed_corpus(db, copies=copies)
            results = []
            for read in (
                ops.get_stale_threshold_days,
                ops.list_tags,
                ops.browse_predictions,
                lambda: ops.journal.query(JournalRequest()),
                lambda: ops.performance.query(PerformanceRequest()),
                lambda: ops.search_predictions("elephant"),
            ):
                with trace(db) as sql:
                    read()
                assert_one_read(sql)
                results.append(len([s for s in sql if not s.startswith("--")]))
            return results
        finally:
            db.close()

    assert counts(1) == counts(5)


def test_filters_limit_scoring_history_without_limiting_admission_or_choices(archive):
    db, ops, _ = archive
    with trace(db) as statements:
        report = ops.performance.query(PerformanceRequest(adaptive_unit="unavailable"))
    assert report.adaptive_units == ("passengers",)
    assert report.sections[1].error
    assert not any(
        "SELECT * FROM numeric_quantile_revisions" in sql for sql in statements
    )
    # Damage a One-Shot outside the requested Adaptive Binary scope.
    connection = db._require_connection()
    connection.execute("DROP VIEW one_shot_effective_facts")
    connection.execute("""CREATE VIEW one_shot_effective_facts AS
        SELECT * FROM one_shot_original_facts WHERE prediction_id != 8""")
    with pytest.raises(ForecastContractIntegrityError, match="Prediction 8"):
        ops.browse_predictions(prediction_type=PredictionType.BINARY)
    with pytest.raises(ForecastContractIntegrityError, match="Prediction 8"):
        ops.journal.query(JournalRequest(view=JournalView.UNRESOLVED, limit=1))
    assert not connection.in_transaction
    assert connection.execute("PRAGMA query_only").fetchone()[0] == 0


def test_group_is_read_only_and_drops_snapshot_on_error(archive):
    db, ops, _ = archive
    connection = db._require_connection()
    with pytest.raises(NestedTransactionError), ops.read_session():
        assert connection.execute("PRAGMA query_only").fetchone()[0] == 1
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            connection.execute("DELETE FROM search_dirty_predictions")
        ops.set_stale_threshold_days(17)
    assert not connection.in_transaction
    assert connection.execute("PRAGMA query_only").fetchone()[0] == 0
    with trace(db) as statements:
        ops.set_stale_threshold_days(17)
    assert statements.count("BEGIN IMMEDIATE") == 1
    assert (
        sum("SELECT * FROM one_shot_original_facts" in sql for sql in statements) == 2
    )
    assert ops.get_stale_threshold_days() == 17


def test_readers_leave_projection_maintenance_to_writes(archive):
    db, ops, _ = archive
    connection = db._require_connection()
    connection.execute("INSERT INTO search_dirty_predictions(prediction_id) VALUES (1)")
    ops.list_tags()
    ops.get_stale_threshold_days()
    assert (
        connection.execute(
            "SELECT prediction_id FROM search_dirty_predictions"
        ).fetchone()[0]
        == 1
    )
    with pytest.raises(SearchUnavailableError):
        ops.search_predictions("elephant")
    with pytest.raises(SearchUnavailableError):
        ops.journal.query(JournalRequest(text="elephant"))
    ops.set_stale_threshold_days(17)
    assert (
        connection.execute("SELECT 1 FROM search_dirty_predictions").fetchone() is None
    )


def test_cli_and_desktop_collect_each_detail_in_one_snapshot(
    archive, qtbot, monkeypatch
):
    db, ops, _ = archive
    window = MainWindow(ops, presentation_settings=MemoryPresentationSettings())
    qtbot.addWidget(window)
    original = window._display_prediction

    def display(*args, **kwargs):
        assert not db._require_connection().in_transaction
        original(*args, **kwargs)

    monkeypatch.setattr(window, "_display_prediction", display)
    with trace(db) as sql:
        window.navigate_to("Prediction Detail")
    assert_one_read(sql)
    assert window.workspace.current.prediction_id == 8
    for identifier in range(1, 9):
        with trace(db) as sql:
            window._open_prediction(identifier)
        assert_one_read(sql)
        with trace(db) as sql:
            window.navigate_to("Prediction Detail")
        assert_one_read(sql)
        assert window.workspace.current.prediction_id == identifier
        with trace(db) as sql:
            _run_show(ops, identifier, StringIO())
        assert_one_read(sql)
    window.close()


def test_cli_browse_and_search_do_not_load_dashboard(archive, monkeypatch):
    db, ops, _ = archive
    monkeypatch.setattr(
        ops, "get_dashboard", lambda: pytest.fail("unexpected dashboard")
    )
    parser = _build_parser(DEVELOPMENT_APPLICATION)
    for args in (
        ["list"],
        ["list", "--search", "absent"],
        ["search", "elephant"],
        ["search", "elaphant"],
    ):
        command = _run_list if args[0] == "list" else _run_search
        with trace(db) as sql:
            command(ops, parser.parse_args(args), StringIO())
        assert_one_read(sql)


def test_correction_between_detail_sections_visible_only_on_next_read(
    archive, monkeypatch
):
    db, ops, clock = archive
    db._require_connection().execute("PRAGMA journal_mode=WAL")
    writer = Database.open(db.path, allow_create=False)
    other = PredictionOperations(writer, clock, UTC)
    original = ops.list_timeline

    def save_between_reads(identifier):
        clock.instant += timedelta(minutes=1)
        other.correct_binary_resolution(
            identifier,
            BinaryOutcome.NO,
            resolution_notes=None,
            postmortem=None,
            correction_reason="Correct synthetic outcome",
            expected_correction_id=None,
        )
        return original(identifier)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(ops, "list_timeline", save_between_reads)
            with ops.read_session():
                prediction = ops.get_prediction_for_navigation(5)
                sections = ops.get_detail_sections(prediction)
        assert sections.resolution.effective.outcome is BinaryOutcome.YES
        assert sections.scorecard.outcome is BinaryOutcome.YES
        assert ops.get_prediction_scorecard(5).outcome is BinaryOutcome.NO
    finally:
        writer.close()


def test_filter_uses_local_tags_and_stale_delete_reloads_before_confirmation(
    archive, qtbot, monkeypatch
):
    db, ops, clock = archive
    dialog = TagManagerDialog(ops)
    qtbot.addWidget(dialog)
    with trace(db) as sql:
        qtbot.keyClicks(dialog.filter_input, "trAns")
    assert not sql
    assert dialog.table.rowCount() == 1
    dialog.table.selectRow(0)
    writer = Database.open(db.path)
    try:
        other = PredictionOperations(writer, clock, UTC)
        tag = other.list_tags("transport")[0]
        other.rename_tag(other.preview_tag_rename(tag.tag_id, "Transit"))
        monkeypatch.setattr(
            "reckonsolve.ui.tag_manager.QMessageBox.question",
            lambda *_: pytest.fail("stale confirmation"),
        )
        dialog._delete_selected()
        assert dialog.table.item(0, 0).text() == "Transit"
        assert other.list_tags("transit")[0].tag_id == tag.tag_id
    finally:
        writer.close()


def test_batched_queries_and_tag_updates_fit_low_sqlite_variable_limit(tmp_path):
    db = Database.open(tmp_path / "batch.sqlite3")
    try:
        ops, _ = populate_mixed_corpus(db, copies=12)
        expected = ops.get_forecast_analytics()
        tag = ops.list_tags("transport")[0]
        preview = ops.preview_tag_rename(tag.tag_id, "Transit")
        connection = db._require_connection()
        query = JournalRequest(
            filters=ArchiveQuery(
                mode=ArchiveMode.DEADLINE, prediction_type=PredictionType.NUMERIC
            ),
            view=JournalView.NEEDS_POSTMORTEM,
            limit=100,
        )
        all_matches = ops.search_predictions("elephant railway")
        assert len(all_matches.hits) == 96
        all_numeric = ops.journal.query(query)
        assert all_numeric.total == 12
        previous = connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, 10)
        try:
            assert ops.get_forecast_analytics() == expected
            assert ops.journal.query(query) == all_numeric
            assert ops.search_predictions("elephant railway") == all_matches
            with trace(db) as sql:
                ops.rename_tag(preview)
            deletes = [
                q for q in sql if q.startswith("DELETE FROM prediction_search WHERE")
            ]
            assert 1 < len(deletes) < preview.prediction_count
        finally:
            connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, previous)

        def projection():
            return (
                Counter(
                    tuple(row)
                    for row in connection.execute("SELECT * FROM prediction_search")
                ),
                ops.search_predictions("transit"),
                ops.search_predictions("commuter", include_superseded=True),
                ops.journal.query(
                    JournalRequest(text="railway", include_history=True, limit=100)
                ),
            )

        refreshed = projection()
        db.check_search_index()
        db.rebuild_search_index()
        assert projection() == refreshed
        assert ops.list_tags("transit")[0].prediction_count == 96
        assert all(
            "Transit" in item.tags for item in ops.browse_predictions().predictions
        )
    finally:
        db.close()


def test_list_uses_one_clock_and_threshold_for_filter_and_attention(
    archive, monkeypatch
):
    db, ops, clock = archive
    calls = []

    def now():
        calls.append(clock.instant)
        return clock.instant

    monkeypatch.setattr(clock, "now", now)
    with trace(db) as sql:
        _run_list(
            ops, _build_parser(DEVELOPMENT_APPLICATION).parse_args(["list"]), StringIO()
        )
    assert calls == [clock.instant]
    assert sum("stale_threshold_days" in query for query in sql) == 1


def test_group_refresh_failure_restores_documents_metadata_and_dirty_state(
    archive, monkeypatch
):
    db, ops, _ = archive
    connection = db._require_connection()
    preview = ops.preview_tag_rename(ops.list_tags("transport")[0].tag_id, "Transit")

    def state():
        return (
            ops.browse_predictions(),
            tuple(
                connection.execute(
                    "SELECT id, metadata_version, updated_at FROM predictions ORDER BY id"
                )
            ),
            tuple(
                connection.execute(
                    "SELECT rowid, * FROM prediction_search ORDER BY rowid"
                )
            ),
            tuple(connection.execute("SELECT * FROM search_index_state")),
            tuple(connection.execute("SELECT * FROM search_dirty_predictions")),
        )

    before = state()
    project = search_index.project_prediction_documents
    visited = []

    def interrupt(connection, identifier):
        visited.append(identifier)
        if len(visited) == 4:
            raise sqlite3.OperationalError("Interrupted during grouped rebuild")
        return project(connection, identifier)

    with monkeypatch.context() as patch:
        patch.setattr(search_index, "project_prediction_documents", interrupt)
        with pytest.raises(search_index.SearchIndexRepairRequiredError):
            ops.rename_tag(preview)
    assert visited == [1, 2, 3, 4]
    assert state() == before
    db.check_search_index()


def test_journal_selects_page_before_loading_scoring_histories(archive):
    db, ops, _ = archive
    query = ops.journal.query
    for request in (
        JournalRequest(view=JournalView.UNRESOLVED),
        JournalRequest(text="elaphant"),
        JournalRequest(filters=ArchiveQuery(mode=ArchiveMode.ONE_SHOT)),
    ):
        with trace(db) as sql:
            page = query(request)
        assert_one_read(sql)
        assert not any(
            "SELECT * FROM forecast_revisions" in q
            or "SELECT * FROM numeric_quantile_revisions" in q
            for q in sql
        )
        if not request.text:
            assert not any("FROM prediction_search" in q for q in sql)
        else:
            assert page.total == 0 and page.suggestion == "elephant"

    with trace(db) as sql:
        first = query(JournalRequest(view=JournalView.NEEDS_POSTMORTEM, limit=3))
    assert_one_read(sql)
    complete = query(JournalRequest(view=JournalView.NEEDS_POSTMORTEM))
    assert first.total == complete.total == 4
    assert first.has_more and first.rows == complete.rows[:3]
    assert first.available_tags == complete.available_tags
    assert not any("SELECT * FROM forecast_revisions" in q for q in sql)
    assert any("SELECT * FROM numeric_quantile_revisions" in q for q in sql)


def test_journal_reports_a_match_with_a_missing_owner_as_projection_damage(archive):
    db, ops, _ = archive
    db._require_connection().execute(
        "UPDATE prediction_search SET prediction_id = 9999 WHERE prediction_id = 1 AND source_kind = 'question'"
    )
    with pytest.raises(SearchUnavailableError, match="repair"):
        ops.journal.query(JournalRequest(text="elephant"))
    with pytest.raises(SearchUnavailableError, match="repair"):
        ops.search_predictions("elephant")
    db.rebuild_search_index()
    assert ops.journal.query(JournalRequest(text="elephant")).total == 8


def test_selection_and_scoring_observe_the_same_resolution(archive, monkeypatch):
    db, ops, clock = archive
    db._require_connection().execute("PRAGMA journal_mode=WAL")
    writer = Database.open(db.path, allow_create=False)
    other = PredictionOperations(writer, clock, UTC)
    read = ops.journal.repository.read_scoring
    request = JournalRequest(
        view=JournalView.NEEDS_POSTMORTEM,
        filters=ArchiveQuery(
            mode=ArchiveMode.DEADLINE, prediction_type=PredictionType.BINARY
        ),
    )

    def correct_after_selection(items):
        (item,) = items
        clock.instant += timedelta(minutes=1)
        other.correct_binary_resolution(
            item.prediction_id,
            BinaryOutcome.NO,
            effective_resolution_at=item.created_at,
            resolution_notes=None,
            postmortem=None,
            correction_reason="Synthetic event preceded the forecast",
            expected_correction_id=None,
        )
        return read(items)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(
                ops.journal.repository, "read_scoring", correct_after_selection
            )
            before = ops.journal.query(request).rows[0]
        assert (
            before.actual is BinaryOutcome.YES
            and before.probability_percent is not None
        )
        after = ops.journal.query(request).rows[0]
        assert after.actual is BinaryOutcome.NO and after.probability_percent is None
        assert ops.get_prediction_scorecard(
            after.prediction.prediction_id
        ).unscored_reason
    finally:
        writer.close()


def test_timeline_and_projection_group_ordered_entry_corrections(archive):
    db, ops, clock = archive
    for read in (lambda: ops.list_timeline(1), lambda: ops.list_numeric_timeline(2)):
        with trace(db) as sql:
            entries = [event for event in read() if getattr(event, "corrections", ())]
        assert len(entries) == 6
        assert all(event.body.startswith("Current corrected") for event in entries)
        assert sum("journal_entry_corrections" in q for q in sql) == 1

    current = ops.one_shots.get(3)
    for text in ("original passage", "unmodified passage"):
        current = ops.one_shots.add_journal(current, text)
    first, second = current.journals
    for text in ("intermediate passage", "final passage"):
        clock.instant += timedelta(microseconds=1)
        current = ops.one_shots.correct_journal(
            current,
            first.entry_id,
            text,
            expected_correction_id=current.journals[0].current_correction_id,
        )
    with trace(db) as sql:
        saved, unchanged = ops.one_shots.get(3).journals
    assert sum("journal_entry_corrections" in q for q in sql) == 1
    assert saved.created_at == first.created_at and unchanged == second
    assert [c.body for c in saved.corrections] == [
        "intermediate passage",
        "final passage",
    ]
    with trace(db) as sql, db.read_snapshot() as connection:
        documents = search_index.project_prediction_documents(connection, 3)
    assert sum("journal_entry_corrections" in q for q in sql) == 1
    versions = [
        doc
        for doc in documents
        if doc.source_kind is SearchSourceKind.JOURNAL
        and doc.source_record_id == first.entry_id
    ]
    assert [(doc.text, doc.is_superseded) for doc in versions] == [
        ("final passage", False),
        ("original passage", True),
        ("intermediate passage", True),
    ]
    assert all(doc.occurred_at == first.created_at for doc in versions)


def test_rare_search_scopes_summaries_to_candidates_and_keeps_all_tags(archive):
    db, ops, _ = archive
    current = ops.one_shots.get(3)
    ops.one_shots.add_journal(current, "Larch grove")
    with trace(db) as statements:
        results = ops.search_predictions("larch")
    assert_one_read(statements)
    assert [hit.prediction.prediction_id for hit in results.hits] == [3]
    assert results.available_tags == ops.browse_predictions().available_tags
    sql = [" ".join(statement.split()) for statement in statements]
    assert any("prediction.id IN (3)" in q for q in sql)
    assert any("link.prediction_id IN (3)" in q for q in sql)
    assert any(
        "JOIN numeric_quantile_revisions r" in q and "p.id IN (3)" in q for q in sql
    )
    assert any(
        "JOIN one_shot_forecast_times t" in q and "p.id IN (3)" in q for q in sql
    )
    assert all("ORDER BY" not in q for q in sql if "bm25(prediction_search)" in q)
    for text in ("zz", '"quoted"', "unlikely token", "!!!"):
        with trace(db) as statements:
            page = ops.journal.query(JournalRequest(text=text))
        assert_one_read(statements)
        assert not page.rows and not page.suggestion
        assert not any(
            "SELECT body FROM prediction_search" in " ".join(q.split())
            for q in statements
        )
