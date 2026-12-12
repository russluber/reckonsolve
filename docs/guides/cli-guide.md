# CLI guide

Reckonsolve v0.9.0 includes the Journal-centered desktop and its matching CLI. The [release record](../archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) records verification, final visual acceptance and source publication. Installed tools remain separate snapshots; use the [controlled update procedure](user-guide.md#adopt-the-redesigned-source) when replacing them.

## Choose the matching identity

`rsc` is the shortcut for `reckonsolve-cli` and shares the stable desktop database. `rscd` is the shortcut for `reckonsolve-cli-dev` and shares the separate development database.

From a checkout, use `uv run rscd ...`. For commands installed with `uv tool install .`, use the bare command. Refresh an installed snapshot after updating source with `uv tool install --force .`. Use `uv tool update-shell` and reopen the terminal if commands are not on PATH.

```powershell
rsc --version
rsc --help
rsc create --help
rsc search --help
```

Folder relocation starts in Settings, not a new CLI command. Matching updated GUI/CLI builds use the same fixed identity bootstrap and active journal location. Close other matching commands/windows before a move. Pending or unavailable locations fail clearly without creating another journal; finish recovery in the matching updated desktop. Host location metadata and older installed snapshots are explained in [the user guide](user-guide.md#move-your-journal).

These examples use development data:

```powershell
uv run rscd list
uv run rscd list --mode adaptive
uv run rscd list --mode one-shot
uv run rscd show 1
uv run rscd search "remembered words" --mode one-shot --include-superseded-history
uv run rscd settings attention-days
uv run rscd settings attention-days --set 21
```

Both `list` and `search` default to all modes and accept `--status`, `--type`, `--mode` and `--tag`. The spelling `--mode deadline` remains an alias for `--mode adaptive`.

- Use `list --search TEXT` for a case-insensitive match on the Question. You can filter by one tag.
- Use `search QUERY` to search the full journal. Matches are grouped by prediction and identify their source. Add `--include-superseded-history` to search earlier audited text. You can repeat `--tag`, combine tags with `--tag-mode`, filter by attention or date, and choose the sort order. See `rscd search --help` for the options.

Retired Saved View commands are rejected before opening data.

## Create a prediction

```powershell
uv run rscd create binary
uv run rscd create numeric
uv run rscd create binary --one-shot
uv run rscd create numeric --one-shot
```

Creation is interactive. Binary defaults to 50% Yes; Numeric defaults to zero decimal places and requires unit, value constraint, and all five quantiles. Adaptive requires an exact Forecast Deadline. One-Shot offers an answer in the same command and optional documentary times. Text and tags remain optional.

Adaptive timestamps use offset-bearing ISO input, such as `2099-10-01T18:00:00-07:00`. Check the offset for the selected date. Resolution `now` means the outcome became knowable at recording time; otherwise enter the defensible effective time. One-Shot reported wall minutes are documentary and never affect scoring.

Blank optional prompts skip the field. Ctrl+C or end of input cancels an unfinished interaction without partial history. Creation commits the forecast and optional answer atomically.

## Work with an existing prediction

```powershell
uv run rscd revise 1
uv run rscd review 1
uv run rscd journal 1
uv run rscd resolve 1
uv run rscd invalidate 1
uv run rscd delete 1
```

`revise` appends a changed Adaptive forecast; `review` retains it unchanged. Both stop at the Deadline and reject One-Shots. `journal` adds reasoning while nonterminal without changing forecast or freshness. `resolve` records an Adaptive outcome or adds an answer to a waiting One-Shot, dispatching from the saved contract.

Lifecycle commands show current context and require confirmation. Invalid preserves history outside scoring. Delete requires an untouched Open record and rejects meaningful or terminal history.

CLI rationale, Journal, and Review-note prompts are single-line; the desktop supports multiline text. `show` displays exact values, original/effective terminal facts, Journal/Definition/correction history, Postmortem completion, and individual scores. One-Shot scores use the effective corrected guess and answer once.

## Configure attention timing

`settings attention-days` reads the stored Adaptive attention threshold; `--set N` changes it to a whole number from 1 through 9999. New journals default to 14 days. This is CLI-only and changes neither forecast freshness nor Journal Last active. The desktop has no Review after control.

If an older supported journal contains Saved Views, CLI opening refuses the review-dependent upgrade. Open the updated desktop to inspect the verified recovery location and confirm retirement. Forecasting history is retained.

## Backup and export

```powershell
uv run rscd backup .\reckonsolve-dev-backup.sqlite3
uv run rscd export-csv .\reckonsolve-dev-export.zip
```

Omit the destination to be prompted. Both use Settings' verified transfer operations. SQLite backup is complete recovery; format-6 CSV is analytical history with a data dictionary. A failed artifact operation preserves the prior destination.

## Desktop-only actions

Use the desktop for metadata edits, Journal corrections, terminal corrections, One-Shot Correct transcription, later Postmortem editing/Skip, global tag maintenance and search repair. The CLI inspects their history but has no correction or metadata mutation command.

## Shared data and failures

GUI and matching CLI open the same local SQLite database. A GUI change appears on the next CLI invocation; a CLI change appears when the desktop next opens or refreshes. Stable and development commands never copy or fall back between identities.

Simultaneous reads are supported; prefer sequential writes. Locks and stale reviewed context fail clearly instead of overwriting or merging. Inspect the current record and retry deliberately. Unsupported archives are refused before migration or repair, as described in the [user guide](user-guide.md#where-data-lives).

The CLI is a human interface. JSON output, bulk mutations, synchronization, and a stable scripting API are outside current scope.
