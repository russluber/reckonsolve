# 0024: Preserve issued Prediction and tag IDs after deletion

- Status: Accepted for the unreleased source
- Date: 2026-12-12

## Context

SQLite can reuse an integer primary key when the row with the highest ID is
deleted. Two connections can then mistake a replacement for the Prediction
a user reviewed. An untouched replacement can have the same revision ID,
metadata version and One-Shot context. A reused tag ID can also redirect a
Performance selection.

## Decision

Use the existing [protected upgrade](0022-reviewed-journal-upgrades-and-writer-guards.md)
to add an `issued_ids` table in schema 22. Initialize separate counters for
Predictions and tags from their largest stored IDs, starting at zero for an
empty table. Preserve all existing IDs and relationships.

Select the next ID under the same immediate transaction that creates the
record. After insertion, a trigger advances the corresponding counter and
rejects reuse. Rollback also rolls back the counter. Guard both counters
against removal, replacement and decreases. Require writer version 22 on
every ordinary application table, including for already-open connections.

## Consequences

An old ID cannot target a replacement created after the upgrade. Continue
checking the reviewed versions, clock and eligibility for changes to a
surviving record. Forecast revision and correction IDs remain scoped to the
owning Prediction in reviewed operations.

The counters travel with SQLite backups and relocation. The guarantee applies
within one journal history, starting with IDs present at upgrade. Earlier
deletions left no record from which to reconstruct a counter. Restoring an
older backup returns to its earlier state and cannot account for later writes.
CSV format 6 and search projection 3 remain unchanged.

## Alternatives considered

- Adding SQLite `AUTOINCREMENT` to the existing primary keys would require
  rebuilding the two parent tables and preserving their dependent foreign keys,
  triggers and views. Two counters keep the migration additive for stored data.
- Creation times can coincide. A timestamp check alone cannot distinguish two
  otherwise identical creations.
- A process-local counter loses state on restart and cannot coordinate the
  desktop and CLI.
