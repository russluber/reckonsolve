# Reckonsolve architecture

Reckonsolve is a native Windows forecasting journal with a companion CLI.
The unreleased source uses SQLite schema 22. Published v0.9.0 uses schema 21.
Both use search projection 3 and relational CSV format 6. The
[product specification](product-spec.md) governs behavior. The
[decision records](decisions/README.md) explain technical choices, and the
[archive](archive/README.md) records release evidence.

## 1. System context

Python 3.13 is managed with uv. PySide6 supplies the desktop UI and native
integration. The standard library supplies SQLite and CLI parsing. PyInstaller
belongs to the private-build dependency group.

```mermaid
flowchart TD
    UI[PySide6 desktop] --> APP[Application operations]
    CLI[Terminal CLI] --> APP
    APP --> DOMAIN[Domain rules]
    APP --> ANALYTICS[Scoring and analytics]
    APP --> DATA[SQLite repositories]
    DATA --> DB[(Canonical journal and derived FTS5 index)]
    UI --> PREFS[Identity-scoped presentation.ini]
```

Widgets and CLI renderers collect inputs and show results. Shared application
operations coordinate reviewed context and expected failures. The domain owns
validation and lifecycle meanings. Analytics computes scores from supplied facts.
Both are testable without Qt or a database. The data layer owns SQL, checked
snapshots, mappings, migrations and transactions. Lower layers never import UI
modules.

## 2. Composition and identities

`app.py` assembles QApplication, Database, PredictionOperations, presentation
settings and MainWindow. `cli.py` uses the same application operations without
constructing a desktop. Both close their database and location resources on exit.
CLI help and version exit before resolving a journal.

| Identity | Entry points | Fixed bootstrap directory |
| --- | --- | --- |
| Stable | `reckonsolve`, `python -m reckonsolve`, `reckonsolve-cli` / `rsc` | `%LOCALAPPDATA%\Reckonsolve` |
| Development | `reckonsolve-dev`, `reckonsolve-cli-dev` / `rscd` | `%LOCALAPPDATA%\Reckonsolve Dev` |

The bootstrap contains `presentation.ini` and the identity/location/move metadata
and lease. It initially contains `reckonsolve.sqlite3`. `paths.open_runtime_location`
selects the identity before resolving its active journal. `data/journal_location.py`
checks ownership, generation and move state. A configured journal opens with
SQLite `mode=rw` and recognized-history preflight. An existing empty, unrelated
or missing configured database does not start a fresh journal. Only a missing
default in a genuinely uninitialized profile may be created.

Tests can inject an explicit database/presentation location or an entire
disposable bootstrap. The normal interfaces share the matching active SQLite
database, with isolated identities. An installed uv tool is a separate source
snapshot. Changes become visible on the next CLI invocation or normal desktop
refresh/navigation/restart.

### Journal relocation

`application/relocation.py` coordinates review, phase transitions and explicit
recovery. `data/location_native.py` supplies Win32 lease, file identity, storage
validation, write fencing and durable metadata writes.
`data/relocation_snapshot.py` creates and verifies complete supported SQLite
images, including committed WAL state. Raw file and sidecar checks stream
the bytes separately from SQLite image verification. Recovery retains the
original header prefix to verify a partially written retirement notice.

The GUI blocks relocation while a Settings tool is running. Before the move,
it drains workers and closes its database and shared lease. Under the exclusive
lease and native file fence, the move verifies separate recovery and destination
images, then records the phase and protects the old path
before retiring its header. The write fence excludes already-open legacy
writers. Persistent old-path protection blocks them after the move, including
paths with WAL. A failed unprotected move can reconnect the original database
object. Uncertain authority prevents writes. Interrupted phases require explicit
desktop recovery and verification before a copy can resume operation.

On success the shared resolver reopens and verifies the intended journal.
`app.run` recreates the window and runtime under the same QApplication and
identity. Persistent presentation stays in the bootstrap. The new Journal starts
with fresh transient state. The ordering, failure modes and native limitations
are in [ADR 0023](decisions/0023-native-journal-relocation-and-recovery.md).

## 3. Module responsibilities

Paths in this table are relative to `src/reckonsolve/`.

| Area | Main entry points | Responsibility |
| --- | --- | --- |
| Application operations | `application/predictions.py`, `application/detail.py`, `application/quantiles.py`, `application/one_shot.py`, `application/reflection.py` | Model-aware writes, reviewed context, read models and expected-error translation. |
| Domain | `domain/forecast_contracts.py`, `domain/predictions.py`, `domain/quantiles.py`, `domain/one_shot.py` | Closed identities, exact values and times, complete statements and lifecycle rules. |
| Persistence | `data/database.py`, `data/migrations.py`, `data/predictions.py`, `data/quantiles.py`, `data/one_shot.py` | Connections, canonical history and checked read/write transactions. |
| Admission and upgrade | `data/forecast_contracts.py`, `data/upgrade.py`, `data/journal_migration.py`, `data/identity_migration.py`, `data/writer_contract.py` | Compatibility gates, protected snapshots, issued IDs and stale-writer exclusion. |
| Retrieval | `application/journal.py`, `data/journal.py`, `data/search.py`, `data/search_index.py`, `data/tags.py` | Checked Journal facts, grouped matches and order, repair and tag transactions. |
| Performance | `application/performance.py`, `data/analytics.py`, `analytics/` | Checked report inputs and separate pure score/calibration summaries. |
| Desktop workspace | `ui/main_window.py`, `ui/workspace_state.py`, `ui/creation_task.py`, `ui/read_requests.py` | Source-aware navigation, guarded drafts and current-request publication. |
| Terminal | `cli.py`, `cli_creation.py`, `cli_mutations.py`, `cli_one_shot.py` | Argument parsing, human prompts and exact text rendering through shared operations. |
| Transfer | `data/transfer.py` | Verified backup and consistent analytical ZIP export. |

## 4. Compatibility and migrations

`domain/forecast_contracts.py` defines the four closed model/scoring pairs.
`data/forecast_contracts.py` validates the complete archive before mutation.
Use the stored pair to dispatch behavior. Package version, `metadata_version` or
presence of a familiar table cannot identify a model. `deadline` and `one_shot`
remain the canonical mode keys. The historical tables and shared storage support
only the applicable current contracts. See the
[compatibility policy and schema history](product-spec.md#37-storage-compatibility-and-recovery)
and [ADR 0019](decisions/0019-retire-legacy-runtime-without-rebuilding-history.md).

Use the ordered migration registry with applied migrations immutable. Before
modifying a supported older journal, `data/upgrade.py` revalidates the source
inside an exclusive SQLite transaction and verifies a complete pre-upgrade image.
It compares the recovery file with the protected image in chunks through the
end of the file. If Saved Views exist, desktop confirmation is required.
Cancellation or failure rolls back writes, and a verified recovery image can
remain. Schema 21 removes
only the retired Saved View tables and dependencies and adds immutable One-Shot
correction provenance. Persistent writer guards prevent an already-open older
connection from writing after upgrade. See
[ADR 0022](decisions/0022-reviewed-journal-upgrades-and-writer-guards.md).

Schema 22 applies the same recovery protocol to schema 21 and earlier. It
seeds separate Prediction and tag counters from the largest stored IDs and
raises the required writer version to 22. The immediate transaction selects
the next ID. An insert trigger advances the counter, so rollback undoes both
changes. Deletion leaves the counter intact. See
[ADR 0024](decisions/0024-preserve-issued-identities.md).

## 5. Canonical history and transactions

The main runtime connection enables foreign keys and a bounded busy timeout.
Use explicit `BEGIN IMMEDIATE` for shared mutations and a checked snapshot for
coherent reads. Independent processes can read concurrently. Sequential writes
recheck active identity, model, lifecycle and expected revision, metadata or
correction context inside the transaction. Use transaction-time clock validation.
Expected lock and stale-context errors are explicit. Unexpected failures remain
visible and are logged or propagated by the relevant boundary.

Ordinary reads use `Database.read_snapshot()`, which enables SQLite's
`query_only` setting for a deferred transaction and restores the prior setting
on exit. A read group lets cooperating repositories share one checked snapshot
on that connection. No validated records survive into a later transaction.
Writers check the complete archive on entry and again before refreshing dirty
search documents and committing. Independent repair and upgrade operations
check the archive under their own locks.

Creation commits its parent, immutable contract and definition, complete initial
forecast, metadata/tags and optional One-Shot answer together. Adaptive revision
and Review each use the eligible reviewed anchor. Journal entries keep their
transaction-current forecast anchor. Versions of a corrected entry retain its
original placement. Protected metadata changes append a Definition snapshot in
the same write. Terminal corrections append audited facts and retain the
recorded-at original. Guarded Delete removes only a revalidated untouched
creation mistake and its eligible child rows.

The shared archive check verifies the complete expected migration sequence,
issued IDs and forecast contracts in the caller's transaction. Adaptive deletion
loads the latest remaining same-type Adaptive detail before committing. A failed
read rolls back the deletion.

Update dirty search fragments with the canonical write, including tag-library
changes across multiple Predictions. Build complete save responses inside the
write where later reads could otherwise fail after a successful commit. Pass
derived facts into renderers without letting a chart or scorecard perform a write.

## 6. Adaptive history and scoring

Exact instants use canonical UTC. `domain/forecast_contracts.py` validates the
immutable window and ordering. Revisions and Reviews must commit strictly before
the Deadline. Recorded-at remains an immutable audit time. Correctable effective
resolution determines the scoring cutoff together with the Deadline. Revisions at
or beyond the cutoff remain in history. A captured terminal anchor provides audit
context, and scoring derives eligibility from canonical revision times.

`analytics/trajectory.py` integrates standing Binary probabilities over exact
elapsed microseconds using rational arithmetic and the fixed window denominator.
Its neutral loss after early resolution represents time beyond the active
forecast, without adding a forecast object. `analytics/quantiles.py` selects the
last eligible five-quantile revision and computes exact Weighted Interval Score
(WIS). Numeric storage uses complete ordered rows with scaled integers and
immutable unit, precision and value constraint. The central CDF is derived
presentation and supplies no score or calibration observations. See
[Binary scoring](maintainer/design/binary-scoring.md) and
[Numeric scoring](maintainer/design/numeric-scoring.md).

## 7. One-Shot persistence and replay

The original forecast occupies sequence one in a supported revision table.
Original answers use the matching terminal table with no Adaptive effective
resolution time. Separate reported-time rows preserve optional wall-minute
values, approximation and offset. App-entry and correction instants are distinct.

`data/one_shot_facts.py` reads identities, originals, effective facts and
corrections in four ordered streams. For each Prediction it independently
replays the correction chain and checks the result against the effective SQL
view. Browser and analytics readers can reuse those validated records inside
the same snapshot. Replay preserves a
later first answer after an earlier forecast correction with no answer. SQL and
domain checks protect original cardinality, version order and exact values.
`source_action` distinguishes `transcription` from the dedicated, reflection-only
`postmortem` write. Only an eligible blank-to-nonblank dedicated reflection save
qualifies as new work. Older repairs are never reclassified from prose.
[ADRs 0021](decisions/0021-one-shot-originals-and-transcription-snapshots.md) and
[0022](decisions/0022-reviewed-journal-upgrades-and-writer-guards.md) describe the
layout and transition.

`analytics/one_shot.py` scores the effective forecast and answer. The aggregate
uses each eligible Prediction once. Documentary and recording times do not select
or weight observations. The four populations stay separate.

## 8. Retrieval, reflection, and derived state

`data/search_index.py` derives local FTS5 fragments from canonical history.
Projection version 3 carries stable source provenance for effective and
superseded text. Indexed text can be rebuilt without changing underlying
history. Derived-state failure is a repair condition and remains distinct from
a successful empty result. See [ADR 0013](decisions/0013-rebuildable-sqlite-fts5-search-index.md).

Startup compares every projected field and duplicate count one Prediction at a
time. Search refuses an unready index. Ordinary reads never repair it.
When a write affects multiple Predictions, search refresh deletes old fragments
in bounded groups and recreates them in Prediction ID order. The write also
clears the corresponding dirty markers and records the new document count.
An error rolls back both the canonical change and the projection.

Detail and search projection use `data/batches.py` to load Journal corrections
through the Prediction's entry IDs. Each chain stays in sequence order and
retains its original entry's Timeline position and forecast anchor.

The projection deduplicates repeated wording within each source. Opening a
passage reads the selected source's canonical versions in the Detail snapshot,
including versions omitted from the index. A historical target must match
its owner, version, sequence, timestamp and text. The original Journal body
has a null correction ID. An unverifiable historical selection triggers a
Journal refresh.

Desktop Detail navigation and CLI `show` load the Prediction and its sections
in one read session. `application/detail.py` derives the chart and score from
the Timeline revisions and the same terminal history before rendering. CLI
`list` and `search` derive attention labels from their results using the same
clock and threshold as filtering. Tag Manager filters its loaded library
locally and checks the current selection against a fresh preview before
confirmation. Writes still recheck the full preview inside the transaction.

Journal checks the entire archive, then filters, ranks and counts all matches
before applying the page limit. The same snapshot supplies the visible resolved
Adaptive Predictions' scoring histories and any spelling suggestion. Journal
uses the same scoring rules as Detail. The current Question uses the Prediction's
creation time. Historical matches retain their source versions and change times.

Search streams matching fragments from SQLite and merges clause coverage by
row ID. The domain selects each Prediction's best match using the same rank
key that orders the visible passages. The CLI loads summaries and tag links
for candidate IDs in batches. Spelling suggestions count eligible words in
the requested history scope, including repeated occurrences.

`data/journal.py` selects the latest qualifying activity per Prediction in
SQLite. The fixed-width UTC timestamps sort in chronological order through
microseconds. The event list keeps the One-Shot Postmortem provenance check.
Forecast freshness and the effective reflection queue use their own rules.

Performance admits the whole archive in `AnalyticsRepository.get_performance_sources`
and loads the canonical sources and tags in one checked read snapshot.
It retains the full filter choices while loading Adaptive revisions and
terminal histories in bounded groups for the selected scope. The
application computes four section results with independent Numeric-unit filters.
Each Binary section counts observations and Yes outcomes in a single pass over
its own calibration data. The same counts supply proportions and uncertainty
intervals. Adaptive Numeric reuses the initial WIS when the first revision is
also the last eligible revision before cutoff.
Global archive refusal blocks the report. An isolated calculation error remains
associated with its section. No calibration, score or raw cross-question WIS
aggregate is persisted by the UI.

## 9. Desktop presentation boundary

**Navigation and drafts.** `ui/main_window.py` composes the routes,
`ui/workspace_state.py` owns their sources, and `ui/workspace_toolbar.py` renders
eligible actions. New Prediction retains different form drafts under
`ui/creation_task.py`. Contextual writing has one guarded active task.
Appearance changes cannot transition a task or commit its inputs.

**Independent reads.** `ui/read_requests.py` coalesces Journal and Performance
requests and publishes only current generations. The worker creates its own
read-only connection, releases it after the snapshot and never upgrades or
repairs. Journal keeps unchanged rows and focus during a same-request refresh.
When only the page limit increases, Journal hides the previous cards and count
until the new result arrives. It reuses cards whose row, query and date context
still match and appends only new cards when the prefix is unchanged. Changed
scope and failures clear retained results. Performance keeps session scope
and disclosure state in `ui/performance_state.py`, independent of the source
route. The UI thread owns Qt widgets and applies checked results.

**Detail.** `ui/prediction_detail.py` dispatches to the appropriate reading and
editing composition. `ui/detail_workspace.py` manages the independent panes
and contextual edit/Overview state. The Timeline reuses unchanged rows and
uses stable revision, source and version identities for history navigation.
`ui/editor_submit.py` routes the local form shortcut through the current primary
action. UI interval and chart components show exact source values and text
alternatives. They do not select scoring facts or alter history.

**Shared presentation and Settings.** `ui/visual_system.py`, `ui/components.py`
and `ui/icons.py` own semantic roles, reusable accessible controls and local
assets. `ui/presentation_settings.py` handles safe geometry, appearance and date
preferences independently of SQLite. `ui/settings_tools.py` and
`ui/settings_screen.py` retain selectable tool feedback for the current visit.
A single Settings worker runs backup, CSV export or search repair. It opens the
existing journal on its own connection, read-only for export and writable for
repair or the backup receipt. Opening this connection never creates or upgrades
a journal. Settings pauses navigation and other data tools until the UI thread
handles the result. Closing the window joins the worker and delivers any pending
result exactly once. Persistent backup metadata belongs to the data operation. The
[desktop contract](product-spec.md#34-desktop-presentation-contract) owns
workflow and presentation requirements. The [user guide](guides/user-guide.md)
describes the controls users see.

## 10. Backup, export, and private packaging

`data/database.py` limits consecutive busy or locked SQLite backup steps
to the connection's busy timeout. Progress resets the wait. It verifies the
completed temporary image against the full migration registry and forecast
contracts, then checks SQLite integrity and foreign keys before atomic
replacement. The backup includes issued IDs, canonical data, settings and
derived search state, separate from the host bootstrap and presentation files.

`data/transfer.py` checks the export destination before reading the CSV tables.
It streams ordered rows from one checked snapshot into temporary buffers, each
of which spills to disk above 64 KiB. The snapshot ends before compression.
The exporter checks ZIP member names and checksums before replacing the
destination. The format-6 dictionary explains exact Numeric values, model
identities and original/effective One-Shot corrections, including later-answer
replay and `source_action`. CSV is for analysis. Restoring a supported archive
uses SQLite recovery and normal admission.

The private Windows build collects local styles, icons, notices and runtime
libraries from the pinned packaging group. Test the copied bundle with disposable
data and keep build products out of source tracking. The
[private build procedure](maintainer/development.md#private-windows-build)
specifies the command and smoke checks.

## 11. Verification and evolution

Use controlled clocks, independent connections and explicit temporary journals
or bootstraps for storage, rollback, refusal and recovery checks. Keep domain
and scoring regressions independent of Qt. Use focused widget tests for actual
focus, geometry, draft and navigation behavior. The
[development guide](maintainer/development.md) owns repeatable checks.
Historical acceptance and publication evidence live in the archive. Record new
behavioral requirements in the specification and consequential implementation
tradeoffs in the ADRs after their respective review.
