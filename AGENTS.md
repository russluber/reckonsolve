# Repository instructions

## Start here

- Read docs/product-spec.md in full before planning or implementing product behavior. It is authoritative for scope, terminology, invariants, acceptance criteria, and unresolved choices.
- Read docs/architecture.md before changing structure or dependency boundaries, and keep it aligned with implementation.
- This file governs how to work in the repository. User instructions take precedence.
- For implementation or a change to protected product rules, identify specification conflicts and resolve them explicitly with the user before proceeding. During authorized UX exploration, record proposed interface/workflow differences in the owning design document and continue within the design scope; reconcile them before implementation. Never silently change a governing requirement or bury an unresolved choice in code.
- Work only on the explicitly authorized milestone or coherent slice. Approval of a plan/specification is not implementation authorization.

## Current product boundary

Reckonsolve v0.9.0 is a single-user, local-first Windows forecasting journal. M1-M60 and the v0.9.0 redesign are completed history, with evidence preserved in docs/archive/. New work requires separate authorization. Optional private design work follows the notes policy below and does not authorize implementation. Adaptive is the default; One-Shot is an additional mode within Binary/Numeric types.

- Preserve applied migrations 1–20 unchanged. Published v0.9.0 uses schema 21 under the [storage and recovery contract](docs/product-spec.md#37-storage-compatibility-and-recovery). Preserve the four closed model/scoring pairs and canonical `deadline` and `one_shot` mode keys. Adaptive is the presentation name. CLI `--mode deadline` remains an alias for `--mode adaptive`.
- Refuse any archive containing a retired Binary-final or interval-v1 Numeric record, including mixed archives, before migration/repair/write. Missing, unknown, and mismatched identities are also refused without conversion, deletion, or partial loading.
- Preserve supported v0.7 history and staged supported schema-16/17 Binary upgrades. Historical SQL/shared storage are not permission to restore retired runtime workflows.
- Schema 19 owns One-Shot originals, reported times and transcription snapshots under ADR 0021. Schema 20 historically adds nullable Saved View mode persistence. Schema 21 retires Saved View configurations only through verified recovery/review and adds immutable transcription/postmortem source_action under ADR 0022. The release archive records scoped slice checks and final integrated visual acceptance.
- Search projection 3 is derived and repairable. CSV format 6 covers all four contracts and explicit One-Shot correction provenance; SQLite backup is complete recovery. CSV is analytical, not restorable.
- Live test-data purge, database reset, or bulk removal needs separate explicit approval and verified targets. No product plan or documentation cleanup grants that permission.

## Architecture and technology

- Use the pinned Python version and uv; keep uv.lock aligned with intentional dependency changes.
- Use PySide6 and standard-library SQLite; keep core behavior fully offline.
- Widgets and CLI invoke shared application operations. Keep validation, lifecycle, scoring, transactions, and persistence out of signal handlers and renderers.
- Domain and analytics remain independently testable without Qt; lower layers do not import UI modules. Isolate SQL behind the data boundary.
- Prefer straightforward modules, explicit data flow, type hints, pathlib, injected time, and clear expected-error handling. Avoid circular imports/global mutable state; never silently suppress unexpected exceptions.
- Do not casually add an ORM, migration/theme/chart framework, production dependency, cloud database, server, web frontend, API, or infrastructure for hypothetical scale. Explain a demonstrated need and obtain scope authorization where required.
- Runtime data lives outside source. Stable and development GUI/CLI identities remain isolated; tests never open either real user database.

## History and scoring safeguards

The governing rule is: let the user change their mind freely, but never rewrite the fact that they used to think something else.

- Saved forecasts, Reviews, Journal originals/corrections, Definition snapshots, terminal facts/corrections, and Postmortem completions are immutable. Initial creation and optional One-Shot answer are atomic.
- Adaptive belief changes append complete changed revisions. Reviews retain the forecast; Journals change neither forecast nor freshness. Cancel/no-op/invalid/stale/lock failures create no partial history.
- Numeric values use exact scaled base-ten quantities at immutable unit/precision/value constraint. Every forecast has exactly q05/q25/q50/q75/q95, ordered with ties allowed; never silently sort or round.
- Adaptive exact Deadline is immutable, after sequence one; revisions are system-timestamped, strictly ordered, and before Deadline. Reviews also stop there. Use transaction-time clock validation; never fabricate elapsed time.
- Adaptive Resolution separates immutable recorded-at from effective R, which cannot exceed original recorded-at. Cutoff is min(R,T); R<=t0 is unscored. Audited outcome/value/time corrections require explanations and never rewrite revisions.
- Binary Trajectory Brier uses exact standing durations and fixed initial-to-Deadline denominator, with Binary-only 0.25 neutral truncation after early resolution. Neutral truncation creates no forecast. Updating Gain is mechanical hindsight, not causal evidence.
- Adaptive Numeric WIS selects the last revision strictly before cutoff; there is no Numeric trajectory or neutral score. Preserve strict/inclusive whole-number ties, continuous-style calibration, and uncertainty.
- One-Shot has one original forecast and no Deadline, ordinary revision/Review, cutoff selection, updating attention, or trajectory metrics. Optional reported wall minutes are documentary, separate from app timestamps, and never gate or alter scores.
- One-Shot transcription corrections append complete snapshots, preserving originals and later-answer replay. Score pure Brier/WIS on effective corrected facts; count exactly one answered observation per Prediction.
- Unresolved/Invalid records never score. Modes never share score/calibration denominators. Do not pool raw WIS/Delta, even with matching unit labels.
- New Journals are nonterminal-only; body corrections remain transparent after terminal decisions, retaining original anchor and Timeline position. Current body appears once with collapsed history and matched-version search navigation.
- Terminal decisions are one-way. Postmortem/Skip are optional, preserved reflection/completion facts. Prefer Invalid over Delete; deletion is confirmed and transactionally restricted to untouched Open creation mistakes.

## UX and collaboration

- Keep Question and forecast inputs primary. Optional prose stays optional; do not force boilerplate criteria or timestamp evidence.
- Preserve the shared visual system, source-aware Back, archive context, safe geometry, accessible labels/focus/keyboard flow, selectable history, responsive layouts, and text alternatives for charts.
- Keep modes visually symmetric with reciprocal top-right actions. One-Shot language omits updating/deadline concepts.
- Use plain language and human-readable dates without changing canonical precision. Confirm destructive/historically consequential actions.
- For authorized presentation implementation, implement a coherent slice, run focused checks, and give the user a focused manual checklist using development/disposable data. Human visual judgment is an acceptance input; fix agreed tuning before closing the slice.
- No stable personal data is needed to evaluate presentation. Routine visual tuning inside approved behavior does not require a spec change; workflow/persistence/meaning changes do.

## Design workflow and private notes

- Keep unpublished charters, UX workshops, alternatives, draft decisions, and roadmaps in the optional, Git-ignored `/notes/` folder. It may be a separate private Git repository and is absent from a fresh public clone. Do not recreate private workshop content in public docs or publish it without the user's instruction.
- For authorized design work, read `notes/README.md` when present, then the relevant private charter, master, chapter, and procedure alongside the current public contract. If a requested exercise depends on unavailable private material, ask for that context rather than inventing replacement decisions. Normal builds, tests, and public documentation checks must not depend on notes.
- Keep one owner for each decision and issue, preserve stable identifiers and withdrawn items, and update the owning private documents after each exercise. Track evidence, maturity, open questions, and implementation authorization separately. Documentation-only work does not authorize an executable prototype.
- Before implementation, resolve the relevant open questions and contract differences, deliberately publish accepted future requirements and criteria in the specification, and confirm the explicitly authorized software slice. Design approval alone never grants implementation permission. Update guides and architecture with implemented changes; use ADRs for consequential technical reasoning.
- The public project and private notes have separate Git histories and remotes. Keep `/notes/` ignored by the parent; do not force-add it, create a submodule, or include private content in public patches/releases. Commit or push either repository only when explicitly asked.
- For documentation-only passes, run link/reference and diff checks on the affected public and private documents. Prototype review and runtime acceptance require separate evidence tied to the evaluated artifact and version.

## Working method

- Inspect Git status, relevant implementation/tests, and applicable spec sections before editing. Preserve user changes in a dirty tree.
- Prefer the smallest complete change preserving architecture. Do not refactor unrelated code.
- Modify product scope only when the user explicitly authorizes it. Surface consequential ambiguity rather than expanding scope.
- Do not commit, tag, push, publish, or rewrite Git history unless explicitly asked. The user owns those steps otherwise.
- Use the feedback loop for UI work; report changes, verification, and remaining limits clearly. Provide a commit message when requested or when closing an accepted implementation milestone.

## Verification

- Add/update meaningful tests for behavior changes and practical regression cases. Prefer pure domain/analytics tests; use pytest-qt for actual Qt behavior.
- Use temporary directories/databases and controlled clocks. Do not rely on network, personal data, or the user's clock.
- Cover history, atomic rollback, lifecycle/cutoff boundaries, exact signed quantities, ties, corrections, migrations/refusal, search, backup/export, restart, and independent connections.
- Run narrow checks during iteration and the full suite before closing an implementation milestone. Documentation-only changes need link/reference and diff checks; they do not require a new UI acceptance round or redundant runtime tests.

```text
uv sync --locked
uv run pytest
uv run ruff check .
uv run ruff format --check .
git diff --check
```

See docs/maintainer/development.md for disposable visual profiles and private packaging, and docs/maintainer/release-checklist.md for source publication. Definition of done: authorized behavior/spec acceptance satisfied, invariants intact, relevant verification passed, safe migrations covered where applicable, documentation aligned, and final report states practical limits.

## Documentation

### Placement and authority

Before adding or moving documentation, read [the documentation index](docs/README.md) and the existing reference for that topic. Update its established home instead of creating a competing guide.

| Location | Responsibility |
| --- | --- |
| [README.md](README.md) | Short product introduction, installation/run commands, compatibility/recovery summary, and links. |
| [docs/README.md](docs/README.md) | User and maintainer reading paths; update when adding, moving, or retiring an indexed document. |
| [User guide](docs/guides/user-guide.md) | Desktop workflows, data locations, recovery, score/chart interpretation, uncertainty, worked examples, and review habits. |
| [CLI guide](docs/guides/cli-guide.md) | Terminal workflows, command examples, and GUI/CLI boundaries. |
| [Forecasting guide](docs/guides/forecasting-guide.md) | Question selection, Adaptive Deadlines, and One-Shot forecasting rules. |
| [Product specification](docs/product-spec.md) | Authoritative scope, invariants, acceptance criteria, unresolved choices, and active authorized plans. |
| [Architecture](docs/architecture.md) | Current implemented modules, dependency direction, persistence, and transaction boundaries. |
| [docs/decisions/](docs/decisions/README.md) | Consequential technical reasoning and current applicability/supersession notes. |
| [docs/maintainer/](docs/README.md#maintaining-reckonsolve) | Repeatable development, verification and release procedures, plus current technical references. |
| `notes/` (optional, Git-ignored) | Personal forecasting practice, private charters, workshops, exploratory decisions, roadmaps, and local review backlogs, maintained in a separate repository. |
| [docs/archive/](docs/archive/README.md) | Concise dated release evidence and links to earlier public snapshots. |
| [CHANGELOG.md](CHANGELOG.md) | Maintained release summaries used to prepare GitHub release notes. |

AGENTS.md contains working policy and essential safeguards. Link to the spec for detailed product rules and the archive for release history. Keep the authoritative spec/architecture/ADR paths stable. Maintain user-facing guides in docs/guides/ with versionless filenames; versioned design/archive filenames identify their historical origins and do not require renaming for each app release.

### Writing and updating

- Update the affected guide when user behavior or commands change, the spec when an authorized product decision changes, and architecture when implemented structure changes. A documentation edit must not silently authorize a feature or override the spec.
- Link to the owning reference instead of copying its full rules or tutorial. Keep user instructions task-oriented and in plain language; keep detailed mathematics/design rationale in their established references.
- Keep the personal forecasting rulebook in private notes. Its revisions do not change the product contract. Keep question selection, Adaptive Deadline guidance, and One-Shot rules in the public forecasting guide and analytics interpretation in the user guide. Public documentation must stand on its own without linking to private notes.
- Document the actual interface: use current labels and valid command flags, distinguish Adaptive/One-Shot where their rules differ, and keep stable/development data identities explicit in examples.
- Separate proposed, implemented, manually accepted, and published status. Never describe a plan as shipped or old test evidence as verification of later edits. Avoid conversational debugging diaries and unverified test counts in current guides.
- Add a new guide only for a distinct audience or task that existing docs cannot reasonably cover. Do not add a docs framework, generated copies, or additional policy files without a demonstrated need.

### Mathematical notation

Apply these conventions to all new or edited mathematics in repository Markdown and mathematical explanations produced while working on this repository:

- Use `$...$` for inline expressions. For equation blocks, put `$$` on its own opening and closing lines, with blank lines around the block. Do not use `\(...\)` or `\[...\]` as Markdown math delimiters.
- Use `\operatorname{...}` for named scores/operators, such as `\operatorname{WIS}`, `\operatorname{IS}`, `\operatorname{QS}`, and `\operatorname{Brier}`. Standard LaTeX operators such as `\min` retain their built-in commands.
- Put word subscripts and superscripts in `\text{...}`, for example `\operatorname{WIS}_{\text{initial}}` and `t_{\text{revision}}`. Keep variables and numeric or variable indices in ordinary math notation.
- Preserve mathematical meaning and balanced LaTeX syntax. Keep literal code and command examples in code formatting. Check complex formulas in a math-capable preview; the documentation link checker does not validate mathematics. See [documentation checks](docs/maintainer/development.md#documentation-checks) for rendering guidance.

### Current guidance and historical records

- Keep unpublished charters, exploratory designs, alternatives, open issues, and roadmaps in private notes. Deliberately publish accepted future requirements and authorized implementation criteria in the governing specification, clearly separated from current behavior. On implementation completion, reconcile the current contract and retain appropriate dated acceptance evidence in the public archive. Completed milestones are not a new work queue or implementation permission.
- Keep architecture focused on the current system. Preserve important earlier reasoning in ADRs or clearly labeled archive records; do not rebuild chronological milestone appendices in active docs.
- Keep repeatable test and visual review procedures in the development guide. Record dated walkthroughs, artifact identities and acceptance limits with the release evidence. Use a permanent commit link when an archived record depends on an earlier procedure.
- Keep release evidence tied to its source, artifact and environment. Preserve relevant checks and limits, including tests that preceded final changes. Use pinned public Git revisions for superseded snapshots, completed plans, intermediate logs and obsolete drafts. When retiring a document from the current tree, update incoming links and carry forward any current requirement or unique release evidence.
- Preserve ADR reasoning. For partial supersession, update the applicability notes in the ADR index; for a fully replaced decision, mark it Superseded and link its successor. Historical compatibility promises never restore retired runtime support.
- Use CHANGELOG.md as the maintained release summary and prepare published notes from it. Keep reusable release steps in [the release checklist](docs/maintainer/release-checklist.md); put completed checklists and dated results in the archive. Historical note drafts are not parallel maintained release summaries.
- Keep an unpublished entry Unreleased until publication is verified; use the actual publication date in UTC and remove stale candidate/pending wording from current guides after release. Publication remains separately authorized.
- Keep the archive index and selected release evidence tracked. Earlier public versions remain in Git history and release snapshots. Personal notes, detailed local audit reports and runtime artifacts stay outside public tracking. Rewriting public Git history requires separate explicit authorization.

### Documentation verification

- Check relative file links and heading anchors in changed documents and incoming references when moving/renaming files or headings. Use `rg` to find obsolete references, including bare/backticked paths that a Markdown-link check would miss.
- Run `uv run python tools/check_docs.py` after documentation changes. It checks local Markdown links and section anchors offline; external URLs and bare/backticked paths still need separate review.
- Verify new or changed command examples against parser/help output or disposable fixtures. State when verification only checked syntax; do not execute data-changing examples against either personal database.
- Review Markdown structure, readable headings, tables, and blank lines before lists. Use repository-relative links in tracked docs; avoid machine-specific absolute paths.
- Run `git diff --check` and inspect the diff for intended changes. Documentation-only edits need targeted link/reference/example checks; run runtime tests only when executable behavior changes or a concrete verification risk requires them.

## Repository hygiene

### File placement

Before creating any file, choose its established home. Extend an existing file when it already owns the topic, and follow the current package boundaries and documentation placement rules above.

| Material | Home |
| --- | --- |
| Application code, bundled resources, and migrations | The appropriate existing package under `src/reckonsolve/`. |
| Tests and reusable test fixtures/helpers | `tests/`. |
| Reusable development, evaluation, and release tools | `tools/`. |
| PyInstaller specifications and frozen-build entry points | `packaging/`; build orchestration scripts belong in `tools/`. |
| User instructions and explanations | Existing guides in `docs/guides/`. |
| Reusable development/release checklists and current technical references | The appropriate existing document in `docs/maintainer/`; current scoring references remain in `docs/maintainer/design/`. |
| Published approved future requirements and authorized implementation criteria | `docs/product-spec.md`, with current and future requirements clearly distinguished. |
| Personal forecasting rulebook, private charters, UX workshop procedures, exploratory decisions, open issues, and roadmap | Optional, Git-ignored `notes/`; follow its `README.md` when available. |
| Consequential technical decisions | `docs/decisions/`. |
| Concise dated release acceptance and validation | `docs/archive/releases/`, indexed from `docs/archive/README.md`. Pin superseded records to their public Git revision. |
| Temporary reports, logs, screenshots, scratch scripts, and disposable test data/exports | Ignored `build/<task>/` or a system temporary directory; keep these untracked. |
| Persistent application data | The identity-scoped per-user application-data locations outside the repository, as defined by the architecture. |

Keep the repository root for established project entry points, configuration, README/CHANGELOG, repository policy, and root licenses/notices. Do not create task-specific checklists, reports, logs, or temporary folders there. Existing tools may retain their standard cache/build locations. When a distinct new document is justified, place it in the owning documentation directory and update the documentation index.

### Tracking and cleanup

- Follow the [privacy workflow](docs/maintainer/development.md#privacy-workflow) for every public checkpoint. Use wholly synthetic examples, disposable journals and redacted diagnostics. Never copy personal forecast content, actual journal excerpts, real user paths, host identifiers, screenshots or runtime metadata into public source, documentation, commit/tag messages or test fixtures.
- Keep the local privacy hooks installed in each public checkout. They inspect the full staged snapshot, proposed commit identity/message and every outgoing commit, with failures blocking the action. Do not bypass a failed or incomplete check. The checker uses read-only Git operations; staging, hook installation, commits, pushes, account settings and history changes remain user-owned.
- Before a handoff, inspect the complete candidate file list and provenance, run the privacy checks for the artifact actually being evaluated, and state that scope. A clean working copy does not establish that staged blobs are clean. A clean tip does not establish that earlier outgoing commits are clean. Reports print rule/location diagnostics without copying detected values.
- Public authorship uses an explicitly reviewed public alias and GitHub no-reply address. Required license/attribution records remain. Changes to the privacy checker, hooks or CI definition, new file roles, public aliases and exact synthetic-fixture exceptions require deliberate review and meaningful tests; never weaken a gate, broadly exempt a directory or suppress a real secret/private path to make a check pass.
- Automated scanning cannot identify every personal narrative or intentional bypass. The user and assistant must review new prose/data for wholly synthetic provenance. CI is a secondary check after upload and cannot replace local prevention. Known historical exposure remains a separate remediation decision.
- In this public repository, track source, tests, immutable migrations, public docs, configuration, licenses/notices, and uv.lock. Do not track environments, caches, bundles, databases, backups, exports, logs, secrets, machine-specific paths, or personal audit notes here. Private notes use their own repository and explicit commit/push authorization.
- Preserve root and bundled licenses/attribution records in their established locations; documentation cleanup must not remove required notices.
- Verify exact targets before destructive operations; avoid destructive Git/filesystem commands without explicit authorization.

## Outside current scope

Without an explicitly authorized specification change, do not add accounts/multiple users, cloud/social/mobile clients, synchronization, hosted/web/API architecture, extra forecast types/quantiles/distributions, automatic unit conversion, structured evidence/attachments/Collections/graphs, reminders, automatic probability decay, advanced scores, full review-session/anti-anchoring modes, import/conversion, public packaging/updaters, or speculative infrastructure.
