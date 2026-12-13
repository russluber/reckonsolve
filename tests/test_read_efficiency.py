"""Regression checks for checked read scope, replay, and presentation consistency."""

import sqlite3
from contextlib import contextmanager
from datetime import UTC, timedelta
from io import StringIO

import pytest
from journal_corpus import populate_mixed_corpus

from reckonsolve.application.errors import SearchUnavailableError
from reckonsolve.application.performance import PerformanceRequest
from reckonsolve.application.predictions import PredictionOperations
from reckonsolve.cli import _build_parser, _run_list, _run_search, _run_show
from reckonsolve.data.database import Database, NestedTransactionError
from reckonsolve.data.forecast_contracts import ForecastContractIntegrityError
from reckonsolve.domain.journal import JournalRequest
from reckonsolve.domain.predictions import BinaryOutcome, PredictionType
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
        previous = connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, 10)
        try:
            assert ops.get_forecast_analytics() == expected
            ops.rename_tag(preview)
        finally:
            connection.setlimit(sqlite3.SQLITE_LIMIT_VARIABLE_NUMBER, previous)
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
