"""Deletion must not give a replacement the identity another client reviewed."""

import sqlite3
from contextlib import closing
from datetime import UTC, timedelta

import pytest
from journal_corpus import CorpusClock
from supported_fixtures import create_binary, create_numeric

from reckonsolve.application.errors import ApplicationError, PredictionNotFoundError
from reckonsolve.application.performance import PerformanceRequest
from reckonsolve.application.predictions import PredictionOperations
from reckonsolve.data.database import Database
from reckonsolve.domain.forecast_contracts import one_shot_contract
from reckonsolve.domain.one_shot import NewOneShotPrediction, OneShotValues
from reckonsolve.domain.predictions import PredictionType
from reckonsolve.domain.quantiles import (
    FiveQuantiles,
    NumericValueConstraint,
    QuantileDefinition,
)


def _create(ops, question, numeric, one_shot):
    values = {5: 1, 25: 2, 50: 3, 75: 4, 95: 6}
    if one_shot:
        return ops.one_shots.create(
            NewOneShotPrediction(
                question,
                one_shot_contract(
                    PredictionType.NUMERIC if numeric else PredictionType.BINARY
                ),
                OneShotValues(quantiles=FiveQuantiles.from_values(values, 0))
                if numeric
                else OneShotValues(probability_percent=55),
                QuantileDefinition("days", 0, NumericValueConstraint.CONTINUOUS)
                if numeric
                else None,
            )
        )
    if numeric:
        return create_numeric(ops, question, "days", 0, values)
    return create_binary(ops, question, 55)


def _act(ops, reviewed, numeric, one_shot, *, delete):
    if one_shot:
        if delete:
            return ops.one_shots.delete(reviewed, confirmed=True)
        return ops.one_shots.add_journal(reviewed, "Note for the original")
    context = {
        "expected_revision_id": reviewed.current_revision.revision_id
        if numeric
        else reviewed.current_revision_id,
        "expected_metadata_version": reviewed.metadata_version,
    }
    if delete:
        remove = ops.delete_numeric_prediction if numeric else ops.delete_prediction
        return remove(
            reviewed.prediction_id, **context, confirm_permanent_deletion=True
        )
    save = ops.add_numeric_journal_entry if numeric else ops.add_journal_entry
    return save(reviewed.prediction_id, "Note for the original", **context)


@pytest.mark.parametrize("numeric", [False, True])
@pytest.mark.parametrize("one_shot", [False, True])
@pytest.mark.parametrize("delay", [0, 7])
def test_stale_actions_cannot_target_replacement(tmp_path, numeric, one_shot, delay):
    path = tmp_path / "journal.sqlite3"
    clock = CorpusClock()
    with closing(Database.open(path)) as first, closing(Database.open(path)) as second:
        a = PredictionOperations(first, clock, UTC)
        b = PredictionOperations(second, clock, UTC)
        if delay:
            create_binary(a, "Retained prediction", 40)
        original = _create(a, "Original", numeric, one_shot)
        reviewed = b.get_prediction_for_navigation(original.prediction_id)
        _act(b, reviewed, numeric, one_shot, delete=True)
        clock.instant += timedelta(seconds=delay)
        replacement = _create(b, "Replacement", numeric, one_shot)
        for delete in (False, True):
            with pytest.raises(
                ApplicationError if one_shot else PredictionNotFoundError
            ):
                _act(a, original, numeric, one_shot, delete=delete)
            assert (
                b.get_prediction_for_navigation(replacement.prediction_id)
                == replacement
            )
        assert replacement.prediction_id > original.prediction_id
        with second.read_snapshot() as connection:
            assert not connection.execute("SELECT 1 FROM journal_entries").fetchall()
        second.check_search_index()


def test_deleted_tag_scope_cannot_follow_a_new_tag(tmp_path):
    path = tmp_path / "journal.sqlite3"
    clock = CorpusClock()
    with closing(Database.open(path)) as first, closing(Database.open(path)) as second:
        a = PredictionOperations(first, clock, UTC)
        b = PredictionOperations(second, clock, UTC)
        create_binary(a, "First", 55, tags=("Original",))
        tag_id = a.list_tags()[0].tag_id
        b.delete_tag(b.preview_tag_delete(tag_id))
        create_binary(b, "Second", 55, tags=("Replacement",))
        report = a.performance.query(PerformanceRequest(tag_id=tag_id))
        assert report.effective_tag_id is None and "deleted" in report.notice
        assert a.list_tags()[0].tag_id > tag_id


def test_deleted_ids_survive_restart_and_backup_and_failed_creation_rolls_back(
    tmp_path,
):
    path = tmp_path / "journal.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    clock = CorpusClock()
    with closing(Database.open(path)) as database:
        ops = PredictionOperations(database, clock, UTC)
        original = create_binary(ops, "Original", 50, tags=("Original",))
        tag_id = ops.list_tags()[0].tag_id
        _act(ops, original, False, False, delete=True)
        ops.delete_tag(ops.preview_tag_delete(tag_id))
        with database.transaction() as connection:
            connection.execute("""CREATE TEMP TRIGGER fail_create BEFORE INSERT ON forecast_revisions
                BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
        with pytest.raises(sqlite3.IntegrityError, match="injected failure"):
            create_binary(ops, "Failed creation", 50, tags=("Failed",))
        with database.transaction() as connection:
            connection.execute("DROP TRIGGER fail_create")
            assert not connection.execute("SELECT 1 FROM tags").fetchall()
            with pytest.raises(sqlite3.IntegrityError, match="already issued"):
                connection.execute(
                    "INSERT INTO tags (id, display_name, normalized_name) VALUES (?, 'Reuse', 'reuse')",
                    (tag_id,),
                )
        ops.create_backup(backup)
    for journal in (path, backup):
        with closing(Database.open(journal, allow_create=False)) as reopened:
            ops = PredictionOperations(reopened, clock, UTC)
            next_item = create_binary(ops, "New", 50, tags=("New",))
            assert next_item.prediction_id == original.prediction_id + 1
            assert ops.list_tags()[0].tag_id == tag_id + 1


@pytest.mark.parametrize("numeric", [False, True])
def test_latest_read_failure_rolls_back_delete(tmp_path, monkeypatch, numeric):
    path = tmp_path / "journal.sqlite3"
    clock = CorpusClock()
    with closing(Database.open(path)) as first, closing(Database.open(path)) as second:
        a = PredictionOperations(first, clock, UTC)
        b = PredictionOperations(second, clock, UTC)
        previous = _create(a, "Retained", numeric, False)
        target = _create(a, "Creation mistake", numeric, False)

        def fail_read(connection):
            assert connection.in_transaction
            assert (
                connection.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
                == 1
            )
            raise sqlite3.OperationalError("injected latest read failure")

        module = "quantiles" if numeric else "predictions"
        with monkeypatch.context() as patch:
            patch.setattr(
                f"reckonsolve.data.{module}.read_latest_prediction", fail_read
            )
            with pytest.raises(sqlite3.OperationalError, match="injected latest"):
                _act(a, target, numeric, False, delete=True)
        assert b.get_prediction_for_navigation(target.prediction_id) == target
        second.check_search_index()
        assert _act(a, target, numeric, False, delete=True) == previous
        assert _act(a, previous, numeric, False, delete=True) is None
