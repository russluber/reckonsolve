# Reckonsolve

Reckonsolve is a personal forecasting journal for developing better judgment under uncertainty.

## Run from source

Reckonsolve runs on Windows and works offline. Get the [v0.9.0 source release](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0) or work from a checkout. See the [v0.9.0 changelog entry](CHANGELOG.md#090---2026-11-27) for release changes.

For daily use, follow [Install and open the app](docs/guides/user-guide.md#install-and-open-the-app) to install the desktop (`reckonsolve`) and CLI (`rsc`). If you already have an installation, use the [update procedure](docs/guides/user-guide.md#adopt-the-redesigned-source) to protect your journal and update both commands together.

For development, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run these commands from the repository root.

```powershell
uv sync --locked
uv run reckonsolve-dev
```

This opens the separate development journal. Reckonsolve uses Python 3.13, PySide6, and SQLite.

## Two ways to forecast

| Mode | When to use it | How it works |
| --- | --- | --- |
| **Adaptive** | An uncertain outcome will become knowable later. | Set a permanent Forecast Deadline. Revise or review before it passes. |
| **One-Shot** | An answer already exists and you have yet to check it. | Write your final guess before looking. Enter it with the answer or add the answer later. |

Both modes support Binary Yes/No probabilities and Numeric five-percentile forecasts. Adaptive opens by default in **New Prediction**. Select **One-Shot** at the top right to switch. The Journal keeps your forecasts, corrected facts, and reflections. Performance shows scores and calibration separately by mode and type.

## Documentation

- [User guide](docs/guides/user-guide.md) for desktop tasks, recovery, and worked scoring examples.
- [CLI guide](docs/guides/cli-guide.md) for terminal commands and examples.
- [Forecasting guide](docs/guides/forecasting-guide.md) for choosing a question, setting an Adaptive Deadline, and making a One-Shot forecast.
- [Documentation index](docs/README.md) for maintainer references and development history.
- [Changelog](CHANGELOG.md) for release changes and compatibility notes.

## Data and compatibility

Stable and development have [separate journal locations](docs/guides/user-guide.md#where-data-lives). The desktop and CLI for the same identity share its active journal, including after a reviewed move.

**Before using this checkout with an existing journal**, follow the [update procedure](docs/guides/user-guide.md#adopt-the-redesigned-source). The unreleased source upgrades journals to schema 22. The published v0.9.0 desktop and CLI use schema 21 and cannot reopen an upgraded journal.

Use a verified SQLite backup for recovery. Format-6 CSV exports are for analysis. [Back up or restore your journal](docs/guides/user-guide.md#back-up-and-export).

The current app supports v0.7 forecasting history. A supported upgrade preserves a verified pre-upgrade recovery copy, with a review step if Saved Views are present. A retired Binary-final or interval-v1 Numeric record blocks the entire archive before any migration or repair. See [journal compatibility](docs/guides/user-guide.md#journal-compatibility).

## Development

See [development and testing](docs/maintainer/development.md) for quality checks, disposable visual profiles, and private builds. [The specification](docs/product-spec.md) governs scope. [AGENTS.md](AGENTS.md) contains repository working instructions.

## License

[MIT](LICENSE). Bundled Lucide resources retain their upstream [third-party notices](THIRD_PARTY_NOTICES.md).
