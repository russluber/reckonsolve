"""SQLite connection and transaction ownership."""

import os
import sqlite3
import tempfile
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from time import monotonic

from .forecast_contracts import check_forecast_contract_integrity
from .migrations import (
    MIGRATIONS,
    Migration,
    MigrationError,
    apply_migrations,
    current_schema_version,
    validate_current_archive,
    validate_migration_source,
)
from .search_index import (
    SearchIndexError,
    SearchIndexRepairRequiredError,
    _rebuild_validated_index,
    _refresh_validated_documents,
    check_search_index,
    initialize_search_index,
    require_fts5,
)
from .upgrade import UpgradeReview, upgrade_with_recovery
from .writer_contract import register_writer


def _copy_backup(source: sqlite3.Connection, target: sqlite3.Connection) -> None:
    """Bound SQLite's repeated lock retries without timing healthy page copies."""
    timeout_ms = source.execute("PRAGMA busy_timeout").fetchone()[0]
    stalled_since = None

    def progress(status: int, remaining: int, total: int) -> None:
        nonlocal stalled_since
        if status & 0xFF not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            stalled_since = None
            return
        now = monotonic()
        if stalled_since is None:
            stalled_since = now
        if now - stalled_since >= timeout_ms / 1000:
            error = sqlite3.OperationalError("The database is locked during backup.")
            error.sqlite_errorcode = status
            raise error

    # A single SQLite step can otherwise consume the whole timeout before
    # Python even gets the first progress callback.
    source.execute("PRAGMA busy_timeout = 0")
    try:
        source.backup(target, pages=256, sleep=0.05, progress=progress)
    finally:
        source.execute(f"PRAGMA busy_timeout = {timeout_ms}")


class DatabaseClosedError(RuntimeError):
    """Raised when an operation is attempted after the database is closed."""


class NestedTransactionError(RuntimeError):
    """Raised when code attempts to nest database transactions."""


class Database:
    """Own one configured SQLite connection for the application lifetime."""

    def __init__(
        self,
        path: Path,
        connection: sqlite3.Connection,
        *,
        search_enabled: bool,
        migrations: Sequence[Migration] = MIGRATIONS,
    ) -> None:
        self._path = path
        self._connection: sqlite3.Connection | None = connection
        self._search_enabled = search_enabled
        self.migrations = tuple(migrations)
        self._read_group: dict | None = None

    @classmethod
    def open(
        cls,
        path: Path,
        *,
        migrations: Sequence[Migration] = MIGRATIONS,
        confirm_upgrade: Callable[[UpgradeReview], bool] | None = None,
        allow_create: bool = True,
    ) -> "Database":
        """Open, configure, and migrate the database at an explicit path."""

        database_path = Path(path)
        if allow_create:
            database_path.parent.mkdir(parents=True, exist_ok=True)
        connection: sqlite3.Connection | None = None
        try:
            connection = sqlite3.connect(
                database_path
                if allow_create
                else database_path.resolve().as_uri() + "?mode=rw",
                uri=not allow_create,
                autocommit=True,
                timeout=5.0,
            )
            connection.row_factory = sqlite3.Row
            register_writer(connection)
            connection.execute("PRAGMA foreign_keys = ON")
            if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise sqlite3.DatabaseError(
                    "SQLite foreign-key enforcement could not be enabled."
                )
            connection.execute("PRAGMA busy_timeout = 5000")
            protected_upgrade = any(m.version == 21 for m in migrations)
            if not allow_create and not protected_upgrade:
                # A configured/previously initialized location must never turn
                # an empty or unrelated existing file into a new journal.
                connection.execute("BEGIN")
                try:
                    if validate_migration_source(connection, migrations) < 1:
                        raise MigrationError(
                            "The existing journal has no recognized migration history. It was not initialized."
                        )
                finally:
                    connection.execute("ROLLBACK")
            if any(migration.version >= 14 for migration in migrations):
                require_fts5(connection)
            if protected_upgrade:
                upgrade_with_recovery(
                    connection,
                    database_path,
                    migrations,
                    confirm_upgrade,
                    allow_create=allow_create,
                )
            else:
                apply_migrations(connection, migrations)
            search_enabled = initialize_search_index(connection, migrations)
            if not search_enabled and any(m.version >= 16 for m in migrations):
                check_forecast_contract_integrity(connection)
        except BaseException:
            if connection is not None:
                connection.close()
            raise

        return cls(
            database_path,
            connection,
            search_enabled=search_enabled,
            migrations=migrations,
        )

    @classmethod
    def open_readonly(
        cls, path: Path, *, migrations: Sequence[Migration] = MIGRATIONS
    ) -> "Database":
        """Connect read-only; admission occurs in each coherent read snapshot."""
        return cls._connect_existing(path, migrations, readonly=True, timeout=0.25)

    def open_for_tool(self, *, readonly: bool) -> "Database":
        """Open a worker-owned handle without creating, migrating or repairing."""
        return self._connect_existing(
            self.path,
            self.migrations,
            readonly=readonly,
            timeout=5.0,
            search_enabled=self._search_enabled,
        )

    @classmethod
    def _connect_existing(
        cls,
        path: Path,
        migrations: Sequence[Migration],
        *,
        readonly: bool,
        timeout: float,
        search_enabled: bool = True,
    ) -> "Database":
        mode = "ro" if readonly else "rw"
        connection = sqlite3.connect(
            Path(path).resolve().as_uri() + f"?mode={mode}",
            uri=True,
            autocommit=True,
            timeout=timeout,
        )
        connection.row_factory = sqlite3.Row
        try:
            if not readonly:
                register_writer(connection)
            connection.execute("PRAGMA foreign_keys = ON")
            if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
                raise sqlite3.DatabaseError(
                    "SQLite foreign-key enforcement could not be enabled."
                )
        except BaseException:
            connection.close()
            raise
        return cls(
            Path(path), connection, search_enabled=search_enabled, migrations=migrations
        )

    @property
    def path(self) -> Path:
        return self._path

    @property
    def is_open(self) -> bool:
        return self._connection is not None

    @property
    def schema_version(self) -> int:
        return current_schema_version(self._require_connection())

    @property
    def foreign_keys_enabled(self) -> bool:
        row = self._require_connection().execute("PRAGMA foreign_keys").fetchone()
        return row[0] == 1

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Run a non-nested transaction and roll it back on any failure."""

        connection = self._require_connection()
        if connection.in_transaction:
            raise NestedTransactionError("Nested transactions are not supported.")

        connection.execute("BEGIN IMMEDIATE")
        try:
            validate_current_archive(connection, self.migrations)
            yield connection
            # A stale process or lower-level caller must not introduce a retired
            # or malformed contract between startup and the next operation.
            validate_current_archive(connection, self.migrations)
            if self._search_enabled:
                try:
                    _refresh_validated_documents(connection)
                except SearchIndexError:
                    raise
                except sqlite3.Error as error:
                    raise SearchIndexRepairRequiredError(
                        "Search documents could not be refreshed with the canonical "
                        "change."
                    ) from error
            connection.execute("COMMIT")
        except BaseException:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise

    @contextmanager
    def read_group(self) -> Iterator[None]:
        """Let cooperating repository readers share one checked read transaction."""
        if self._read_group is not None:
            yield
            return
        records = {}
        with self.read_snapshot(one_shots=records):
            self._read_group = records
            try:
                yield
            finally:
                self._read_group = None

    @contextmanager
    def read_snapshot(
        self, *, one_shots: dict | None = None
    ) -> Iterator[sqlite3.Connection]:
        """Read one compatible snapshot without taking a writer reservation."""
        connection = self._require_connection()
        if self._read_group is not None and connection.in_transaction:
            if one_shots is not None:
                one_shots.update(self._read_group)
            yield connection
            return
        if connection.in_transaction or self._read_group is not None:
            raise NestedTransactionError("Nested transactions are not supported.")
        was_query_only = connection.execute("PRAGMA query_only").fetchone()[0]
        connection.execute("PRAGMA query_only = ON")
        try:
            connection.execute("BEGIN")
            validate_current_archive(connection, self.migrations, one_shots=one_shots)
            yield connection
            connection.execute("COMMIT")
        except BaseException:
            if connection.in_transaction:
                connection.execute("ROLLBACK")
            raise
        finally:
            connection.execute(f"PRAGMA query_only = {int(was_query_only)}")

    def close(self) -> None:
        """Close the connection. Calling close more than once is safe."""

        connection = self._connection
        if connection is None:
            return
        self._connection = None
        connection.close()

    def reconnect(self) -> None:
        """Resume unchanged object references after an abandoned location move."""
        if self.is_open:
            raise RuntimeError("Close the database before reconnecting.")
        reopened = type(self).open(
            self.path, migrations=self.migrations, allow_create=False
        )
        self._connection, reopened._connection = reopened._connection, None
        self._search_enabled = reopened._search_enabled

    def rebuild_search_index(self) -> None:
        """Deterministically replace the derived full-text projection."""

        if not self._search_enabled:
            return
        try:
            with self.transaction() as connection:
                _rebuild_validated_index(connection)
        except SearchIndexError:
            raise
        except sqlite3.Error as error:
            raise SearchIndexRepairRequiredError(
                "The local search index could not be rebuilt from canonical data."
            ) from error

    def check_search_index(self, *, verify_projection: bool = True) -> None:
        """Verify the local FTS structures and their canonical projection."""

        if not self._search_enabled:
            return
        try:
            with self.transaction() as connection:
                check_search_index(
                    connection,
                    verify_projection=verify_projection,
                )
        except SearchIndexError:
            raise
        except sqlite3.Error as error:
            raise SearchIndexRepairRequiredError(
                "The local search index could not be verified."
            ) from error

    def backup_to(self, destination: Path) -> Path:
        """Create and verify an atomically installed SQLite recovery snapshot."""

        source = self._require_connection()
        if source.in_transaction:
            raise NestedTransactionError(
                "A backup cannot start inside another database transaction."
            )

        destination_path = Path(destination)
        parent = destination_path.parent.resolve(strict=True)
        if not parent.is_dir():
            raise NotADirectoryError(f"Backup destination is not a folder: {parent}")
        resolved_destination = (parent / destination_path.name).resolve(strict=False)
        resolved_source = self._path.resolve(strict=True)
        if resolved_destination == resolved_source or (
            resolved_destination.exists()
            and os.path.samefile(resolved_destination, resolved_source)
        ):
            raise ValueError("The live Reckonsolve database cannot be its own backup.")

        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination_path.name}.",
            suffix=".tmp",
            dir=parent,
        )
        os.close(descriptor)
        temporary_path = Path(temporary_name)
        installed = False
        try:
            target = sqlite3.connect(temporary_path, autocommit=True, timeout=5.0)
            target.row_factory = sqlite3.Row
            try:
                _copy_backup(source, target)
                validate_current_archive(target, self.migrations)
                quick_check = target.execute("PRAGMA quick_check").fetchone()
                if quick_check is None or quick_check[0] != "ok":
                    raise sqlite3.DatabaseError(
                        "The completed backup failed SQLite's integrity check."
                    )
                if target.execute("PRAGMA foreign_key_check").fetchone() is not None:
                    raise sqlite3.DatabaseError(
                        "The completed backup failed its foreign-key check."
                    )
            finally:
                target.close()
            os.replace(temporary_path, resolved_destination)
            installed = True
            return resolved_destination
        finally:
            if not installed and temporary_path.exists():
                temporary_path.unlink()

    def _require_connection(self) -> sqlite3.Connection:
        if self._connection is None:
            raise DatabaseClosedError("The database is closed.")
        return self._connection
