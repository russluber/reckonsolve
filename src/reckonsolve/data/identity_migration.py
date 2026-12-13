"""Schema 22 keeps issued Prediction and tag identities after deletion."""

# Ordinary tables in schema 21. FTS updates also touch guarded projection state.
_GUARDED_TABLES = (
    "app_settings",
    "binary_trajectory_resolution_corrections",
    "forecast_reviews",
    "forecast_revisions",
    "invalidation_reason_corrections",
    "journal_entries",
    "journal_entry_corrections",
    "numeric_forecast_revisions",
    "numeric_quantile_definitions",
    "numeric_quantile_resolution_corrections",
    "numeric_quantile_revisions",
    "numeric_resolution_corrections",
    "numeric_resolutions",
    "one_shot_answer_times",
    "one_shot_corrections",
    "one_shot_forecast_times",
    "postmortem_completions",
    "prediction_definition_changes",
    "prediction_forecast_contracts",
    "prediction_invalidations",
    "prediction_tags",
    "predictions",
    "resolution_corrections",
    "resolutions",
    "schema_migrations",
    "search_dirty_predictions",
    "search_index_state",
    "tags",
)


def build_identity_statements() -> tuple[str, ...]:
    statements = [
        """CREATE TABLE issued_ids (
            entity TEXT PRIMARY KEY CHECK (entity IN ('predictions', 'tags')),
            last_id INTEGER NOT NULL CHECK (last_id >= 0)
        ) STRICT""",
    ]
    for table in ("predictions", "tags"):
        statements.extend(
            (
                f"INSERT INTO issued_ids SELECT '{table}', max(0, coalesce(max(id), 0)) FROM {table}",
                f"""CREATE TRIGGER record_{table}_id AFTER INSERT ON {table}
            BEGIN
                UPDATE issued_ids SET last_id = NEW.id
                WHERE entity = '{table}' AND last_id < NEW.id;
                SELECT RAISE(ABORT, 'Record ID was already issued') WHERE changes() != 1;
            END""",
                f"""CREATE TRIGGER preserve_{table}_id BEFORE UPDATE ON {table}
            WHEN NEW.id != OLD.id
            BEGIN SELECT RAISE(ABORT, 'Record IDs are immutable'); END""",
            )
        )
    statements.extend(
        (
            """CREATE TRIGGER preserve_issued_ids BEFORE UPDATE ON issued_ids
        WHEN NEW.entity != OLD.entity OR NEW.last_id < OLD.last_id
        BEGIN SELECT RAISE(ABORT, 'Issued IDs cannot go backwards'); END""",
            """CREATE TRIGGER retain_issued_ids BEFORE DELETE ON issued_ids
        BEGIN SELECT RAISE(ABORT, 'Issued IDs cannot be removed'); END""",
            """CREATE TRIGGER prevent_issued_id_replacement BEFORE INSERT ON issued_ids
        BEGIN SELECT RAISE(ABORT, 'Issued IDs cannot be replaced'); END""",
        )
    )
    # An already-open v0.9.0 process has a version-21 function, so the
    # original guards alone would still allow it to commit after upgrade.
    for table in (*_GUARDED_TABLES, "issued_ids"):
        for action in ("INSERT", "UPDATE", "DELETE"):
            name = f"journal_writer_{table}_{action.lower()}"
            if table != "issued_ids":
                statements.append(f'DROP TRIGGER "{name}"')
            statements.append(f"""CREATE TRIGGER "{name}" BEFORE {action} ON "{table}"
                WHEN reckonsolve_writer_version() < 22
                BEGIN SELECT RAISE(ABORT, 'This journal requires the updated Reckonsolve writer'); END""")
    return tuple(statements)
