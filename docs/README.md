# Documentation

## Using Reckonsolve

Start with the [user guide](guides/user-guide.md) for choosing a mode, entering forecasts, adding answers, correcting mistakes, interpreting results, and backing up your journal.

| Guide | Purpose |
| --- | --- |
| [User guide](guides/user-guide.md) | Desktop workflows, scores, charts, uncertainty, worked examples, and data locations. |
| [CLI guide](guides/cli-guide.md) | Terminal commands and GUI/CLI boundaries. |
| [Forecasting guide](guides/forecasting-guide.md) | Choosing a question, setting an Adaptive Deadline, and making a One-Shot forecast. |
| [Changelog](../CHANGELOG.md) | Release changes and compatibility. |

Start with the [checks before saving](guides/forecasting-guide.md#before-saving). For an answer that already exists, see the [One-Shot rules](guides/forecasting-guide.md#one-shot-forecasting-rules). The user guide's [analytics section](guides/user-guide.md#learn-from-the-results) explains scores and calibration.

## Maintaining Reckonsolve

| Reference | Purpose |
| --- | --- |
| [Repository instructions](../AGENTS.md) | How to work in this repository. |
| [Product specification](product-spec.md) | Authoritative scope, invariants, and acceptance criteria. |
| [Architecture](architecture.md) | Current implementation and dependency boundaries. |
| [Architecture decisions](decisions/README.md) | Technical reasoning and current applicability. |
| [Development and testing](maintainer/development.md) | Setup, checks, disposable visual review, and private builds. |
| [Search evaluation](maintainer/search-evaluation.md) | Relevance requirements and a reproducible benchmark. |
| [Release checklist](maintainer/release-checklist.md) | Repeatable source-release verification and publication. |
| [Binary scoring](maintainer/design/binary-scoring.md) | Ordinary and Trajectory Brier, diagnostics, calibration, and uncertainty. |
| [Numeric scoring](maintainer/design/numeric-scoring.md) | Quantile semantics, WIS, calibration, and implied-distribution limits. |

The specification governs behavior. Guides explain it; the scoring references explain current mathematics for Adaptive and One-Shot; architecture and decisions explain implementation. Release-specific design proposals are preserved in the archive.

## Private working notes

Personal forecasting practice, exploratory planning, UX workshops, draft decisions, and roadmaps belong in the optional, Git-ignored `notes/` folder, maintained separately from the public project. Its contents are not included in a public clone or required for builds, tests, or documentation checks. When available locally, its `README.md` provides the private reading path.

The [product specification](product-spec.md#proposed-changes-and-authorization) governs current behavior and deliberately published future requirements. Private preferences or design approval do not authorize implementation. User guides, architecture, and scoring references describe current behavior. The [Journal-centered redesign](product-spec.md#38-journal-centered-redesign-approved-future-requirements) has four implemented slices and refinements. The [release record](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) owns technical evidence, final integrated visual approval and verified source publication on 2026-11-27. Published v0.9.0 uses schema 21 and CSV 6; v0.8.0 remains the historical schema-20/CSV-5 baseline. Installed-tool and personal-data operations require their own authorization.

## Development history

[The archive](archive/README.md) preserves completed milestone plans, earlier architecture descriptions, release-note drafts, and dated validation evidence. These are context, not current implementation instructions. They remain public GitHub files; archiving does not make them private or remove Git history.

Runtime databases, exports, backups, generated build output, local audit reports, and personal notes belong outside tracked documentation.
