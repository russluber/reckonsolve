# Documentation

## Using Reckonsolve

Use the [user guide](guides/user-guide.md) for setup and desktop tasks. Go directly to [backup and restoration](guides/user-guide.md#back-up-and-export) or [updating an existing installation](guides/user-guide.md#adopt-the-redesigned-source) if you already have a journal.

| Guide | Purpose |
| --- | --- |
| [User guide](guides/user-guide.md) | Desktop workflows, scores, charts, uncertainty, worked examples, and data locations. |
| [CLI guide](guides/cli-guide.md) | Terminal commands and GUI/CLI boundaries. |
| [Forecasting guide](guides/forecasting-guide.md) | Choosing a question, setting an Adaptive Deadline, and making a One-Shot forecast. |
| [Changelog](../CHANGELOG.md) | Release changes and compatibility. |

Before saving a forecast, [check the question](guides/forecasting-guide.md#before-saving). After adding answers, use the [worked examples in the user guide](guides/user-guide.md#learn-from-the-results) to interpret scores and calibration.

## Maintaining Reckonsolve

| Reference | Purpose |
| --- | --- |
| [Repository instructions](../AGENTS.md) | How to work in this repository. |
| [Product specification](product-spec.md) | Authoritative scope, invariants, and acceptance criteria. |
| [Architecture](architecture.md) | Current implementation and dependency boundaries. |
| [Architecture decisions](decisions/README.md) | Technical reasoning and current applicability. |
| [Development and testing](maintainer/development.md) | Setup, privacy and test checks, disposable profile selection, and package verification. |
| [Search evaluation](maintainer/search-evaluation.md) | Relevance requirements and a reproducible benchmark. |
| [Release checklist](maintainer/release-checklist.md) | Repeatable source-release verification and publication. |
| [Binary scoring](maintainer/design/binary-scoring.md) | Ordinary and Trajectory Brier, diagnostics, calibration, and uncertainty. |
| [Numeric scoring](maintainer/design/numeric-scoring.md) | Quantile semantics, WIS, calibration, and implied-distribution limits. |

The specification governs behavior. Guides explain it; the scoring references explain current mathematics for Adaptive and One-Shot; architecture and decisions explain implementation. Release-specific design proposals are preserved in the archive.

## Private working notes

Personal forecasting practice, exploratory planning, UX workshops, draft decisions, and roadmaps belong in the optional, Git-ignored `notes/` folder, maintained separately from the public project. Its contents are not included in a public clone or required for builds, tests, or documentation checks. When available locally, its `README.md` provides the private reading path.

The [product specification](product-spec.md) distinguishes the published application from [unreleased changes](product-spec.md#unreleased-journal-integrity-changes). Its [authorization rules](product-spec.md#proposed-changes-and-authorization) govern future changes. The [release record](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) identifies the published v0.9.0 source, final visual approval and scoped verification.

## Development history

[The archive](archive/README.md) collects dated release evidence and links to earlier plans, designs and drafts at pinned public commits. Current requirements live in the specification.

Runtime databases, exports, backups, generated build output, local audit reports, and personal notes belong outside tracked documentation.
