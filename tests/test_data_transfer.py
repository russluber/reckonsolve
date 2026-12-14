import csv
import io
import sqlite3
from contextlib import closing
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from zipfile import ZipFile

import pytest
from supported_fixtures import create_binary, create_numeric

from reckonsolve.application.errors import (
    BackupError,
    CsvExportError,
    DatabaseBusyError,
)
from reckonsolve.application.predictions import PredictionOperations
from reckonsolve.data.database import Database
from reckonsolve.data.migrations import InvalidMigrationHistoryError, MigrationError
from reckonsolve.data.settings import SettingsRepository
from reckonsolve.data.transfer import EXPORT_ARCHIVE_NAMES
from reckonsolve.domain.predictions import BinaryOutcome

NOW = datetime(2026, 8, 20, 18, 30, 45, 123456, tzinfo=UTC)


class FixedClock:
    def __init__(self):
        self.instant = NOW

    def now(self) -> datetime:
        self.instant += timedelta(seconds=1)
        return self.instant


@pytest.mark.parametrize("change", ["rename", "truncate"])
def test_open_journal_rechecks_migration_history_before_writes_and_transfer(
    tmp_path, change
):
    path = tmp_path / "journal.sqlite3"
    backup = tmp_path / "backup.sqlite3"
    export = tmp_path / "export.zip"
    with (
        closing(Database.open(path)) as database,
        closing(Database.open(path)) as other,
    ):
        operations = PredictionOperations(database, FixedClock(), UTC)
        create_binary(operations, "Synthetic history", 60)
        operations.create_backup(backup)
        operations.export_csv_bundle(export)
        original = backup.read_bytes(), export.read_bytes()
        version = database.schema_version
        connection = other._require_connection()

        def settings():
            return tuple(connection.execute("SELECT * FROM app_settings").fetchone())

        before = settings()
        if change == "rename":
            connection.execute(
                "UPDATE schema_migrations SET name = 'changed' WHERE version = 2"
            )
            error = InvalidMigrationHistoryError
        else:
            connection.execute(
                "DELETE FROM schema_migrations WHERE version = (SELECT MAX(version) FROM schema_migrations)"
            )
            error = MigrationError
        for action in (
            lambda: operations.create_backup(backup),
            lambda: operations.export_csv_bundle(export),
            lambda: operations.set_stale_threshold_days(42),
            database.rebuild_search_index,
            operations.get_stale_threshold_days,
        ):
            with pytest.raises(error):
                action()
            assert not database._require_connection().in_transaction
        assert settings() == before
        assert (backup.read_bytes(), export.read_bytes()) == original
        assert not list(tmp_path.glob("*.tmp"))
        with closing(Database.open(backup, allow_create=False)) as recovered:
            assert recovered.schema_version == version


def test_backup_is_recoverable_and_records_success_across_restart(tmp_path) -> None:
    source_path = tmp_path / "source.sqlite3"
    backup_path = tmp_path / "backup.sqlite3"
    database = Database.open(source_path)
    operations = PredictionOperations(database, FixedClock())
    expected = _create_complete_history(operations)
    expected_numeric = _create_complete_numeric_history(operations)
    operations.set_stale_threshold_days(21)

    result = operations.create_backup(backup_path)

    assert result.destination == backup_path.resolve()
    assert result.completed_at >= NOW
    assert result.last_successful_time_recorded
    assert (
        operations.get_data_management_status().last_successful_backup_at
        == result.completed_at
    )
    assert operations.get_prediction(expected.prediction_id) == expected
    database.close()

    reopened_source = Database.open(source_path)
    assert (
        PredictionOperations(reopened_source, FixedClock())
        .get_data_management_status()
        .last_successful_backup_at
        == result.completed_at
    )
    reopened_source.close()

    recovered = Database.open(backup_path)
    recovered_operations = PredictionOperations(recovered, FixedClock())
    recovered_prediction = recovered_operations.get_prediction(expected.prediction_id)
    recovered_numeric = recovered_operations.get_numeric_prediction(
        expected_numeric.prediction_id
    )
    assert recovered_prediction.question == expected.question
    assert recovered_prediction.probability_percent == expected.probability_percent
    assert recovered_prediction.resolution == expected.resolution
    assert (
        len(recovered_operations.list_forecast_revisions(expected.prediction_id)) == 2
    )
    assert len(recovered_operations.list_timeline(expected.prediction_id)) == 4
    assert (
        len(recovered_operations.list_definition_changes(expected.prediction_id)) == 1
    )
    assert recovered_operations.get_stale_threshold_days() == 21
    assert recovered_numeric.unit == "days"
    assert recovered_numeric.current_revision.quantiles.q05.decimal_value == Decimal(
        "0.0"
    )
    assert (
        recovered_numeric.current_revision.quantiles
        == expected_numeric.current_revision.quantiles
    )
    assert recovered_numeric.resolution is not None
    assert recovered_numeric.resolution.actual_value.decimal_value == Decimal("9.5")
    assert (
        len(
            recovered_operations.list_numeric_forecast_revisions(
                expected_numeric.prediction_id
            )
        )
        == 2
    )
    assert (
        len(recovered_operations.list_numeric_timeline(expected_numeric.prediction_id))
        == 4
    )
    recovered.close()


def test_failed_backup_preserves_existing_destination_and_success_time(
    tmp_path,
    monkeypatch,
) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    create_binary(operations, "Will the old backup survive replacement failure?", 50)
    destination = tmp_path / "existing.sqlite3"
    original = b"previous usable backup"
    destination.write_bytes(original)

    def fail_replace(_source, _destination) -> None:
        raise OSError("simulated destination failure")

    monkeypatch.setattr("reckonsolve.data.database.os.replace", fail_replace)

    with pytest.raises(BackupError, match="simulated destination failure"):
        operations.create_backup(destination)

    assert destination.read_bytes() == original
    assert SettingsRepository(database).get_last_successful_backup_at() is None
    assert tuple(tmp_path.glob(".existing.sqlite3.*.tmp")) == ()
    database.close()


def test_backup_rejects_the_live_database_without_mutation(tmp_path) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    database = Database.open(path)
    operations = PredictionOperations(database, FixedClock())
    created = create_binary(operations, "Will self-backup be rejected?", 50)

    with pytest.raises(BackupError, match="cannot be its own backup"):
        operations.create_backup(path)

    assert operations.get_prediction(created.prediction_id).question == created.question
    assert SettingsRepository(database).get_last_successful_backup_at() is None
    database.close()


def test_backup_remains_usable_if_recording_its_success_time_fails(
    tmp_path,
    monkeypatch,
) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    created = create_binary(operations, "Will this backup remain usable?", 65)
    destination = tmp_path / "usable.sqlite3"

    def fail_to_record(_value) -> None:
        raise sqlite3.OperationalError("simulated settings write failure")

    monkeypatch.setattr(
        operations._settings_repository,
        "set_last_successful_backup_at",
        fail_to_record,
    )

    result = operations.create_backup(destination)

    assert not result.last_successful_time_recorded
    assert SettingsRepository(database).get_last_successful_backup_at() is None
    database.close()
    recovered = Database.open(destination)
    assert (
        PredictionOperations(recovered, FixedClock())
        .get_prediction(created.prediction_id)
        .question
        == created.question
    )
    recovered.close()


def test_format_six_exports_complete_supported_history_without_mutating_source(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    binary = _create_complete_history(operations)
    numeric = _create_complete_numeric_history(operations)
    destination = tmp_path / "export.zip"
    source = tmp_path / "source.sqlite3"
    before = source.read_bytes()
    result = operations.export_csv_bundle(destination)
    assert result.csv_file_count == len(EXPORT_ARCHIVE_NAMES) - 1
    with ZipFile(destination) as archive:
        assert tuple(archive.namelist()) == EXPORT_ARCHIVE_NAMES
        assert "Format version: 6" in archive.read("README.txt").decode("utf-8")
        predictions = _read_csv(archive, "predictions.csv")
        by_id = {int(row["prediction_id"]): row for row in predictions}
        assert by_id[binary.prediction_id]["forecast_model"] == "binary-trajectory-v1"
        assert (
            by_id[numeric.prediction_id]["forecast_model"] == "numeric-quantiles-5-v2"
        )
        assert by_id[binary.prediction_id]["forecast_deadline_at_utc"]
        assert by_id[numeric.prediction_id]["forecast_deadline_at_utc"]
        assert "numeric_forecast_revisions.csv" not in archive.namelist()
        revisions = _read_csv(archive, "numeric_quantile_revisions.csv")
        assert len(revisions) == 2
        assert revisions[0]["q05_scaled"] == "-15"
        assert revisions[1]["q50_scaled"] == "45"
        journal = _read_csv(archive, "journal_entries.csv")
        assert any(row["quantile_revision_id"] for row in journal)
        reviews = _read_csv(archive, "forecast_reviews.csv")
        assert any(row["quantile_revision_id"] for row in reviews)
        assert _read_csv(archive, "resolutions.csv")[0]["effective_resolution_at_utc"]
        assert _read_csv(archive, "numeric_resolutions.csv")[0]["quantile_revision_id"]
    assert source.read_bytes() == before
    assert operations.get_prediction(binary.prediction_id) == binary
    assert operations.get_numeric_prediction(numeric.prediction_id) == numeric
    database.close()


def test_empty_csv_bundle_has_every_header_and_no_data_rows(tmp_path) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    export_path = tmp_path / "empty.zip"

    operations.export_csv_bundle(export_path)

    with ZipFile(export_path) as archive:
        for filename in EXPORT_ARCHIVE_NAMES[:-1]:
            contents = _read_csv(archive, filename)
            assert contents == []
    database.close()


def test_numeric_csv_export_atomically_replaces_existing_destination(tmp_path) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    numeric = create_numeric(
        operations,
        "Numeric export?",
        "days",
        1,
        {5: "-1.5", 25: "0.0", 50: "2.0", 75: "4.0", 95: "7.0"},
    )
    destination = tmp_path / "export.zip"
    destination.write_bytes(b"previous export")
    operations.export_csv_bundle(destination)
    with ZipFile(destination) as archive:
        assert (
            _read_csv(archive, "numeric_quantile_revisions.csv")[0]["q95_scaled"]
            == "70"
        )
    assert operations.get_numeric_prediction(numeric.prediction_id) == numeric
    database.close()


def test_failed_csv_export_preserves_existing_destination_and_source(
    tmp_path,
    monkeypatch,
) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    destination = tmp_path / "existing.zip"
    original = b"previous export"
    destination.write_bytes(original)

    def fail_replace(_source, _destination) -> None:
        raise OSError("simulated ZIP destination failure")

    monkeypatch.setattr("reckonsolve.data.transfer.os.replace", fail_replace)

    with pytest.raises(CsvExportError, match="simulated ZIP destination failure"):
        operations.export_csv_bundle(destination)

    assert destination.read_bytes() == original
    assert tuple(tmp_path.glob(".existing.zip.*.tmp")) == ()
    assert operations.browse_predictions().predictions == ()
    database.close()


def test_csv_export_rejects_the_live_database_without_mutation(tmp_path) -> None:
    path = tmp_path / "reckonsolve.sqlite3"
    database = Database.open(path)
    operations = PredictionOperations(database, FixedClock())
    created = create_binary(operations, "Will live data remain canonical?", 55)

    with pytest.raises(CsvExportError, match="live Reckonsolve database"):
        operations.export_csv_bundle(path)

    assert operations.get_prediction(created.prediction_id).question == created.question
    database.close()


def test_backup_preserves_both_terminal_correction_chains_and_postmortem_completion(
    tmp_path,
) -> None:
    database = Database.open(tmp_path / "source.sqlite3")
    operations = PredictionOperations(database, FixedClock())
    binary = _create_complete_history(operations)
    numeric = _create_complete_numeric_history(operations)
    binary_first = operations.correct_binary_resolution(
        binary.prediction_id,
        BinaryOutcome.NO,
        resolution_notes="Corrected source",
        postmortem=None,
        correction_reason="Corrected outcome",
        expected_correction_id=None,
    )
    operations.correct_binary_resolution(
        binary.prediction_id,
        BinaryOutcome.NO,
        effective_resolution_at=(
            binary_first.effective.effective_resolution_at - timedelta(seconds=1)
        ),
        resolution_notes=binary_first.effective.resolution_notes,
        postmortem=binary_first.effective.postmortem,
        correction_reason="Certified one second earlier",
        expected_correction_id=binary_first.current_correction_id,
    )
    numeric_first = operations.correct_numeric_resolution(
        numeric.prediction_id,
        "10.5",
        resolution_notes="Corrected numeric source",
        postmortem=None,
        correction_reason="Corrected actual",
        expected_correction_id=None,
    )
    operations.correct_numeric_resolution(
        numeric.prediction_id,
        "10.5",
        effective_resolution_at=(
            numeric_first.effective.effective_resolution_at - timedelta(seconds=1)
        ),
        resolution_notes=numeric_first.effective.resolution_notes,
        postmortem=numeric_first.effective.postmortem,
        correction_reason="Observed one second earlier",
        expected_correction_id=numeric_first.current_correction_id,
    )
    operations.record_postmortem_skip(
        binary.prediction_id,
        expected_correction_id=operations.get_binary_resolution_history(
            binary.prediction_id
        ).current_correction_id,
    )
    operations.record_postmortem_skip(
        numeric.prediction_id,
        expected_correction_id=operations.get_numeric_resolution_history(
            numeric.prediction_id
        ).current_correction_id,
    )
    expected_binary = operations.get_binary_resolution_history(binary.prediction_id)
    expected_numeric = operations.get_numeric_resolution_history(numeric.prediction_id)
    export_path = tmp_path / "corrected-export.zip"
    operations.export_csv_bundle(export_path)
    with ZipFile(export_path) as archive:
        binary_corrections = _read_csv(
            archive, "binary_trajectory_resolution_corrections.csv"
        )
        numeric_corrections = _read_csv(
            archive, "numeric_quantile_resolution_corrections.csv"
        )
        assert len(binary_corrections) == len(numeric_corrections) == 2
        assert binary_corrections[0]["outcome_changed"] == "1"
        assert binary_corrections[0]["correction_reason"] == "Corrected outcome"
        assert binary_corrections[0]["new_effective_resolution_at_utc"]
        assert binary_corrections[1]["effective_time_changed"] == "1"
        assert (
            binary_corrections[1]["correction_reason"] == "Certified one second earlier"
        )
        assert numeric_corrections[0]["actual_value_changed"] == "1"
        assert numeric_corrections[0]["new_actual_scaled"] == "105"
        assert numeric_corrections[0]["correction_reason"] == "Corrected actual"
        assert numeric_corrections[1]["effective_time_changed"] == "1"
        assert (
            numeric_corrections[1]["correction_reason"] == "Observed one second earlier"
        )
        completions = _read_csv(archive, "postmortem_completions.csv")
        assert {int(row["prediction_id"]) for row in completions} == {
            binary.prediction_id,
            numeric.prediction_id,
        }
    destination = tmp_path / "recovery.sqlite3"
    operations.create_backup(destination)
    database.close()
    recovered = Database.open(destination)
    ops = PredictionOperations(recovered, FixedClock())
    assert ops.get_binary_resolution_history(binary.prediction_id) == expected_binary
    assert ops.get_numeric_resolution_history(numeric.prediction_id) == expected_numeric
    recovered.check_search_index()
    recovered.close()


def _create_complete_history(operations: PredictionOperations):
    created = create_binary(
        operations,
        "Will the full, quoted history survive?",
        40,
        rationale="Initial rationale",
        background="Context, with a comma\nand a new line.",
        resolution_criteria="A published result counts.",
        forecast_deadline=datetime(2026, 8, 21, tzinfo=UTC),
        expected_resolution=date(2026, 8, 21),
        tags=("Research",),
    )
    journal = operations.add_journal_entry(
        created.prediction_id,
        'Evidence said, "wait".\nThen changed.',
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.add_forecast_review(
        created.prediction_id,
        note="I deliberately kept the initial probability.",
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.correct_journal_entry(
        created.prediction_id,
        journal.entry_id,
        "Corrected evidence, still multiline.\nSecond line.",
        expected_correction_id=None,
    )
    revised = operations.revise_forecast(
        created.prediction_id,
        70,
        rationale="Stronger evidence arrived.",
        expected_revision_id=created.current_revision_id,
        expected_metadata_version=created.metadata_version,
    )
    edited = operations.update_metadata(
        created.prediction_id,
        question="Will the full, quoted history survive export?",
        background=created.background,
        resolution_criteria=created.resolution_criteria,
        forecast_deadline=None,
        expected_resolution=created.expected_resolution,
        tags=("Research",),
        expected_metadata_version=revised.metadata_version,
        confirm_meaning_change=True,
    )
    resolved = operations.resolve_prediction(
        created.prediction_id,
        BinaryOutcome.YES,
        use_recorded_time=True,
        resolution_notes="Verified, with a source.",
        postmortem="The revision was warranted.",
        expected_revision_id=edited.current_revision_id,
        expected_metadata_version=edited.metadata_version,
    )
    invalid = create_binary(
        operations,
        "Will an invalid record remain exported?",
        10,
        tags=("Test",),
    )
    operations.invalidate_prediction(
        invalid.prediction_id,
        reason="The event was cancelled.",
        expected_revision_id=invalid.current_revision_id,
        expected_metadata_version=invalid.metadata_version,
    )
    return resolved


def _create_complete_numeric_history(operations: PredictionOperations):
    created = create_numeric(
        operations,
        "How many days will the type-aware export take?",
        "days",
        1,
        {5: "-1.5", 25: "0.0", 50: "2.0", 75: "4.0", 95: "7.0"},
        rationale="Initial numeric rationale.",
        tags=("Research",),
    )
    journal = operations.add_numeric_journal_entry(
        created.prediction_id,
        "The estimate remains plausible.",
        expected_revision_id=created.current_revision.revision_id,
        expected_metadata_version=created.metadata_version,
    )
    operations.correct_numeric_journal_entry(
        created.prediction_id,
        journal.entry_id,
        "The estimate remains plausible after checking the evidence.",
        expected_correction_id=None,
    )
    operations.add_numeric_forecast_review(
        created.prediction_id,
        note="Deliberately retained the first interval.",
        expected_revision_id=created.current_revision.revision_id,
        expected_metadata_version=created.metadata_version,
    )
    revised = operations.revise_quantile_forecast(
        created.prediction_id,
        {5: "0.0", 25: "2.0", 50: "4.5", 75: "6.0", 95: "9.0"},
        rationale="New evidence shifted the interval upward.",
        expected_revision_id=created.current_revision.revision_id,
        expected_metadata_version=created.metadata_version,
    )
    return operations.resolve_numeric_prediction(
        revised.prediction_id,
        "9.5",
        use_recorded_time=True,
        resolution_notes="Observed in the final response.",
        postmortem="The upper tail was too narrow.",
        expected_revision_id=revised.current_revision.revision_id,
        expected_metadata_version=revised.metadata_version,
    )


def _read_csv(archive: ZipFile, filename: str) -> list[dict[str, str]]:
    text = archive.read(filename).decode("utf-8-sig")
    return list(csv.DictReader(io.StringIO(text, newline="")))


@pytest.mark.parametrize("release", [True, False])
def test_backup_retries_lock_and_preserves_previous_receipt_on_timeout(
    tmp_path, monkeypatch, release
):
    path = tmp_path / "source.sqlite3"
    destination = tmp_path / "backup.sqlite3"
    with (
        closing(Database.open(path)) as db,
        closing(sqlite3.connect(path, autocommit=True)) as other,
    ):
        operations = PredictionOperations(db, FixedClock(), UTC)
        first = operations.create_backup(destination)
        previous = destination.read_bytes()
        created = create_binary(operations, "Delayed backup", 60)
        source = db._require_connection()
        source.execute("PRAGMA busy_timeout = 150")
        other.execute("BEGIN EXCLUSIVE")
        retries = []

        def now():
            retries.append(True)
            if release and len(retries) == 2:
                other.execute("ROLLBACK")
            return len(retries) * 0.1

        monkeypatch.setattr("reckonsolve.data.database.monotonic", now)
        try:
            if release:
                receipt = operations.create_backup(destination)
                assert len(retries) == 2 and receipt.completed_at > first.completed_at
                assert (
                    SettingsRepository(db).get_last_successful_backup_at()
                    == receipt.completed_at
                )
                with closing(Database.open(destination, allow_create=False)) as copy:
                    assert (
                        PredictionOperations(copy, FixedClock())
                        .get_prediction(created.prediction_id)
                        .question
                        == created.question
                    )
            else:
                with pytest.raises(DatabaseBusyError, match="busy"):
                    operations.create_backup(destination)
                assert len(retries) == 3
                other.execute("ROLLBACK")
                assert destination.read_bytes() == previous
                assert (
                    SettingsRepository(db).get_last_successful_backup_at()
                    == first.completed_at
                )
        finally:
            if other.in_transaction:
                other.execute("ROLLBACK")
        assert source.execute("PRAGMA busy_timeout").fetchone()[0] == 150
        assert not list(tmp_path.glob("*.tmp"))


def test_backup_progress_does_not_time_out_healthy_large_copies(tmp_path, monkeypatch):
    from reckonsolve.data.database import _copy_backup

    # Two short stalls separated by productive copying may span a long time.
    ticks = iter((0.0, 0.1, 60.0, 60.1))
    monkeypatch.setattr("reckonsolve.data.database.monotonic", lambda: next(ticks))

    class Source:
        def execute(self, statement):
            return connection.execute(statement)

        def backup(self, target, *, pages, sleep, progress):
            for remaining in (512, 256):
                progress(sqlite3.SQLITE_LOCKED, remaining, 768)
                progress(sqlite3.SQLITE_BUSY, remaining, 768)
                progress(sqlite3.SQLITE_OK, remaining - 256, 768)
            progress(sqlite3.SQLITE_DONE, 0, 768)

    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA busy_timeout = 250")
        _copy_backup(Source(), connection)
        assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 250


def test_invalid_export_destination_stops_before_csv_reads(tmp_path, monkeypatch):
    with closing(Database.open(tmp_path / "journal.sqlite3")) as db:
        operations = PredictionOperations(db, FixedClock())
        monkeypatch.setattr(
            "reckonsolve.data.transfer._stage_csv",
            lambda *_: pytest.fail("read a table for an invalid destination"),
        )
        for destination in (db.path, tmp_path, tmp_path / "missing" / "export.zip"):
            with pytest.raises(CsvExportError):
                operations.export_csv_bundle(destination)
            assert not db._require_connection().in_transaction
        assert not list(tmp_path.glob("*.tmp"))


def test_csv_spills_large_rows_and_releases_snapshot_before_compression(
    tmp_path, monkeypatch
):
    from reckonsolve.data import transfer

    path = tmp_path / "journal.sqlite3"
    with closing(Database.open(path)) as db, closing(Database.open(path)) as writer:
        connection = db._require_connection()
        connection.execute("PRAGMA journal_mode = WAL")
        clock = FixedClock()
        ops = PredictionOperations(db, clock, UTC)
        external = PredictionOperations(writer, clock, UTC)
        prose = ('Café, "pine"\n' * 6000).strip()
        prediction = create_binary(ops, "Sample count", 30, background=prose)
        stage = transfer._stage_csv
        write = transfer._write_archive_member
        members = []

        def observe_stage(active, table, member):
            assert (
                active.in_transaction
                and active.execute("PRAGMA query_only").fetchone()[0]
            )
            stage(active, table, member)
            members.append(member)
            if table.filename == "predictions.csv":
                assert member.tell() > transfer._CSV_SPOOL_LIMIT
                external.revise_forecast(
                    prediction.prediction_id,
                    80,
                    expected_revision_id=prediction.current_revision_id,
                    expected_metadata_version=prediction.metadata_version,
                )

        def observe_write(*args):
            assert not connection.in_transaction
            write(*args)

        monkeypatch.setattr(transfer, "_stage_csv", observe_stage)
        monkeypatch.setattr(transfer, "_write_archive_member", observe_write)
        destination = tmp_path / "snapshot.zip"
        ops.export_csv_bundle(destination)
        assert all(m.closed for m in members)
        assert len(ops.list_forecast_revisions(prediction.prediction_id)) == 2
        with ZipFile(destination) as archive:
            assert _read_csv(archive, "predictions.csv")[0]["background"] == prose
            (revision,) = _read_csv(archive, "forecast_revisions.csv")
            assert revision["probability_percent"] == "30"
            for filename in EXPORT_ARCHIVE_NAMES[:-1]:
                payload = archive.read(filename)
                assert payload.startswith(b'\xef\xbb\xbf"') and payload.endswith(
                    b'"\r\n'
                )


def test_failed_spool_closes_every_member_and_keeps_old_zip(tmp_path, monkeypatch):
    from reckonsolve.data import transfer

    with closing(Database.open(tmp_path / "source.sqlite3")) as db:
        operations = PredictionOperations(db, FixedClock())
        destination = tmp_path / "export.zip"
        destination.write_bytes(b"previous")
        members = []
        stage = transfer._stage_csv

        def fail(connection, table, member):
            members.append(member)
            stage(connection, table, member)
            member.rollover()
            if len(members) == 3:
                raise OSError("staging interrupted")

        monkeypatch.setattr(transfer, "_stage_csv", fail)
        with pytest.raises(CsvExportError, match="staging interrupted"):
            operations.export_csv_bundle(destination)
        assert len(members) == 3 and all(member.closed for member in members)
        assert not db._require_connection().in_transaction
        assert destination.read_bytes() == b"previous"
        assert not list(tmp_path.glob("*.tmp"))


def test_export_rejects_mismatched_columns_even_on_an_empty_table(
    tmp_path, monkeypatch
):
    from dataclasses import replace

    from reckonsolve.data import transfer

    with closing(Database.open(tmp_path / "source.sqlite3")) as db:
        first, *others = transfer._CSV_TABLES
        wrong = replace(first, columns=first.columns[::-1])
        monkeypatch.setattr(transfer, "_CSV_TABLES", (wrong, *others))
        destination = tmp_path / "export.zip"
        with pytest.raises(CsvExportError, match="column order"):
            PredictionOperations(db, FixedClock()).export_csv_bundle(destination)
        assert not db._require_connection().in_transaction
        assert not destination.exists()
        assert not list(tmp_path.glob("*.tmp"))
