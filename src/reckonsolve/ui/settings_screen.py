"""Organized local administration with a distinct result beside every tool."""

import logging
from collections.abc import Callable
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

from PySide6.QtCore import (
    QEvent,
    QSignalBlocker,
    QStandardPaths,
    Qt,
    QThreadPool,
    QTimer,
    Signal,
    Slot,
)
from PySide6.QtWidgets import (
    QBoxLayout,
    QComboBox,
    QFileDialog,
    QGridLayout,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from reckonsolve.application.errors import ApplicationError
from reckonsolve.data.forecast_contracts import ForecastContractIntegrityError
from reckonsolve.data.migrations import MigrationError
from reckonsolve.domain.transfer import (
    BackupResult,
    CsvExportResult,
    DataManagementStatus,
)
from reckonsolve.ui.components import (
    ContentPanel,
    PageHeader,
    PersistentMessageLabel,
)
from reckonsolve.ui.date_display import (
    DateFormat,
    format_datetime,
    windows_zone_description,
)
from reckonsolve.ui.icons import LucideIcon, apply_lucide_icon
from reckonsolve.ui.location_controls import LocationControls
from reckonsolve.ui.presentation_settings import AppearanceMode
from reckonsolve.ui.quantile_analytics import _label
from reckonsolve.ui.settings_tools import SettingsTool
from reckonsolve.ui.tag_manager import TagManagementOperations, TagManagerDialog
from reckonsolve.ui.visual_system import (
    ActionRole,
    Spacing,
    StatusTone,
    SurfaceRole,
    apply_action_role,
    apply_surface_role,
)

logger = logging.getLogger(__name__)


class SettingsOperations(TagManagementOperations, Protocol):
    def independent_settings(
        self, *, readonly: bool
    ) -> AbstractContextManager["SettingsOperations"]: ...
    def get_data_management_status(self) -> DataManagementStatus: ...
    def create_backup(self, destination: Path) -> BackupResult: ...
    def export_csv_bundle(self, destination: Path) -> CsvExportResult: ...
    def repair_search_index(self) -> None: ...


AttentionSettingsOperations = SettingsOperations


@dataclass(slots=True)
class _ToolJob:
    tool: SettingsTool
    destination: Path | None
    result: BackupResult | CsvExportResult | None = None
    error: Exception | None = None


class SettingsScreen(QWidget):
    busy_changed = Signal(bool)
    _completed = Signal(object)
    appearance_changed = Signal(object)
    date_format_changed = Signal(object)
    routine_notification_requested = Signal(str)
    tags_changed = Signal(object)
    archive_refused = Signal(object)

    def __init__(
        self, operations: SettingsOperations, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setObjectName("settingsScreen")
        self._operations = operations
        self._pool = QThreadPool(self)
        self._pool.setMaxThreadCount(1)
        self._job: _ToolJob | None = None
        self._last_backup_at: datetime | None = None
        self._completed.connect(self._finish, Qt.ConnectionType.QueuedConnection)
        self._suggested_backup_filename = "reckonsolve-backup.sqlite3"
        self._suggested_export_filename = "reckonsolve-export.zip"
        content = QWidget(self)
        content.setObjectName("settingsContent")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(16, 6, 16, 6)
        layout.setSpacing(int(Spacing.CONTROL))
        layout.addWidget(
            PageHeader(
                "Settings",
                title_object_name="settingsScreenTitle",
                parent=content,
            )
        )
        self.data_status_label = PersistentMessageLabel(
            accessible_name="Settings data status", parent=content
        )
        self.data_status_label.setObjectName("dataManagementStatus")
        self.data_status_label.setWordWrap(True)
        self.data_status_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        layout.addWidget(self.data_status_label)
        appearance = ContentPanel("Appearance", parent=content)
        apply_surface_role(appearance, SurfaceRole.CANVAS)
        self.appearance_mode = QComboBox(appearance.body)
        self.appearance_mode.setObjectName("appearanceMode")
        self.appearance_mode.setAccessibleName("Appearance")
        for title, mode in (
            ("Follow Windows", AppearanceMode.FOLLOW_WINDOWS),
            ("Light", AppearanceMode.LIGHT),
            ("Dark", AppearanceMode.DARK),
        ):
            self.appearance_mode.addItem(title, mode)
        appearance.body_layout.addWidget(self.appearance_mode)
        self.appearance_mode.currentIndexChanged.connect(
            lambda: self.appearance_changed.emit(
                AppearanceMode(self.appearance_mode.currentData())
            )
        )
        dates = ContentPanel("Dates and Time", parent=content)
        apply_surface_role(dates, SurfaceRole.CANVAS)
        self.date_format_input = QComboBox(dates.body)
        self.date_format_input.setObjectName("dateFormatPreference")
        self.date_format_input.setAccessibleName("Date format")
        for value in DateFormat:
            self.date_format_input.addItem(value.value, value)
        self.date_format_input.currentIndexChanged.connect(
            lambda: self.date_format_changed.emit(
                DateFormat(self.date_format_input.currentData())
            )
        )
        dates.body_layout.addWidget(self.date_format_input)
        self.time_zone_label = _label(windows_zone_description(), dates.body)
        self.time_zone_label.setAccessibleName("Windows time zone")
        dates.body_layout.addWidget(self.time_zone_label)
        location = ContentPanel("Database location", parent=content)
        location.setObjectName("dataManagementPanel")
        self.location_panel = location
        self.location_controls = None
        apply_surface_role(location, SurfaceRole.CANVAS)
        self.database_path_label = _label("Database: loading…", location.body)
        self.database_path_label.setObjectName("databaseLocation")
        self.database_path_label.setMinimumWidth(0)
        self.database_path_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
            | Qt.TextInteractionFlag.TextSelectableByKeyboard
        )
        location.body_layout.addWidget(self.database_path_label)
        self.backup_tool = SettingsTool(
            "Backups",
            "Complete SQLite backup for recovery.",
            "Back Up Now",
            "backUpNow",
            content,
        )
        self.last_backup_label = _label(
            "Last successful backup: loading…", self.backup_tool.body
        )
        self.last_backup_label.setObjectName("lastSuccessfulBackup")
        self.backup_tool.body_layout.insertWidget(1, self.last_backup_label)
        self.backup_button = self.backup_tool.button
        apply_action_role(self.backup_button, ActionRole.PRIMARY)
        apply_lucide_icon(self.backup_button, LucideIcon.DATABASE_BACKUP)
        self.backup_button.clicked.connect(self._back_up_now)
        self.export_tool = SettingsTool(
            "Export",
            "CSV files support analysis; they cannot restore the database.",
            "Export CSV Bundle",
            "exportCsvBundle",
            content,
        )
        self.export_button = self.export_tool.button
        apply_lucide_icon(self.export_button, LucideIcon.FILE_ARCHIVE)
        self.export_button.clicked.connect(self._export_csv_bundle)
        self.tag_tool = SettingsTool(
            "Shared tags",
            "Rename, merge or delete reusable tags across your journal.",
            "Manage Tags",
            "manageTags",
            content,
        )
        self.manage_tags_button = self.tag_tool.button
        self.manage_tags_button.clicked.connect(self._manage_tags)
        self.search_tool = SettingsTool(
            "Search index",
            "Rebuild derived search data from saved records.",
            "Repair Search Index",
            "repairSearchIndex",
            content,
        )
        self.repair_search_button = self.search_tool.button
        apply_action_role(self.repair_search_button, ActionRole.QUIET)
        apply_lucide_icon(self.repair_search_button, LucideIcon.REFRESH)
        self.repair_search_button.clicked.connect(self._repair_search_index)
        self.tools = (
            self.backup_tool,
            self.export_tool,
            self.tag_tool,
            self.search_tool,
        )
        shortcuts = ContentPanel("Keyboard shortcuts", parent=content)
        shortcuts.setObjectName("keyboardShortcutsPanel")
        apply_surface_role(shortcuts, SurfaceRole.CANVAS)
        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setVerticalSpacing(4)
        for row, (action, keys) in enumerate(
            (
                ("New Prediction · Journal, Detail or Performance", "Ctrl+N"),
                ("Focus Journal search · Journal only", "Ctrl+F"),
                ("Settings · outside creation", "Ctrl+,"),
                ("Submit active Prediction editor", "Ctrl+Enter"),
            )
        ):
            grid.addWidget(_label(action, shortcuts.body), row, 0)
            key_label = _label(keys, shortcuts.body)
            key_label.setWordWrap(False)
            key_label.setAccessibleName(f"{action}: {keys}")
            grid.addWidget(key_label, row, 1, Qt.AlignmentFlag.AlignLeft)
        grid.setColumnStretch(0, 1)
        shortcuts.body_layout.addLayout(grid)
        # Pair preferences/context with administration so all ordinary options
        # fit together without reducing the shared text/control scale.
        self.sections = QBoxLayout(QBoxLayout.Direction.LeftToRight)
        for panels in ((appearance, dates, location, shortcuts), self.tools):
            column = QVBoxLayout()
            column.setSpacing(4)
            for panel in panels:
                panel.layout().setContentsMargins(0, 3, 0, 3)
                panel.layout().setSpacing(4)
                panel.body_layout.setSpacing(4)
                column.addWidget(panel)
            column.addStretch()
            self.sections.addLayout(column, 1)
        layout.addLayout(self.sections)
        layout.addStretch()
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setObjectName("settingsScrollArea")
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        self.scroll_area.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.scroll_area.setWidget(content)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.scroll_area)
        self._layout_refresh = QTimer(self)
        self._layout_refresh.setSingleShot(True)
        self._layout_refresh.timeout.connect(self._reflow_sections)
        self.scroll_area.viewport().installEventFilter(self)
        self._reflow_sections()
        self.setTabOrder(self.appearance_mode, self.date_format_input)
        self.setTabOrder(self.date_format_input, self.backup_button)
        self.setTabOrder(self.backup_button, self.export_button)
        self.setTabOrder(self.export_button, self.manage_tags_button)
        self.setTabOrder(self.manage_tags_button, self.repair_search_button)

    def refresh(self) -> None:
        try:
            status = self._operations.get_data_management_status()
        except (ForecastContractIntegrityError, MigrationError) as error:
            self.archive_refused.emit(error)
            return
        except ApplicationError as error:
            self.data_status_label.show_message(str(error), StatusTone.ERROR)
            return
        self._suggested_backup_filename = status.suggested_backup_filename
        self._suggested_export_filename = status.suggested_export_filename
        self.database_path_label.setText(f"Database: {status.database_path}")
        self.database_path_label.setToolTip(str(status.database_path))
        self._show_last_backup(status.last_successful_backup_at)
        self.data_status_label.clear_message()

    def leave(self) -> None:
        """Visit-local results expire on navigation, not minimization or recoloring."""
        for tool in self.tools:
            tool.clear_result()
        self.data_status_label.clear_message()
        if self.location_controls is not None:
            self.location_controls.clear_result()

    def eventFilter(self, watched, event) -> bool:
        if (
            hasattr(self, "_layout_refresh")
            and watched is self.scroll_area.viewport()
            and event.type() == QEvent.Type.Resize
        ):
            self._layout_refresh.start(0)
        return super().eventFilter(watched, event)

    def changeEvent(self, event) -> None:
        super().changeEvent(event)
        if hasattr(self, "_layout_refresh") and event.type() in (
            QEvent.Type.FontChange,
            QEvent.Type.StyleChange,
        ):
            self._layout_refresh.start(0)

    def _reflow_sections(self) -> None:
        actions = [tool.action_row for tool in self.tools]
        if self.location_controls is not None:
            actions.append(self.location_controls.action_row)
        # Reserve the scrollbar lane so the layout choice does not change
        # because stacking introduced a vertical scrollbar.
        column_width = max(row.inline_width() for row in actions)
        reserve = int(Spacing.PAGE) + 32 + 16
        stacked = self.scroll_area.width() < 2 * column_width + reserve
        for row in actions:
            row.set_stacked(stacked)
        direction = (
            QBoxLayout.Direction.TopToBottom
            if stacked
            else QBoxLayout.Direction.LeftToRight
        )
        if self.sections.direction() != direction or self.sections.spacing() < 0:
            self.sections.setDirection(direction)
            self.sections.setSpacing(int(Spacing.ORDINARY if stacked else Spacing.PAGE))

    def add_location_controls(self, controls: LocationControls) -> None:
        self.location_controls = controls
        self.location_panel.body_layout.addWidget(controls)
        focus_target = controls.focusProxy() or controls
        self.setTabOrder(self.date_format_input, focus_target)
        self.setTabOrder(focus_target, self.backup_button)
        self._layout_refresh.start(0)

    def set_appearance(self, mode: AppearanceMode) -> None:
        with QSignalBlocker(self.appearance_mode):
            self.appearance_mode.setCurrentIndex(self.appearance_mode.findData(mode))

    def set_date_format(self, value: DateFormat) -> None:
        self.display_date_format = value
        with QSignalBlocker(self.date_format_input):
            self.date_format_input.setCurrentIndex(
                self.date_format_input.findData(value)
            )
        self.time_zone_label.setText(windows_zone_description())
        if self._last_backup_at is not None:
            self._show_last_backup(self._last_backup_at)
        for tool in self.tools:
            if tool.date_renderer is not None:
                tool.result.setText(tool.date_renderer())

    @property
    def busy(self) -> bool:
        return self._job is not None

    def _set_busy(self, busy: bool) -> None:
        for tool in self.tools:
            tool.button.setDisabled(busy)
        if self.location_controls is not None:
            self.location_controls.setDisabled(busy)
        self.busy_changed.emit(busy)

    def _run(
        self,
        tool: SettingsTool,
        message: str,
        operation: Callable[
            [SettingsOperations], BackupResult | CsvExportResult | None
        ],
        *,
        destination: Path | None = None,
    ) -> None:
        if self.busy:
            return
        tool.date_renderer = None
        job = _ToolJob(tool, destination)
        self._job = job
        self._set_busy(True)
        tool.show_result(message, StatusTone.NEUTRAL)
        operations = self._operations
        readonly = tool is self.export_tool

        def run() -> None:
            try:
                with operations.independent_settings(readonly=readonly) as worker:
                    job.result = operation(worker)
            except (
                ForecastContractIntegrityError,
                MigrationError,
                ApplicationError,
            ) as error:
                job.error = error.with_traceback(None)
            except Exception:
                logger.exception("Unexpected Settings tool failure")
                job.error = ApplicationError(
                    "The tool encountered an unexpected error. Check the result before retrying."
                )
            self._completed.emit(job)

        self._pool.start(run)

    def drain(self) -> None:
        """Join the worker and deliver its result even during shutdown."""
        self._pool.waitForDone()
        if self._job is not None:
            self._finish(self._job)

    @Slot(object)
    def _finish(self, job: _ToolJob) -> None:
        # A synchronous drain may have delivered this queued completion already.
        if job is not self._job:
            return
        self._job = None
        self._set_busy(False)
        error = job.error
        if isinstance(error, (ForecastContractIntegrityError, MigrationError)):
            self.archive_refused.emit(error)
            return
        if error is not None:
            message = str(error)
            if job.destination is not None:
                message += f"\nSelected destination: {job.destination}"
            job.tool.show_result(message, StatusTone.ERROR)
            return
        result = job.result
        if isinstance(result, BackupResult):
            self._show_backup_receipt(result)
        elif isinstance(result, CsvExportResult):
            self.export_tool.date_renderer = lambda: (
                f"Exported {result.csv_file_count} CSV files: {result.destination}\nAnalytical export · {_format_local_timestamp(result.exported_at, widget=self)}"
            )
            self.export_tool.show_result(self.export_tool.date_renderer())
        else:
            self.search_tool.show_result(
                "Search index repaired from canonical Prediction history."
            )

    def _back_up_now(self) -> None:
        destination = self._choose_destination(
            title="Create Reckonsolve Backup",
            suggested_filename=self._suggested_backup_filename,
            file_filter="SQLite database (*.sqlite3);;All files (*)",
            default_suffix=".sqlite3",
        )
        if destination is None:
            return

        self._run(
            self.backup_tool,
            "Creating backup…",
            lambda operations: operations.create_backup(destination),
            destination=destination,
        )

    def _show_backup_receipt(self, result: BackupResult) -> None:
        if result.last_successful_time_recorded:
            self._show_last_backup(result.completed_at)

        def receipt() -> str:
            message = f"Backup created: {result.destination}\nComplete SQLite backup · {_format_local_timestamp(result.completed_at, widget=self)}"
            if not result.last_successful_time_recorded:
                message += "\nThe file is usable, but its successful time could not be recorded in Settings."
            return message

        self.backup_tool.date_renderer = receipt
        self.backup_tool.show_result(
            receipt(),
            StatusTone.SUCCESS
            if result.last_successful_time_recorded
            else StatusTone.WARNING,
        )

    def _export_csv_bundle(self) -> None:
        destination = self._choose_destination(
            title="Export Reckonsolve CSV Bundle",
            suggested_filename=self._suggested_export_filename,
            file_filter="ZIP archive (*.zip);;All files (*)",
            default_suffix=".zip",
        )
        if destination is None:
            return

        self._run(
            self.export_tool,
            "Preparing CSV export…",
            lambda operations: operations.export_csv_bundle(destination),
            destination=destination,
        )

    def _repair_search_index(self) -> None:
        self._run(
            self.search_tool,
            "Repairing search index…",
            lambda operations: operations.repair_search_index(),
        )

    def _manage_tags(self) -> None:
        dialog = TagManagerDialog(self._operations, self)
        if dialog.archive_error is not None:
            self.archive_refused.emit(dialog.archive_error)
            return
        if dialog.latest_result is not None:
            self._tag_result(*dialog.latest_result)
        dialog.change_committed.connect(self._tag_committed)
        dialog.result_reported.connect(self._tag_result)
        dialog.archive_refused.connect(self.archive_refused)
        dialog.exec()

    def _tag_result(self, message: str, is_error: bool) -> None:
        self.tag_tool.show_result(
            message, StatusTone.ERROR if is_error else StatusTone.SUCCESS
        )

    def _tag_committed(self, change) -> None:
        self.tag_tool.show_result(change.message)
        self.tags_changed.emit(change)

    def _choose_destination(
        self,
        *,
        title: str,
        suggested_filename: str,
        file_filter: str,
        default_suffix: str,
    ) -> Path | None:
        documents = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.DocumentsLocation
        )
        initial_path = (
            Path(documents) / suggested_filename
            if documents
            else Path(suggested_filename)
        )
        selected, _selected_filter = QFileDialog.getSaveFileName(
            self, title, str(initial_path), file_filter
        )
        if not selected:
            return None
        destination = Path(selected)
        return (
            destination
            if destination.suffix
            else destination.with_suffix(default_suffix)
        )

    def _show_last_backup(self, value: datetime | None) -> None:
        self._last_backup_at = value
        self.last_backup_label.setText(
            "Last successful backup: Not yet"
            if value is None
            else f"Last successful backup: {_format_local_timestamp(value, widget=self)}"
        )
        self.last_backup_label.setToolTip(
            value.isoformat() if value is not None else ""
        )


def _format_local_timestamp(value: datetime, *, widget: QWidget | None = None) -> str:
    return format_datetime(value, widget)
