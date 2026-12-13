# CLI guide

Use the CLI to find predictions, record forecasts and answers, and back up or export the same journal you open in the desktop app.

## Choose the matching identity

| Command | Alias for | Journal |
| --- | --- | --- |
| `rsc` | `reckonsolve-cli` | Stable, shared with `reckonsolve` |
| `rscd` | `reckonsolve-cli-dev` | Development, shared with `reckonsolve-dev` |

For a stable installation, follow [Install and open the app](user-guide.md#install-and-open-the-app) or [Update an existing installation](user-guide.md#adopt-the-redesigned-source). From a source checkout, run `uv sync --locked` and use `uv run rscd`. The examples use that development command.

Use command help to check the syntax. For installed stable commands, run the same help with `rsc`.

```powershell
uv run rscd --version
uv run rscd --help
uv run rscd create --help
uv run rscd search --help
```

## Find a prediction

```powershell
uv run rscd list
uv run rscd list --mode adaptive
uv run rscd list --mode one-shot
uv run rscd show 1
uv run rscd search "remembered words" --mode one-shot --include-superseded-history
```

Use the ID shown by `list` or `search` in place of `1`. **Both** retrieval commands default to all modes and accept `--status`, `--type`, `--mode`, and `--tag`. `--mode deadline` is an alias for `--mode adaptive`.

- `list --search TEXT` matches the Question case-insensitively. You can filter by one tag.
- `search QUERY` searches the full journal and identifies each match's source. Use `--include-superseded-history` to include earlier audited text. Use repeated `--tag` and `--tag-mode` to combine tags. See search help for attention, date, and sort options.
- `show ID` reads one prediction with exact values, original and effective terminal facts, Journal and correction history, Postmortem completion, and scores.

## Create a prediction

```powershell
uv run rscd create binary
uv run rscd create numeric
uv run rscd create binary --one-shot
uv run rscd create numeric --one-shot
```

Creation is interactive. Binary defaults to 50% Yes. Numeric starts at zero decimal places and asks for a unit, value constraint, and five quantiles. Adaptive asks for an exact Forecast Deadline. One-Shot can save the forecast and optional answer together, with optional reported times. The reported times document when you made the guess and checked the answer.

Enter Adaptive timestamps in offset-bearing ISO form, for example `2099-10-01T18:00:00-07:00`. Check the offset for the selected date. Press Enter at a blank optional prompt to skip it. Ctrl+C or end of input cancels an unfinished interaction without partial history.

## Work with an existing prediction

Use the appropriate action for the selected record and substitute its ID. These are independent examples.

```powershell
uv run rscd revise 1
uv run rscd review 1
uv run rscd journal 1
uv run rscd resolve 1
uv run rscd invalidate 1
uv run rscd delete 1
```

- `revise` appends a changed Adaptive forecast. `review` records that you reconsidered and kept it. Both require an Adaptive record before its Deadline.
- `journal` adds reasoning while nonterminal and leaves forecast and freshness as they were. CLI rationale, Journal, and Review notes are single-line. Use the desktop for multiline text.
- `resolve` records an Adaptive outcome or answers a pending One-Shot. For an Adaptive resolution, use `now` if it just became knowable or enter the defensible earlier effective time.
- `invalidate` preserves the record outside scoring. `delete` is limited to an untouched Open creation mistake. Review the context shown before confirming terminal or destructive actions.

Use the desktop for [metadata changes and corrections](user-guide.md#correct-a-mistake), later Postmortem editing and Skip, global tag maintenance, and search repair. Inspect their results and history with `show`.

## Configure attention timing

```powershell
uv run rscd settings attention-days
uv run rscd settings attention-days --set 21
```

The default Adaptive attention threshold for a new journal is 14 days. Use a whole number from 1 through 9999. Setting it changes when the record needs attention. Forecast freshness and Journal Last active keep their saved values. This setting is CLI-only.

## Backup and export

```powershell
uv run rscd backup .\reckonsolve-dev-backup.sqlite3
uv run rscd export-csv .\reckonsolve-dev-export.zip
```

Omit the destination to be prompted. Both commands use the same transfer operations as Settings. Use the verified SQLite copy to recover the journal. The format-6 CSV ZIP includes a data dictionary for analysis. A failed transfer preserves an existing destination. See [backup and restoration](user-guide.md#back-up-and-export).

## Shared data and failures

The matching GUI and CLI use the same active SQLite journal. Changes appear on the next CLI invocation or when the desktop next refreshes. Prefer sequential writes. If a lock or stale-context error occurs, inspect the current record before retrying.

Use desktop **Settings** to [move your journal](user-guide.md#move-your-journal) or finish an interrupted move. The CLI refuses a pending move and reports the move record. Stable and development identities remain separate throughout.

Before using the unreleased CLI with a v0.9.0 journal, follow the [update procedure](user-guide.md#adopt-the-redesigned-source). Even a command that only lists records opens the journal and can upgrade schema 21 to 22 after preserving a verified copy. The older CLI cannot reopen it.

For an older supported journal that needs Saved View retirement review, open the updated desktop first. It shows the verified recovery location and asks for confirmation. Retired Saved View commands are rejected before opening the journal. Incompatible archives are refused before migration or repair. See [journal compatibility](user-guide.md#journal-compatibility).

The CLI is designed for interactive use. JSON output, bulk mutations, synchronization, and a stable scripting API are outside current scope.
