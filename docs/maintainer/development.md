# Development and testing

Read the [repository instructions](../../AGENTS.md), the
[product specification](../product-spec.md) and [architecture](../architecture.md)
before changing product behavior or boundaries.

## Source setup

Use the Python version in `.python-version`, the dependency groups in
`pyproject.toml` and the locked environment.

```powershell
uv sync --locked
uv run reckonsolve-dev
uv run rscd --help
```

The development entry points use the separate Reckonsolve Dev identity. Their
ordinary use can create or change a persistent development journal. Automated
tests and visual reviews inject disposable data and presentation settings. An
installed uv tool is a separate snapshot. Follow the
[controlled update procedure](../guides/user-guide.md#adopt-the-redesigned-source)
to refresh it.

## Quality checks

Run the focused checks for the affected behavior. Run the full suite and lint
checks before closing an implementation milestone.

```powershell
uv run pytest
uv run ruff check .
uv run ruff format --check .
git diff --check
```

Use temporary databases, injected clocks, explicit disposable bootstrap
directories and independent connections. Keep domain and analytics checks
independent of Qt. Use pytest-qt for actual widget interaction. Keep generated
artifacts in ignored `build/<task>/` or a system temporary directory. If the
default uv cache is restricted, use `uv --cache-dir .uv-cache`. Create the
`build/` directory first if needed for `pytest --basetemp build/pytest-tmp`.
Use `-p no:cacheprovider` when cache writes are restricted.

### Privacy workflow

Publish only application source, documented behavior, required attribution and
wholly synthetic examples. Keep real journal content, screenshots of personal
records, runtime metadata, real paths, credentials and private notes out of the
tracked tree, commit/tag messages and source archives. Use ignored build output
or private notes for detailed audit results. Review prose and fixtures for
synthetic provenance. Automated rules cannot identify every personal narrative.

For each public checkout, the user installs the local hooks and verifies the
configured path. Check any existing custom hooks path before replacing it.

```powershell
uv sync --locked
git config --local core.hooksPath tools/hooks
git config --local --get core.hooksPath
```

The last command should report `tools/hooks`. The hooks use the existing
checkout interpreter. They need a readable Git index and objects, and block
when the checker cannot inspect them completely. Keep the public hooks scoped
to the public checkout. When adding or replacing hook scripts, verify Git
preserves their executable modes.

| Checkpoint | What to inspect |
| --- | --- |
| Before committing | Review the proposed file list and diff, stage only intended files and run `uv run python tools/check_privacy.py staged`. It checks the complete staged tree and proposed author/committer identity. |
| Commit | `pre-commit` repeats the full-index check and `commit-msg` checks the actual message. Use an explicitly reviewed public alias and the GitHub no-reply address from account settings. |
| Before pushing | `pre-push` checks outgoing commit trees, messages, identities and any tag annotations. Private content added in one commit and removed in a later one remains in the outgoing history. Fetch and review missing remote boundary objects. |
| Release | Check the exact committed tree with `uv run python tools/check_privacy.py tree HEAD` from its checkout, review incoming release contents and verify the published tag/source snapshot. Follow the [release checklist](release-checklist.md#check-repository-data-exposure). |

Diagnose and rerun failed checks. Do not use `--no-verify`, switch hook paths or
suppress a real finding to get past a check. New source roles, public aliases
and synthetic-fixture exceptions need deliberate review and regression coverage.
The scanner reports rule/location diagnostics and performs read-only Git operations.
`history TIP --base BASE` checks the target snapshot and commits newly reachable
relative to the base. New refs use the reviewed cleanup boundary when available.
That boundary governs outgoing checks, and previously published commits and tags
remain in history. See the
[post-publication data audit](../archive/releases/2026-11-13-redesign-readiness.md#committed-file-data-audit--2026-11-28).

The GitHub **Privacy** workflow is a secondary check after upload. It uses pinned
actions, read-only permissions, the event commit for branch pushes and tag
objects for annotation checks. Deletion events finish without scanning the removed
ref as new source. Use repository rules to require the `privacy` check on main
and limit bypass. GitHub repository settings are user-owned.

### Main window tests

| Workflow | Starting points under `tests/` |
| --- | --- |
| Window startup, geometry and empty results | `test_main_window.py` |
| Workspace returns, keyboard focus, filters and retrieval | `test_journal_workspace.py`, `test_journal_controls.py`, `test_journal_retrieval.py` |
| Long Detail histories, terminal results and editing | `test_detail_finish.py` and the affected Prediction or mode/type UI test |
| Report scope, separate sections and Settings | `test_performance_workspace.py` and `test_settings_ui.py` |
| Identity, writer exclusion, recovery and moves | `test_prediction_identity.py`, `test_upgrade_protocol.py`, `test_data_transfer.py`, `test_relocation.py`, `test_relocation_ui.py` |

For example, run `uv run pytest tests/test_prediction_creation_ui.py` for the
creation form. Use the explicit helper imports in `tests/main_window_fakes.py`
and `tests/main_window_helpers.py` where relevant. Offscreen Qt checks use
installed Segoe UI fallback metrics on Windows if the plugin supplies no fonts.
Font or offscreen capture findings supplement a native Windows walkthrough.

## Exploratory design work

Unpublished designs and workshop records belong to the optional, ignored
`notes/` repository. For authorized work involving those notes, start with its
README if available. The public project builds and tests independently. Publish
accepted future requirements under the
[specification's authorization rules](../product-spec.md#proposed-changes-and-authorization).

## Disposable visual review

From the repository root, run the profile that fits the changed workflow.
`--help` lists all profile names.

```powershell
uv run python tools/run_visual_review.py --help
uv run python tools/run_visual_review.py detail
```

Each launch seeds a fresh synthetic temporary journal and isolated presentation
preferences. Close the final review window to discard it. The five explicit-file
profiles bypass the managed bootstrap and show the active path in Settings.
`relocation` and `integrated` use a temporary managed bootstrap, print the
directory with prepared move folders and expose **Choose folder…**. Use the
prepared destinations. A normally launched development app or CLI opens its own
persistent journal, so it cannot inspect these temporary profiles.

| Profile | Use it for |
| --- | --- |
| `empty` | A new journal and honest empty Journal and Performance states. |
| `representative` | Ordinary creation, retrieval and Detail across the four contracts, including locked and pending examples. |
| `long-text` | Wrapping, readable units, long criteria and selectable prose. |
| `detail` | Long and corrected histories, scored and unscored outcomes, terminal writing and exact quantile ties. |
| `performance` | Four answered populations, both Numeric constraints, exact-unit scope and a tag with zero scored results. |
| `relocation` | Reviewed move, recovery paths and reopening the same journal using a managed temporary bootstrap. |
| `integrated` | Combined Detail and Performance fixtures, managed relocation and cross-workspace returns. |

Choose cases from the walkthroughs below according to the changed behavior.
Inspect affected states in both appearances, with keyboard-only operation,
the supported 760 × 520 logical minimum and larger geometry. Check relevant
Windows scaling at 100%, 150% and 200%, recording the scales actually reviewed.
Keep exact wrapped values, selectable history, accessible labels and text
alternatives available. Record source revision, profile, environment, results
and limits. Offscreen renders and simulated scaling are separate evidence from
human native review.

### New Prediction and Detail review

Use `detail` or `integrated`.

- Create affected mode/type combinations. Switch mode and type with entered
  work, try crossed quantiles, exercise Keep editing and discard, and confirm
  the ordinary and answered save destinations. Verify no partial history on
  cancellation or invalid input.
- Search for **Earlier forecast scored**, **No eligible forecast** or **Corrected
  Invalid reason** to distinguish latest, eligible, excluded and unscored
  forecasts. Open **All equal** and **Nearby percentiles** for exact wrapping
  and tie labels. Check score diagnostics and historical disclosures through
  resize, focus and appearance changes.
- On a **Long history** record, try both Timeline orders and the current-revision
  jump. Open Revise, consult Overview and return to the draft. Check that
  Journal and Keep Forecast preserve the forecast and that the actual saved
  event appears once in order. Check long criteria and selectable earlier
  versions without losing the draft.
- Try Resolve, Mark Invalid, Add Answer and Correct Transcription wherever
  eligible. Check disabled or unavailable actions in the other states, value
  and confirmation text, retained input after backing out and unchanged
  originals. **Corrected exercise** and **Reflection history** are useful for
  worked examples. Check Skip, later reflection and the preserved completion
  fact. For matched history, try **birchbeacon** or **copperbridge** with and
  without **Include superseded history**, then return to the same Journal
  retrieval.

### Performance and ordinary Settings review

Use `performance` or `integrated`. Check all four sections and their independent
denominators. Expand affected calibration tables and diagnostics. Filter by
Work or Personal and set each Numeric Unit separately. **No results yet** is a
tag with no eligible observations. Confirm readable plots/tables, counts and
truthful emptiness. **Reset View** restores default scope and collapse without
changing history.

Go to Settings and back. Confirm the report retains scope and useful position,
refreshes committed results and returns to its independent origin. Try a
backup/export into an ignored or temporary destination, search repair or
confirmed tag maintenance as relevant. Each tool's result and selectable
path stay at the tool during the visit. Leave and return to distinguish those
receipts from the durable last-successful-backup fact. Exercise load/repair
and stale request faults through the corresponding automated cases and
disposable data.

### Journal relocation review

Use `relocation` or `integrated` and read
[ADR 0023](../decisions/0023-native-journal-relocation-and-recovery.md)
for changes to move ordering or authority.

1. Cancel the chooser and then cancel a reviewed move. Confirm the active path
   and data remain the same. Inspect the review's selectable current,
   destination and recovery paths and reachable confirmation.
2. Confirm **Move and restart** to the prepared **New journal folder**. Verify
   the new path, a fresh Journal and the same history and Performance results.
   Confirm retained preferences and the separate recovery image.
3. Inspect conflict handling by choosing the current folder. Use the prepared
   **Another journal folder** for a second move or cancellation test as needed.
   Exercise interrupted phases, read-only old paths, exclusive writer checks
   and WAL recovery in the native disposable tests.

### Final integrated review

Use `integrated` for workflows that cross workspace boundaries.

1. Open a Journal result by keyboard. Go to Performance, change scope or expand
   detail, and go to Settings. Back should restore Performance, then the
   originating Detail and refreshed Journal retrieval. Check useful nearby focus
   if the origin disappears, plus the distinct direct Journal action.
2. Start an unfinished revision or Journal entry. Switch appearance and try
   leaving for New or Settings. Verify Keep editing returns to the intact task
   and explicit discard leaves no history. Check cancellation and successful
   creation return paths.
3. Exercise the relevant histories, dialogs and report states with both palettes,
   long text and narrow/scaled geometry using the common visual checks above.

## Source-package readiness checks

For a source package candidate, use `uv build --out-dir build/package-review`.
Inspect the source distribution and wheel for runtime or private files. Verify
the bundled resources and notices. Prepare runtime constraints from the same
lock with `uv export --locked --no-dev --no-emit-project`.

For installation tests, use explicitly disposable `UV_TOOL_DIR` and
`UV_TOOL_BIN_DIR` inside ignored build output and verify both resolved locations
before installing. Keep test packages and scripts separate from normal uv tools
and shell settings. Check version and help without database access. Inject
temporary data and presentation paths for recovery, refusal and restart.
Associate each result with its tested package or source tree. Test the frozen
Windows bundle separately when that artifact is part of the candidate.

## Documentation checks

```powershell
uv run python tools/check_docs.py
git diff --check
```

When private notes are present and affected, also run
`uv run python tools/check_docs.py --root notes` and `git -C notes diff --check`.
The offline checker verifies local Markdown links, heading fragments and
explicit anchors in tracked and new unignored files. Use `rg` to find bare paths
and old section references, and review external URLs and cross-repository links
separately. Check CLI examples with parser/help or disposable fixtures. Preview
complex equations in a math-capable renderer using the
[repository notation conventions](../../AGENTS.md#mathematical-notation).

## Private Windows build

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\build_windows.ps1
```

The script uses pinned PyInstaller from the `packaging` group and creates a
private `onedir` GUI bundle. It places the Windows system directory first in the
build process's DLL search path, then restores the caller's PATH. Build output
stays in ignored `build/` and `dist/`.

The default smoke test runs a copy of the bundle from a different directory
with injected disposable data. It checks local resources and FTS5, the four
contracts, supported upgrade and refusal, analytics, backup, format-6 export
and restart. Native journal relocation has its own tests and visual profile.
Record evidence for the artifact actually tested. Public releases ship source.
