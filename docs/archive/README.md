# Documentation archive

These public records preserve completed development work. They are historical context, not current implementation instructions. Current behavior lives in the [product specification](../product-spec.md), current structure in [architecture](../architecture.md), and user guidance in the [documentation index](../README.md).

## Plans and architecture history

- [Specification through v0.8](product-spec-through-v0.8.md) — the full pre-cleanup specification, including M1–M60 plans and acceptance criteria.
- [Architecture through v0.8](architecture-through-v0.8.md) — the chronological implementation account before consolidation.

Older compatibility promises and legacy editors/scoring descriptions were superseded by legacy retirement. They do not authorize conversion, deletion, partial loading, or restoration of retired runtime models. Completed plans do not authorize new implementation.

## Forecasting design history

- [Binary trajectory planning excerpts](design/binary-trajectory-v0.7.md) — release-specific persistence/UI proposals, compatibility promises, acceptance criteria, and implementation planning from the earlier design.
- [Numeric forecasting planning excerpts](design/numeric-forecasting-v0.7.md) — earlier representation/storage proposals, retired-model coexistence, export/import assumptions, acceptance criteria, and implementation planning.

These excerpts retain original section numbers and historical wording. Legacy-coexistence promises were superseded; they do not describe current runtime support or authorize implementation. Current mathematics and mode-specific selection rules live in [Binary scoring](../maintainer/design/binary-scoring.md) and [Numeric scoring](../maintainer/design/numeric-scoring.md).

## Release evidence

Reckonsolve v0.9.0 received [final visual approval](releases/2026-11-13-redesign-readiness.md#final-visual-approval--2026-11-27) and was [published on 2026-11-27](releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27). Earlier references to pending checks and unreleased builds describe the stage being tested.

- [Redesign readiness](releases/2026-11-13-redesign-readiness.md) — adoption, recovery, candidate checks, publication and the [post-publication data audit](releases/2026-11-13-redesign-readiness.md#committed-file-data-audit--2026-11-28).
- [Post-review workspace refinements](releases/2026-11-13-workspace-refinement-verification.md) — Journal, Detail, Performance and toolbar changes, with the scope and limits of each check.
- [Final integration verification](releases/2026-11-13-final-integration-verification.md) — cross-screen checks and the Journal keyboard-focus repair.
- [Journal relocation verification](releases/2026-11-12-journal-relocation-verification.md) — native storage and process-interruption tests and the accepted walkthrough.
- [Journal/workspace checkpoint review](releases/2026-11-11-journal-workspace-review.md) — accepted walkthrough, automated checks and integration limits.
- [Performance/Settings verification](releases/2026-11-12-performance-settings-verification.md) — responsiveness measurements and three accepted walkthroughs.
- [New Prediction/Detail verification](releases/2026-11-11-prediction-detail-verification.md) — automated checks, captures and [reported completion review](releases/2026-11-11-prediction-detail-verification.md#reported-detail-completion-acceptance--2026-11-12).
- [v0.6 visual verification](releases/v0.6-visual-verification.md) — dated palette, scaling, layout, and interaction acceptance.
- [v0.8 manual acceptance](releases/v0.8-acceptance.md) — accepted M59 and M60 checklists.
- [v0.8 validation](releases/v0.8-validation.md) — automated/frozen checks and their limits, including checks performed before final UI refinements.
- [Historical search benchmarks](search-benchmarks.md) — dated synthetic retrieval measurements.

These are records of particular versions and runs. They do not claim fresh verification of later changes. Reusable procedures live under [maintainer documentation](../README.md#maintaining-reckonsolve).

## Archived release-note drafts

- [v0.7 draft](releases/v0.7-release-notes.md)
- [v0.8 draft](releases/v0.8-release-notes.md)

The [changelog](../../CHANGELOG.md) is the maintained release summary. These drafts preserve earlier publication copy and are not updated for subsequent releases.

Archiving changes navigation, not visibility: these files remain tracked on GitHub. Local reports, generated output, personal records, and runtime data stay untracked; removing previously committed material from Git history would be a separate task.
