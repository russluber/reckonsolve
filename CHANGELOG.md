# Changelog

All notable changes to Reckonsolve are documented here.

## Unreleased

### Journal integrity

- Schema 22 keeps deleted Prediction and tag IDs from being reassigned. A pending save, deletion confirmation or Performance selection can no longer follow a replacement record. Existing IDs stay unchanged.
- Adaptive deletion now rolls back if loading the remaining latest Prediction fails.
- Check migration history on open connections and verify it in the completed SQLite backup before replacing an existing file.
- Open the exact historical passage selected in search even if a later correction restores the same wording. If Reckonsolve cannot verify that version, it refreshes the results.

The first journal open with this source preserves a verified recovery copy before upgrading a supported older journal. Update the desktop and CLI together. See [journal compatibility](docs/guides/user-guide.md#journal-compatibility).

### Journal performance

- Read settings, tags, forecasts, reports and CSV data without reserving SQLite's writer slot. Validate One-Shot histories in groups and reuse the results within each read.
- Keep desktop Detail and CLI `show` consistent when another process saves a correction. CLI `list` and `search` reuse their results for attention labels.
- Filter Tag Manager locally as you type and refresh stale selections before confirming a change.
- Load Adaptive scoring histories for the visible Journal page while keeping the full match count and sort order.
- Read Journal corrections together for each Prediction and refresh search results in batches after changes to shared tags.
- Reuse unchanged Journal cards and expanded matches when you select **Load more**.
- Reduce sorting during search, read CLI summaries only for matching candidates and stream text when suggesting a spelling correction.
- Count Yes outcomes once per Binary calibration band. Reuse the initial Adaptive Numeric score when the initial forecast is still the last eligible one.

### Backup, export and recovery

- Run backup, CSV export and search repair in the background, one at a time in Settings. Report a busy journal when a backup cannot make progress because of a lock.
- Reduce memory use during large CSV exports and verification of recovery files. The CLI now reports CSV format 6 correctly.

### Documentation

- Make setup, forecast entry, recovery, and CLI workflows easier to find while retaining the worked scoring and calibration examples.
- Consolidate the current specification and maintainer references. Preserve dated release evidence and link to earlier records at pinned public commits.

### Development

- [Refresh the installed desktop and CLI](docs/guides/user-guide.md#adopt-the-redesigned-source) from the current checkout with one PowerShell command.

- Resolve branch pushes by their immutable event commit in Privacy CI, supporting
  detached Actions checkouts while retaining annotated-tag checks. Skip branch
  and tag deletions, which publish no new source.

- Add offline privacy checks for staged files, commit messages/public identities,
  outgoing commit trees and tag annotations, with local hooks and a secondary
  GitHub workflow. Keep synthetic-data provenance review explicit and leave hook
  installation, repository settings and all real commits/pushes user-owned.

## 0.9.0 - 2026-11-27

[Published source release](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0).
Release dates use UTC. The Journal-centered desktop redesign preserves the four
forecasting contracts and immutable history safeguards. The
[release record](docs/archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27)
identifies the published source, final visual approval and technical evidence.

### Added

- Ctrl+Enter submits the active Prediction form through its existing primary button, including creation, revisions, Journal entries, reflection and corrections. Validation, review, confirmation and Escape behavior remain; Settings and button help list the shortcut.
- Journal home with explicit Enter/Search submission, quick views, modal Apply/Cancel filters, Reset View, complete result counts where appropriate and matched-version history navigation.
- A shared toolbar with source-aware returns, focused New Prediction, persistent Follow Windows / Light / Dark appearance and context-appropriate navigation. Performance and Settings also offer a direct Journal destination.
- A comprehensive Performance hub with four separate forecasting populations, paired sections, independent Numeric unit choices, uncertainty, compact supporting disclosures and a pinned Tag / Reset View strip. Report scope and reading position persist during the session.
- Settings with three date orders, Windows time-zone context, local backup/export/tag/search tools, visit-local results and reviewed journal relocation. Moving a journal preserves complete verified recovery/destination copies and matching GUI/CLI identity resolution.

### Changed

- Adaptive and One-Shot creation retain their four forecasting contracts, familiar inputs and mode/type drafts in a focused page. Source-aware cancellation and whole-task discard/save guards protect entered work; ordinary creation returns to Journal and answered One-Shot creation opens Detail.
- Prediction Detail uses lifecycle-specific headers, exact Numeric intervals with readable ties/connector labels, ruled Timeline entries, independent reading panes and contextual writing. Terminal reading is balanced; task transitions preserve inputs and honor reduced motion.
- Journal Entry headings use compact inline correction actions and natural-height edited dates. Numeric entries lead with their text and omit repeated forecast summaries; full forecasts remain in the header/revision history, and immutable anchors remain stored. Binary retains its short anchored percentage below the entry.
- One-Shot results use ruled reading blocks: Checked Answer and a prominent full-width score, followed by distinct reflection and Journal sections. Overview leads with Resolution Criteria and clearly separated context. Original/corrected facts remain available through compact disclosures, with complete captions and wrapped prose at enlarged text sizes. Confirmed Skip completes reflection while permitting deliberate later writing through More.
- Journal, Detail, New Prediction and Settings share centered workspaces up to 1,320 logical pixels; Performance uses 1,440. Quiet outlines, contrasting side margins, flat reading surfaces and rounded metadata chips create a consistent light/dark presentation. Creation retains narrower inner forms; compact ordinary Settings fits without scrolling, with safe exceptional overflow.
- Journal rows prioritize Question, keep Numeric values close together and wrap complete mode/status/tag metadata. Thin scroll thumbs expand within stable grab areas, and text/charts adapt to palette and font changes.
- Schema 21 retires Saved View configurations only after verified recovery and explicit review where needed, and records immutable One-Shot transcription/reflection provenance. Forecasting history remains intact; original recovery artifacts retain their configurations. CSV format 6 adds that provenance and remains analytical, not restorable.
- The attention threshold remains configurable through CLI-only `settings attention-days [--set N]`. Retired Saved View commands fail before data access. Ordinary desktop timestamps omit repeated offsets; exact entry/confirmation retains ambiguity cues.

### Fixed

- Journal outcome rows align padded status chips with neighboring text on every wrapped line. Actual values receive the emphasis, while captions, dates and smaller type/tag metadata stay quieter.
- Pending One-Shot Results flows directly into Journal Entries until an answer supplies its result and score. Numeric Performance calibration sections share ending rules. Journal and all Detail status chips use matching Title Case labels and lifecycle colors, including blue Open.
- Journal rows lead with forecast values and group outcome, status and dates. Preserve scoring and correction cues beside the forecast and place mode, type and tags below. Long Detail prose wraps within the reading panes, Numeric Revision stacks committed/draft pairs when needed, and Settings uses one column in tighter layouts.
- Remove the extra Locked header sentence, simplify Binary Resolve, give wrapped editor labels room to reflow, and match the creation divider colors.
- Creation forms separate their heading from Question with a quiet rule, omit the redundant Forecast heading, use Type, and show required Deadline in the blue accent. New One-Shot omits its introductory sentence. Probability entry uses quiet side-by-side minus/plus controls with native typing, keyboard stepping and bounds.
- One-Shot Results shows the effective Checked Answer in gold. Numeric headers mark its position with a gold diamond and legend. Outside answers and tied percentiles retain the saved forecast's meaning.
- Terminal forecast disclosures align below the score beside recorded/effective times. Invalid status uses consistent orange chips in Journal and Detail; redundant Performance mode headings are removed.
- Detail uses consistent Resolution Notes headings and Correct Reason actions across forecasting types.
- Reason History uses a Show/Hide link; Adaptive creation More Details and resolution Postmortem use chevrons. Contextual form labels keep compact natural heights, and nested reading disclosures share one ending rule.
- Expanded original/corrected histories release stale heights after resizing, removing surplus blank space while retaining complete selectable text. Definition History joins the underlined Show/Hide controls in all four forecasting contracts.
- Streamline desktop helper text: remove repeated cautions and instructions, shorten metric definitions and editor prompts, and keep historical events focused on dated facts. Useful chart keys, action consequences, score direction and complete original/corrected records remain.

- Empty or hidden history panels use their natural minimum height until Qt can measure wrapped content, avoiding negative-size warnings when Detail starts or an empty history expands.

- Adaptive Binary has a framed scorecard with visible probability scores and eligible forecast context. Underlined Show/Hide controls reveal timing/updating details, corrected Journal versions and Adaptive Resolution history, retaining exact facts, keyboard access and readable expanded prose.

- Adaptive and One-Shot Binary calibration plots in Performance use the surrounding workspace canvas color in both appearances, including repeated theme changes. Calibration data and chart geometry are unchanged.

- Adaptive Overview charts blend into both workspace palettes and avoid repeated disclosure headings. Supporting context and optional information use clearer reading groups; Numeric Scorecard has a distinct frame and compact WIS Breakdown chevron.

- One-Shot Numeric Score Breakdown uses grouped contributions, median error and interval diagnostics with clear labels, exact values and consistent ruled reading hierarchy. Nested score/audit sections share one ending boundary without stacked trailing lines.

- One-Shot audit disclosures group reported times separately from app timestamps and Numeric definition facts. Corrections lead with changed fields, clear Before/After comparisons and full-width prose; complete immutable snapshots remain available without repeating every unchanged field up front.

- Unchanged Journal background checks and returns retain readable rows and useful focus, avoiding repeated loading flashes and full row rebuilds. New requests, changed membership and read failures remain explicit.
- Long Adaptive histories reuse unchanged Timeline widgets and native layout items when saving entries, Reviews or revisions and switching order, avoiding a full-history redraw pause. Smooth pane changes retain their existing motion and reduced-motion behavior.
- Calibration surfaces, Actual markers, Numeric labels, action widths and expanded historical text retain readable palette/font/geometry treatment. Pending Numeric metric work is cancelled when its widget is destroyed.
- Effective reflection classification and save-response reads preserve immutable history and scoring. Shared application operations keep lifecycle, validation, transactions and storage outside renderers and signal handlers.
- Private Windows builds prefer system libraries during dependency discovery, preventing an unrelated tool's incompatible ICU DLL from breaking packaged startup. The caller's search path is restored on exit.

### Compatibility

Supported history, the four closed model/scoring contracts and exact immutable facts
are preserved. Retired or mismatched records refuse the entire archive before
migration, repair or partial loading. Use complete SQLite backups for recovery;
CSV is analytical. Source adoption and rollback follow the
[controlled update procedure](docs/guides/user-guide.md#adopt-the-redesigned-source).
No installer, updater or public executable distribution is introduced.

## 0.8.0 - 2026-10-07

[Published source release](https://github.com/russluber/reckonsolve/releases/tag/v0.8.0). Release dates use UTC; this publication was October 6 in Pacific time.

### Added

- One-Shot Binary and five-quantile Numeric Predictions for judgments made before
  checking an already-existing answer. Desktop and CLI support immediate or later
  answers, optional documentary times, and individual ordinary Brier/WIS scores.
- Append-only transcription corrections preserve original forecasts, answers, and
  reported times. One-Shot Detail includes causal history, Journals with collapsed edit
  history, metadata, search matches, and Postmortem/Skip workflows.
- One-Shot/Adaptive archive and search filters, retained in dynamic Saved Views.
- Separate One-Shot Analytics with mean Binary Brier, probability/quantile/interval
  calibration, counts, uncertainty, exact-unit/tag/type filters, and text alternatives.
- Relational CSV format 5 exports all four contracts and adds One-Shot original/effective
  facts and complete correction snapshots, with a bundled data dictionary.

### Changed

- The regular forecasting mode is now named Adaptive across the desktop, CLI output,
  and current guides. CLI filters accept `--mode adaptive`; `--mode deadline` remains
  compatible. Stored mode/model identities, Saved Views, and scoring rules are unchanged.
- Schema 19 adds the two One-Shot identities and history; schema 20 adds the Saved View
  mode filter. Supported v0.7 history survives unchanged. M60 adds no migration.
- Improved One-Shot creation layout, segmented time entry, readable date labels, Journal
  history, archive card sizing, and distinct orange Mark Invalid actions.
- Yellow Waiting for answer badges distinguish unanswered One-Shots; Needs Postmortem
  uses blue. New Prediction copy uses consistent sentence case and omits the unset
  Deadline prompt and explanatory footer, retaining its required heading.
  Removed the desktop creation commitment-guidance expander; advice remains in the docs.
- Expanded disposable source and relocated private-build checks cover One-Shots,
  cross-interface reads, format-5 export, repair, backup/restart, and compatibility refusal.

### Compatibility

- Adaptive forecasting remains the default. One-Shot has no Deadline, ordinary
  revisions, Reviews, trajectory score, or updating metrics; raw WIS is never pooled.
- Retired-only and mixed-with-retired archives, missing identities, and unknown or
  mismatched contracts remain refused without conversion, deletion, or partial loading.
- SQLite backup remains the recovery format. CSV is analytical; Saved Views, settings,
  and search indexes are excluded. This is a source release; no installer, signed executable, public binary, importer, or database conversion is included.

## 0.7.0 - 2026-09-23

### Added

- M46 schema-version-16 immutable forecast-model/scoring identities and exact-time foundations, preserving every existing legacy cohort without fabricated times or scores.
- M47 Binary trajectory creation in the desktop and CLI with a required exact, permanent Forecast Deadline; explicit UTC-offset entry and optional Rulebook guidance.
- Exact pre-Deadline revision/Review checks, transaction-time clock validation, strictly ordered immutable revisions, and contract-aware Detail, timeline, Dashboard, archive/search, metadata, and deletion behavior.
- M48–M49 exact duration-weighted Binary Trajectory Brier, audited effective Resolution time and corrections, individual scorecards, and separate aggregate trajectory feedback.
- M50–M53 schema-18 five-quantile Numeric storage and public desktop/CLI workflows, exact WIS scorecards, effective-time correction chains, and separate continuous-style/whole-number calibration.
- M54 cross-interface contract-integrity checks and parity across supported models; M54A compact Analytics guidance and resolved scorecard presentation.
- M55 relational CSV format 4 with complete model identities, exact Deadlines, quantile revisions, effective/recorded times, correction chains, and a bundled data dictionary. Expanded source and relocated private-build checks cover supported migration, backup, restart, search repair, export, and unsupported-archive refusal.

### Fixed

- Timeline reads now interleave anchored Journals and Forecast Reviews by original time for both forecast types, preserving causal order and clock-regression safeguards. Desktop timestamps and Deadline entry display through minutes without reducing stored event precision.

### Changed

- M54C replaces the required desktop Deadline checkbox with explicit calendar shortcuts and Custom date/time entry shared by Binary and Numeric. Local offsets follow the selected date's daylight-saving rules; repeated hours require a choice, nonexistent times are rejected, and an explicit-offset override remains available. Type switching retains the draft; successful creation resets it to Not set.
- M54B removes pre-v0.7 Binary and interval-v1 Numeric runtime workflows, legacy analytics/scorecards, interval-only chart/editor/domain paths, and test-only legacy creation factories. Trajectory Binary and five-quantile Numeric are the two supported models.
- Databases or backups containing retired predictions are refused as a whole before migration or search repair, including mixed archives. Missing, unknown, or mismatched identities are also refused. No conversion, deletion, or partial loading occurs.
- Supported v0.7 history stays on schema 18 without a new migration or canonical rewrite. Shared exact mathematics and historical migration/storage infrastructure are retained; supported schema-16/17 Binary upgrades, backup/restart, and disposable tooling use current contracts.
- README and the Analytics guide now describe the two-model support boundary. SQLite backup remains the complete recovery artifact; CSV format 4 is analytical, not an import or restore format.

### Release scope

- This is a source release; no installer, signing, public binary, importer, or additional forecast type is included.

## 0.6.0 - 2026-09-05

### Added

- A centralized, palette-aware desktop visual system with shared semantic colors, native-font roles, spacing, surfaces, badges, action hierarchy, focus treatment, disabled states, persistent messages, and local Lucide icon refresh.
- An expanded or icon-only application sidebar with a prominent New Prediction action, permanent Dashboard/Predictions/Analytics destinations, bottom Settings utility, and source-aware contextual return from Prediction Detail.
- Identity-isolated presentation settings for safe window geometry, maximized state, and sidebar mode outside canonical SQLite data.
- Shared page headers, content panels, count/status badges, empty states, and a non-reflowing shell notification host for disposable routine acknowledgments.
- Numeric Edit Details parity for Question, Background, Resolution Criteria, Forecast Deadline, Expected Resolution, and tags while unit and decimal precision remain immutable context.
- Searchable tag completion with removable filter chips and responsive side-by-side Predictions controls/results panes that stack when the window is narrow.
- Guarded global navigation shortcuts, a visible Settings reference, improved focus order, accessible descriptions, tooltip-backed icon-only controls, and nonvisual chart summaries.
- A recorded v0.6 visual-verification matrix and expanded private frozen-build checks for visual resources, shell modes, every primary screen, both Detail types, keyboard navigation, responsive sizes, schema-v15 preservation, search, backup, and restart.

### Changed

- New Prediction, both Prediction Detail variants, every focused forecast dialog, Dashboard, Predictions, Analytics, Settings, and tag management now use one calm, responsive presentation grammar without changing their application operations.
- Prediction Detail separates current belief, routine forecast work, lifecycle/destructive actions, optional metadata, terminal facts, causal history, and type-specific charts; long user-authored text remains selectable and wrapped.
- Predictions presents Search, Common filters, Detailed filters, and Saved Views in a compact stable order while retaining v0.5 matching, ranking, provenance, filtering, Saved View, and tag semantics.
- Analytics keeps one stable filter frame above responsive summary, calibration, performance, and update-feedback panels; plot/table pairs sit side by side at normal widths and stack at narrow widths.
- The private Windows smoke workflow now treats every schema-version-15 application and derived row as a compatibility boundary around presentation-only use.

### Release notes

- Reckonsolve v0.6 remains an offline, local-first, single-user source release. Existing v0.5 databases stay on schema version 15; no presentation migration is required.
- Presentation preferences live in an identity-specific `presentation.ini` beside the database and are intentionally excluded from SQLite backup, CSV export, CLI output, search, history, lifecycle, and analytics.
- This release does not add a Review Queue, another forecast model, a custom theme framework, logo artwork, an installer, signing, automatic updates, or public binaries.

## 0.5.0 - 2026-08-28

### Added

- Explainable, offline full-text search across Questions, tags, metadata, forecast rationales, Reviews, Journal history, and terminal text, with current-effective results by default and unmistakable opt-in superseded history.
- Ordinary-word, quoted-phrase, incremental-prefix, punctuation-safe, All/Any, and explicit one-edit spelling-suggestion behavior with one grouped result per Prediction and source-aware snippets.
- Rich archive filtering across lifecycle, forecast type, multiple tags, attention, inclusive local-calendar date meanings, and deterministic null-last sorts.
- Named dynamic Saved Views that retain complete query configurations through stable tag identities without storing result membership.
- Confirmed transactional tag rename, merge, and deletion with Prediction/Saved View counts, stale-metadata protection, and atomic search refresh.
- Matching read-only CLI `search`, `saved-views`, and `saved-view --id/--name` commands through both stable and development identities.
- An explicit Settings action that repairs the disposable search projection from canonical Prediction history.
- A named privacy-safe relevance suite, a recorded 2,000-Prediction/6,000-fragment performance corpus, and expanded private frozen-build validation.

### Changed

- Existing schema-version-13 v0.4 databases migrate through version 14's rebuildable FTS5 projection to version 15's Saved View persistence without changing canonical forecast history.
- Startup now verifies the complete search projection against canonical replay and repairs equal-sized mismatches before they can appear as false empty results.
- SQLite backup preserves Saved Views and search capability; relational CSV remains format version 3 and now documents every intentional v0.5 exclusion.
- The private Windows smoke workflow now covers schema-version-13 migration, FTS5, effective/history search, Saved Views, tag maintenance, independent canonical reads, failure reporting, repair, backup, recovery, and restart outside the source environment.

### Release notes

- Reckonsolve v0.5 remains a local-first, offline-capable, single-user source release.
- Creating a verified SQLite backup before first opening an existing v0.4 database remains recommended.
- This release does not add semantic search, Collections, another forecast model, logo artwork, a Windows installer, signing, automatic updates, public binaries, hidden query telemetry, or behavioral ranking.

## 0.4.0 - 2026-08-26

### Added

- Cross-shell `rsc` and `rscd` executable shortcuts for the stable and development CLI companions while retaining the descriptive command names.
- Milestone 26's schema-version-13 append-only foundation for Binary and Numeric Resolution corrections, Invalidation-reason corrections, and Postmortem completion facts.
- Effective terminal-history derivation with optimistic correction tokens, exact Numeric snapshots, immutable original terminal facts, and corrected-outcome selection for ordinary analytics.
- Milestone 27 desktop workflows for correcting Binary and exact Numeric Resolution facts, adding or revising a Postmortem after resolution, and correcting or clearing an Invalid reason without reopening the Prediction.
- Effective terminal summaries plus collapsed, complete original-to-current correction history on Binary and Numeric Prediction Detail.
- Milestone 28 type-aware resolved-prediction scorecards that show the captured scoring forecast, effective outcome or actual value, and individual Binary or Numeric metrics without creating another scoring observation.
- Milestone 29 retrospective initial-versus-final feedback for revised-and-resolved Binary and Numeric Predictions, with unrevised resolutions counted separately and existing type, tag, and exact-unit filters retained.
- Milestone 30 Needs Postmortem Dashboard queue for Resolved Predictions with a blank effective Postmortem and no earlier Skip fact.
- Confirmed Skip Postmortem completion that preserves resolution, score, lifecycle, and later Postmortem eligibility while remaining visible on Prediction Detail.
- Historically complete read-only CLI `show` output for original and effective terminal facts, every correction and Postmortem version, correction reasons and timestamps, and Skip completion.
- Relational CSV export format version 3 with Binary and Numeric Resolution corrections, Invalidation-reason corrections, and Postmortem-completion records.
- v0.4 portability and private-build coverage spanning schema-version-12 migration, corrected outcomes, later Postmortems, scorecards, update analytics, Needs Postmortem, backup, and restart.

### Changed

- Every terminal correction now receives a deliberate confirmation; score-affecting outcome or actual-value changes are identified explicitly and require a nonempty explanation.
- A corrected Binary outcome or Numeric actual value now recomputes its individual scorecard from the effective terminal fact while retaining the original scoring revision and resolution position.
- Binary paired feedback reports initial and final Brier plus initial-minus-final score improvement; Numeric feedback combines only unitless confidence and containment while reserving raw error, width, and interval-score comparisons for one exact unit.
- CSV export now produces a documented sixteen-file format-version-three analytical bundle while preserving every format-version-two file and relationship.

### Release notes

- Reckonsolve v0.4 remains a local-first, offline-capable, single-user source release.
- Existing v0.3 schema-version-12 databases migrate automatically to schema version 13 without replacing original terminal records. Creating a verified backup before upgrading remains recommended.
- This release does not add terminal-mutation CLI commands, a Windows installer, signing, automatic updates, public binaries, or application-logo artwork.

## 0.3.0 - 2026-08-25

### Added

- Paired `reckonsolve-cli` and `reckonsolve-cli-dev` source commands that use the same stable or development SQLite database as their matching desktop command.
- Human-readable `list` and `show` commands with type-aware forecasts, combined filters, attention indicators, terminal facts, and complete exact textual history.
- Interactive Binary and Numeric creation, revision, Journal, Forecast Review, Resolution, Invalidation, and guarded deletion workflows routed through the existing application operations.
- CLI creation of complete verified SQLite backups and documented format-version-two relational CSV ZIP exports.

### Changed

- Reckonsolve can now complete the forecasting loop through either matching interface without a synchronization subsystem, server, or second canonical store.
- CLI prose entry is intentionally line-oriented for rapid capture; the desktop interface and canonical stored text retain multiline support.
- Cross-interface coverage now exercises simultaneous reads, sequential writes, stale-context rejection, bounded write-lock failure, restart, migration, and stable/development isolation.

### Release notes

- Reckonsolve v0.3 remains a local-first, offline-capable, single-user source release.
- The CLI is run through the `uv`-managed source environment. This release does not add a separately frozen CLI executable, installer integration, signing, public binaries, live inter-process refresh, or a scripting-stability contract.
- Existing v0.2 schema-version-12 databases require no schema change and are shared directly by the matching GUI and CLI identity. Creating a verified backup before upgrading remains recommended.

## 0.2.0 - 2026-08-20

### Added

- Binary predictions with immutable probability revisions from 0% through 100%.
- Numeric predictions using exact signed fixed-precision central prediction intervals, a required median estimate, and confidence from 1% through 99%.
- Optional revision rationales, prediction metadata, date-only forecasting fields, and reusable tags.
- Journal entries with exact forecast-at-the-time context and transparent correction history.
- Open-only Forecast Reviews that retain the current Binary or Numeric forecast without fabricating a revision.
- Type-aware unified timelines plus Binary probability-history and Numeric interval-history charts.
- Open, Locked, Resolved, and Invalid lifecycle workflows with guarded deletion of untouched records.
- Needs Attention and Ready to Resolve classifications, a type-aware Dashboard, and a searchable Predictions browser.
- Binary Brier, calibration, and cumulative-performance analytics.
- Numeric containment calibration, median absolute error, interval width, and proper interval score analytics.
- Verified online SQLite backup and a documented twelve-file relational CSV export.
- Isolated development data, selected local Lucide icons, and a private frozen Windows smoke build.

### Changed

- Needs Attention uses the later of the latest eligible forecast revision or Open-state Forecast Review; Journal activity remains excluded.
- CSV export format version 2 preserves Binary and Numeric revisions, Resolutions, Forecast Reviews, Journal history, lifecycle records, and tag relationships.

### Release notes

- Reckonsolve remains a local-first, offline-capable, single-user Windows application.
- This is a source release. It does not provide a supported installer, signed public executable, update channel, or final application artwork.
- Existing v0.1-shaped databases migrate automatically through the complete v0.2 schema. Creating a verified backup before upgrading remains recommended.
