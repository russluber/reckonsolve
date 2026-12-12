# Reckonsolve product specification

Current published contract: v0.9.0 Journal-centered desktop; schema 21; search projection 3; relational CSV format 6. Source publication on 2026-11-27 and final integrated visual acceptance are recorded in the [release record](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27). Published v0.8.0 remains the historical schema-20/CSV-5 baseline.

This is the source of truth for product scope, terminology, invariants, and acceptance criteria. The current contract describes implemented behavior. Any explicitly labeled approved future requirements describe work at their stated status; they are not claims of implementation or permission to implement. Supporting guides explain the current product. Unpublished exploratory plans are maintained separately from this public contract. A conflict or unresolved product choice must be resolved explicitly before implementation.

Completed milestone plans and earlier contracts are preserved in the [historical specification](archive/product-spec-through-v0.8.md). Sections 33-36 keep their established numbers so existing contract references remain useful. Their release labels identify the origins of active requirements; Section 36 extends the Adaptive contract in Section 35. Retired-model promises in the archive do not grant runtime support.

## Current contract map

- [Shared product rules](#shared-product-rules): history, Journals, corrections, attention, deletion, interfaces, and recovery.
- [Retrieval and organization](#33-retrieval-and-organization-contract): search, tags, and source-aware navigation. See [Section 38.8](#388-compatibility-recovery-and-retained-interfaces) for Saved View retirement.
- [Desktop presentation](#34-desktop-presentation-contract): visual system, navigation, accessibility, and responsive behavior.
- [Adaptive forecasting](#35-adaptive-forecasting-contract): exact Deadlines, trajectory Binary, five-quantile Numeric, and compatibility.
- [One-Shot forecasting](#36-one-shot-prediction-contract): existing answers, external notes, documentary time, transcription corrections, and separate scoring.

**Current source applicability:** [Section 38](#38-journal-centered-redesign-approved-future-requirements) governs the published Journal-centered desktop, Saved View retirement, schema-21 provenance, CSV 6 and identity-scoped relocation under its explicit software authorizations. The four requested slice walkthroughs and later refinements retain their scoped evidence; final integrated visual acceptance and v0.9.0 source publication are complete. Its established heading/anchor retains the origin as approved future requirements. Sections 33–36 retain the historical v0.8.0 baseline and all protected shared/model/scoring rules; only the explicitly replaced interface, retirement and versioned storage/export provisions yield to Section 38. Completed work does not authorize additional software or publication.

## Proposed changes and authorization

Unpublished charters, exploratory designs, workshop decisions, and roadmaps belong in the optional, Git-ignored `notes/` folder, maintained as a separate private repository. They are absent from a fresh public clone and are not required to build, test, or use Reckonsolve. If that folder is available for an authorized design task, start with its `README.md`.

The current product contract remains authoritative during exploration. Proposals do not supersede implemented behavior, protected invariants, compatibility, or recovery guarantees. A proposed change to product scope or a protected rule requires explicit resolution before implementation.

Before implementing a software slice, deliberately publish its accepted future requirements and testable criteria here, clearly distinguish them from current behavior, and obtain explicit implementation authorization. Private design approval or a written handoff alone grants no permission to change software, commands, schemas, history, or runtime data. On implementation and acceptance, reconcile affected public guides and architecture, preserving dated evidence in the archive.

## Shared product rules

### Purpose and scope

Reckonsolve is a personal, local-first forecasting journal for one Windows user. It records Binary and Numeric probabilistic judgments, reasoning, honest changes of mind, answers, and calibration feedback. It works offline. It is a fresh successor to Predlog, not an extension of its CLI codebase.

> Let the user change their mind freely, but never let the application rewrite the fact that they used to think something else.

Supported creation modes are Adaptive and One-Shot. Adaptive remains the default. Their scoring and timing contracts are distinct; One-Shot is a mode within the existing Binary/Numeric types, not a third type or restoration of retired models.

Reasoning is first-class; required forecast inputs stay visually primary while prose remains optional. Forecast values never decay automatically. Staleness is a presentation/attention fact, not a probability change. Data ownership stays local; no account, hosted service, telemetry, or synchronization is required.

### Forecast history and atomic work

- Saved forecast statements, revisions, Reviews, Journal originals/corrections, Definition snapshots, terminal facts/corrections, and Postmortem completions are immutable.
- Creating a Prediction, its immutable contract/definition, first complete forecast, initial metadata/tags, and optional One-Shot answer is atomic.
- An Adaptive belief change appends a complete changed revision. Returning to a value used by an older non-current revision is valid. Submitting the current forecast unchanged creates no revision.
- One-Shot has exactly one original forecast. Correct transcription appends complete before/after snapshots; it does not create a new committed forecast or a fictitious updating interval.
- Type-specific values belong to the forecast statement, not merely a mutable current value on Prediction. Displayed current/effective facts are derived from canonical history.
- Numeric quantities use exact fixed base-ten precision at an immutable unit and value constraint. Every statement has exactly q05/q25/q50/q75/q95, ordered with ties allowed. No silent rounding, sorting, interpolation for scoring, or arbitrary quantile set is permitted.
- Opening, cancelling, invalid input, no-op correction, failed concurrency checks, or lock contention creates no partial history.
- Every write checks reviewed context and current eligibility inside its transaction. No silent overwrite, merge, or fabricated event time is allowed.

### Metadata and Definition history

Question and Resolution Criteria define the proposition. Clarification or correction requires explicit confirmation and one immutable before/after Definition snapshot, saved atomically with metadata. Cancel/no-op appends nothing. A material target, source, policy, threshold, or convention change calls for Invalid/new-Prediction guidance rather than relabeling old forecasts.

Background, tags, and Adaptive Expected Resolution are ordinary editable metadata, not fully audited field histories. Numeric unit, precision, and value constraint, mode/model/scoring identity, and Adaptive exact Deadline cannot be edited. One-Shot does not offer Expected Resolution or a new Resolution Criteria input; existing stored criteria and planning metadata are preserved without merging or deleting text.

Detail keeps Definition history collapsed by default. Optional values must be visibly unset when unset; enabling a draft control may seed a convenient value without claiming it is already stored.

### Journals and Forecast Reviews

A Journal records reasoning/evidence without changing forecast or freshness. It captures the transaction-current type-appropriate forecast anchor. New Journals are allowed only while nonterminal: Adaptive Open/Locked or One-Shot Waiting for answer.

Body corrections append immutable text versions and remain available after Resolution/Invalidation. They preserve the original timestamp, anchor, and Timeline position; no new forecast or backdated reasoning is created. Detail shows the effective body once, marks edited entries, and reveals original/superseded versions through collapsed Edit history. Search can navigate to a matched earlier version. Individual Journal deletion is unavailable.

A Forecast Review is Adaptive-only deliberate reconsideration retaining the current forecast. It records an immutable anchor, timestamp, and optional note; it creates no revision, chart marker, or scored observation. Multiple genuine Reviews are allowed while Open and before the Deadline. They carry the reviewed revision and metadata context and reject stale saves. Numeric wording refers to the current forecast/distribution, not a retired single interval.

### Terminal facts, corrections, and reflection

Resolution and Invalidation are one-way decisions. Neither reopens forecasting or permits new Journals/Reviews. Terminal originals and recorded-at times remain immutable; corrections append history and determine effective displayed facts. Outcome/value/effective-time corrections follow the model-specific contracts below. Invalid reason corrections change only text, not state or the original decision time.

Resolution notes are factual provenance; Postmortem is reflection. Each Prediction has one effective displayed Postmortem with transparent prior versions. It is optional at Resolution and can be added, corrected, or cleared later through audited terminal text correction. Clearing never deletes history.

Needs Postmortem includes only Resolved records with blank effective reflection and no explicit Skip completion. Skip appends an immutable completion fact, leaves score/state unchanged, and permits later reflection. A skipped entry does not return to the queue merely because reflection is blank. No reminder, penalty, or required explanation is added.

<a id="attention-and-dashboard"></a>

### Journal and attention

Journal is the desktop home. Its quick views are All, Unresolved and Needs Postmortem. Opening a row reaches the matching Prediction Detail. The CLI retains separate attention classifications. These do not change lifecycle state or Journal view membership.

For nonterminal Adaptive records, Needs Attention uses the later eligible revision or Review and a configurable stale threshold, default 14 complete 24-hour periods. Journal/metadata/correction activity does not reset it. Freshness uses elapsed canonical UTC time, not display dates.

Ready to Resolve applies only to nonterminal Adaptive records when the computer's local calendar date is later than the optional Expected Resolution date. Expected Resolution is inclusive date-only planning metadata. Locking uses the exact immutable Deadline independently. One-Shot has no updating staleness or Expected Resolution-based attention. The desktop labels an unanswered One-Shot **Answer Pending** and the CLI uses **Waiting for answer**.

### Delete versus Invalid

Prefer Invalid once meaningful history exists. Delete is a confirmed, transactional exception for an untouched Open creation mistake. Eligibility is rechecked at commit: only the initial forecast exists; metadata is unchanged; no Journal, Review, Definition change, or other meaningful correction/terminal history exists. Initial rationale, metadata, and tags entered atomically do not alone disqualify the record. An expired Adaptive Deadline does.

Locked, revised, edited, journaled, reviewed, Resolved, Invalid, or corrected history is not normally deletable. Guarded deletion removes the eligible parent and its children atomically without orphan rows. No live database purge/reset or bulk deletion is implicitly authorized by a plan or a documentation change.

### Desktop and CLI

Desktop and CLI are thin presentations over shared application operations and canonical SQLite. Stable `reckonsolve` and `reckonsolve-cli`/`rsc` share the stable identity; `reckonsolve-dev` and `reckonsolve-cli-dev`/`rscd` share a separate development identity. Neither copies, falls back, or synchronizes between them.

The CLI supports `list`, `show`, `search`, `settings attention-days`, `create binary` and `create numeric` (optionally with `--one-shot`), `revise`, `journal`, `review`, `resolve`, `invalidate`, `delete`, `backup`, and `export-csv`. Help, version output and rejection of retired Saved View commands all occur before opening a database. IDs are stable integers. Read commands are side-effect free, with deterministic output and explicit failure instead of false empty results.

Interactive Prediction commands show current context, preserve model validation, and confirm terminal/deletion decisions. Ctrl+C/end of input cancels unfinished work. Rationale/Journal/Review prompts are single-line; desktop text can be multiline. Human-readable output is usable without ANSI color; user text is never interpreted as commands or markup. Expected failures exit nonzero.

Metadata edits, Journal/terminal/transcription corrections, later Postmortem/Skip, tag-library maintenance, search repair and journal relocation are desktop operations. CLI `show` exposes original and effective Prediction history. No JSON output, bulk mutation, arbitrary normal-user database selector, or stable scripting API is promised.

Simultaneous reads and sequential writes use independent connections. Bounded lock handling and stale-context failures preserve history without overwrite or indefinite retry. A GUI change appears on the next CLI invocation; a CLI change appears on normal GUI navigation/refresh/restart. No watcher or push synchronization is added.

### Recovery, settings, and technical boundaries

SQLite backup is the complete recovery artifact, verified before atomic destination replacement. It preserves supported canonical history, database settings, tags and derived search state. The verified pre-upgrade recovery copy retains any Saved View configurations retired during the schema-21 upgrade. Search may be deterministically rebuilt from canonical text on supported recovery. A successful backup alone advances last-successful-backup metadata.

CSV format 6 provides relational history and a data dictionary for analysis. It includes the One-Shot originals, effective facts and correction snapshots with explicit `source_action` provenance. CSV cannot restore a journal. Failed export/backup preserves the previous destination. Saved Views, settings, presentation preferences, scores, CDF points, and search-index rows are excluded from CSV.

Desktop Settings provides appearance and date preferences, journal location and relocation, backup, export, tag management, search repair and keyboard guidance. Only the CLI configures the attention threshold through `settings attention-days --set N`. The fixed bootstrap folders are `%LOCALAPPDATA%\Reckonsolve` for stable and `%LOCALAPPDATA%\Reckonsolve Dev` for development. Each holds the original default database until a reviewed move. Identity-scoped `presentation.ini` stays in the bootstrap folder and is excluded from backup/export.

Use Python managed by uv, PySide6, standard-library SQLite, explicit transactions, pure domain/analytics rules, and lightweight immutable migration history. Do not introduce an ORM, migration/chart/theme framework, hosted service, web frontend, cloud database, or production dependency without a separately justified scope decision. Tests and private builds use only disposable paths.

Later features require explicit scope authorization: multi-user/social/cloud/mobile clients, structured evidence/attachments/Collections/graphs, notifications, automatic probability changes, extra forecast types or quantiles, numeric trajectory scoring, raw cross-question WIS pooling, conversion/importers, public installers/signing/update systems, and infrastructure for hypothetical scale.

## 33. Retrieval and organization contract

Search, filters, Saved Views, and tag maintenance remain local and canonical-history preserving. The following requirements originated in v0.5; Section 36 extends them with One-Shot provenance and mode filtering.

The release promise is:

> Recall the words you remember, find the right Prediction quickly, understand why it matched, and never mistake superseded text for the current record.

### 33.1 Included scope and governing invariants

v0.5 includes:

- local full-text search across the user-authored Prediction corpus defined in Section 33.2;
- explainable relevance ranking, source-labeled snippets, one grouped result per Prediction, and contextual navigation from a match to Prediction Detail;
- safe all-word, any-word, phrase, prefix, literal-substring, and spelling-suggestion behavior without exposing raw search-engine syntax;
- an explicit opt-in for superseded historical text while current and effective text remains the default;
- richer archive filtering, multiple-tag matching, deterministic sorting, and clear reset and empty states;
- dynamic Saved Views that retain a search-and-filter configuration without copying or freezing result membership;
- deliberate global tag rename, merge, and delete workflows with affected-record counts and transactional safeguards;
- read-only CLI search and Saved View execution through the same application query and canonical database as the matching GUI identity;
- a rebuildable local search index, migration, backup, restart, stable/development, cross-interface, and private-build hardening; and
- a repeatable relevance corpus and regression process that treats retrieval quality as release behavior rather than incidental SQL output.

The following invariants govern every v0.5 feature:

- SQLite remains the only canonical store. A search index is derived data and may never become the sole copy of any user text or relationship.
- Search, filtering, sorting, opening a result, and running a Saved View are read-only. They do not create history, change lifecycle, reset Needs Attention, advance metadata versions, or alter timestamps.
- Search results group matches by Prediction. Multiple matching fragments never make one Prediction appear to be several independent records.
- Relevance changes presentation order only. It never changes the canonical archive, timeline order, scoring-revision selection, or analytical population.
- Superseded text is excluded from normal search unless the user deliberately includes history, and every historical-only match is labeled as superseded.
- Structured status, forecast type, tag, date, and attention facts remain filters. They are not inferred from prose or persisted as search-engine truth.
- Binary and Numeric forecasts retain their completed type-specific creation, revision, lifecycle, resolution, scorecard, and analytics behavior.
- Saved Views are ordinary mutable organizational preferences, not forecast history, Collections, or snapshots of Prediction identifiers.
- Tag-library maintenance may change current tag metadata and associations but never edits a ForecastRevision, Journal version, Definition snapshot, Review, terminal fact, correction, score, or Postmortem completion.
- Every canonical write that changes searchable content and every corresponding search-index update commit atomically or roll back together.
- A missing, stale, incompatible, or damaged search index must produce an explicit repairable condition, never a false empty result set.
- All v0.5 behavior remains offline, single-user, and shared only between the paired stable or development GUI and CLI database identities.

### 33.2 Searchable corpus and historical semantics

Normal search covers the current or effective user-authored text of a Prediction plus every immutable text record that remains a genuine part of its forecasting history.

The default searchable corpus includes:

- current Question;
- current tag labels;
- current Background;
- current Resolution Criteria;
- every nonempty Binary or Numeric ForecastRevision rationale, including the initial rationale;
- every nonempty Forecast Review note;
- the effective body of every Journal entry after replaying any transparent corrections;
- effective Binary or Numeric Resolution notes;
- the effective Postmortem;
- the effective Invalidation reason; and
- every required explanation attached to a score-affecting Resolution correction.

Forecast rationales and Review notes are not superseded merely because a later forecast exists. Each remains an honest time-specific statement and stays in default search. A Journal entry contributes only its effective body by default, while its original timestamp, forecast anchor, and complete correction chain remain canonical. Resolution notes, Postmortem, and Invalidation reason likewise contribute only their latest effective values by default.

The **Include superseded history** option additionally searches:

- earlier Question and Resolution Criteria values preserved by Definition history;
- original and superseded Journal bodies;
- original and superseded Resolution-note and Postmortem values; and
- original and superseded Invalidation reasons.

Historical search does not invent history for fields that Reckonsolve never audited. Background, Expected Resolution, and tag associations therefore expose only their current values. Date values, probabilities, Numeric quantile values, outcomes, statuses, and Postmortem-completion facts are rendered or filtered as structured information rather than indexed as undifferentiated prose.

Each searchable fragment has a stable source classification and enough relational identity to locate its canonical owner. At minimum, result sources distinguish:

- Current Question;
- Tag;
- Background;
- Resolution Criteria;
- Forecast rationale with type and revision sequence;
- Forecast Review note;
- Journal entry;
- Resolution notes;
- Postmortem;
- Invalidation reason;
- outcome-correction explanation; and
- each corresponding superseded historical source when history is included.

Repeated snapshots or correction rows must not create visually duplicate matches for unchanged text. Search projection may deduplicate identical derived fragments, but it may not delete or coalesce the underlying canonical history.

### 33.3 Query and matching contract

The user enters ordinary text rather than SQLite FTS syntax. Reckonsolve owns query parsing, quoting, validation, and normalization, and arbitrary punctuation must never turn a normal search into a database syntax error.

Matching follows these rules:

- Surrounding whitespace is ignored. A blank query applies no text constraint and retains normal archive browsing.
- Matching is Unicode-aware and case-insensitive. Equivalent ordinary Latin characters with or without common diacritics should match.
- Unquoted words use **All words** by default. Every word must occur somewhere within the same Prediction, but different words may occur in different source fragments.
- A quoted phrase must occur contiguously within one source fragment.
- The final unquoted word may match the beginning of a longer indexed word so an in-progress query such as `calibr` can find `calibration`.
- The existing Unicode-aware current-Question substring behavior remains eligible. Moving to full-text search must not make a previously valid Question substring undiscoverable.
- Exact contiguous text, exact Question, phrase, whole-token, and prefix evidence may all contribute to ranking; matching never rewrites stored text.
- If an All-words query has no result, Reckonsolve does not silently broaden it. The empty state offers **Search for any word**, and the resulting mode is visibly identified.
- **Any word** requires at least one query word and may be selected deliberately even when All-words results exist.
- A corpus-derived spelling suggestion may appear after a zero-result or clearly weak query. It never silently replaces the typed query, must not require a network service or general dictionary download, and runs only after the user accepts or selects the suggestion.
- Names, acronyms, units, and uncommon domain terms are not presumed to be misspellings merely because they are rare.
- v0.5 performs no automatic synonym expansion, semantic paraphrase inference, stemming that changes a complete word's meaning, or personalization from earlier searches.

Text matching combines with every active structured filter using logical AND. Match mode affects only the relationship among query words. It does not weaken status, type, date, attention, or tag requirements.

### 33.4 Ranking, grouping, and result explanation

Search retrieves matching fragments, then groups them by Prediction before producing the archive read model. One Prediction contributes one result row regardless of the number of matching sources.

The default relevance policy gives the strongest preference to:

1. an exact or literal match in the current Question;
2. a whole-word or prefix match in the current Question;
3. a current tag match;
4. a match in current Background or Resolution Criteria;
5. a match in Forecast rationale, Forecast Review, or effective Journal text;
6. a match in effective terminal notes, Postmortem, Invalidation reason, or an outcome-correction explanation; and
7. a superseded historical match when history is included.

Within that policy, term coverage, phrase proximity, source quality, and full-text relevance determine the main order. Recency may break otherwise close ties but must not push an old exact Question below a newer vague prose match. Stable Prediction identity supplies the final deterministic tie-breaker.

The exact numeric weighting is an implementation detail tuned against the approved relevance corpus. Changing weights may not violate the source priority, historical labeling, exact-Question expectation, or release acceptance cases.

Each matching result shows:

- current Question;
- Binary or Numeric type;
- current derived lifecycle status;
- current type-appropriate forecast or effective terminal summary;
- current tags;
- the best matching source label;
- a short plain-text snippet with safely emphasized matching text; and
- an additional-match count when other fragments in the same Prediction also matched.

The explanation must make relevance inspectable without exposing raw scores. Examples include **Question match**, **Journal entry match**, **Forecast revision 3 rationale**, and **Historical Postmortem version - superseded**.

Opening a result loads current Prediction Detail through the normal application query. When the best source has a visible destination, Detail scrolls to and expands the corresponding current metadata section, timeline record, Definition history, terminal correction history, or Postmortem area and temporarily emphasizes the matched passage. A stale or removed derived search target triggers a current re-query or index repair rather than opening fabricated text.

### 33.5 Archive filters and sorting

v0.5 evolves the existing Predictions screen rather than adding a seventh primary Search screen. The archive retains its current status, forecast-type, and tag behavior and adds the following retrieval controls:

- zero or more tag selections;
- **All selected tags** or **Any selected tag**, with All as the default;
- an optional attention filter for Needs Attention, Ready to Resolve, or Needs Postmortem;
- an optional inclusive date range with one selected date meaning: Created, Forecast Deadline, Expected Resolution, or terminal decision date; and
- an explicit sort selector.

Status choices remain All, Open, Locked, Resolved, and Invalid. Forecast-type choices remain All types, Binary, and Numeric. One selected attention classification narrows to that derived population; it does not create a persisted status. An active date range excludes Predictions without the selected date value. Stored date-only fields retain their calendar semantics, while canonical created and original terminal-decision instants are compared by their displayed local calendar date using one time-zone view per query. A later terminal correction never moves a Prediction into a different terminal-date range.

Supported sort choices are:

- Relevance, available when text search is nonblank;
- Created newest or oldest;
- Question A-Z or Z-A;
- Forecast last considered newest or oldest, using the later eligible ForecastRevision or Forecast Review;
- Expected Resolution soonest or latest; and
- terminal decision newest or oldest.

Rows without the selected optional sort value follow rows that have one. All sorts have a stable Prediction-identity tie-breaker. Relevance is the default while a nonblank search is active; Created newest remains the default for ordinary browsing. Choosing another sort is deliberate and must not change match eligibility.

All filter families combine using logical AND except the internal Any-selected-tags mode. A visible **Clear search and filters** action returns to the default archive. Empty results distinguish a genuinely empty database, no current matches, no All-words matches with an available Any-word fallback, and an index/query failure. A failed refresh retains previously rendered results only with an explicit warning.

### 33.6 Saved Views

A **Saved View** is a named dynamic archive query. It stores a retrieval configuration, not a list or copy of matching Prediction identifiers. Opening it reruns the current application query against current canonical data, so membership may legitimately change as Predictions, dates, attention conditions, tags, or effective text change.

A Saved View may retain:

- search text;
- All-words or Any-word mode;
- Include superseded history;
- lifecycle status;
- forecast type;
- selected tags and their All/Any mode;
- attention classification;
- selected date meaning and optional inclusive endpoints; and
- sort choice.

Saved View names are required, normalized nonempty text with case-insensitive identity and retained display spelling. The Predictions screen supports **Save current view**, **Save as new**, rename, explicit update, and delete. Applying a Saved View replaces the current archive controls with its stored configuration. Subsequent control changes mark the view as modified but do not silently overwrite it; only **Update saved view** changes the stored preference.

Built-in default browsing is not a mutable Saved View. Saved Views have stable identifiers, ordinary update/delete semantics, and no immutable audit history. Deleting a Saved View deletes no Prediction or tag and needs no historically consequential confirmation.

Tag references use stable tag identity rather than copied display text. A tag rename therefore follows the Saved View automatically. A tag merge retargets and deduplicates references. Deleting a referenced tag explicitly warns that affected Saved Views will lose that tag condition before the single confirmed transaction proceeds.

Saved Views are part of recoverable local application state and therefore belong in SQLite backup. They are omitted from the analytical CSV bundle just as other interface preferences are omitted. They are not Collections: the user cannot manually add or remove one Prediction while preserving a fixed membership list.

### 33.7 Tag-library management

v0.5 adds a secondary **Manage Tags** workflow reachable from Predictions and, where practical, Settings. It is not a new primary screen. The library lists every retained tag with its current Prediction-association count and Saved View reference count and supports filtering the tag list by name.

The workflow permits:

- renaming a tag while retaining its stable identity and all associations;
- merging one or more source tags into one selected target tag; and
- deleting a tag and removing its current Prediction and Saved View associations.

Existing tag validation and case-insensitive identity remain authoritative. A display-only capitalization or spelling cleanup is a rename. Renaming to the case-insensitive identity of another tag does not merge silently; the interface directs the user to the explicit merge workflow.

A rename displays the current and proposed labels plus the number of affected Predictions before saving. One transaction retains the tag's stable identifier, changes its display and normalized identity, rebuilds the affected search documents, and advances the optimistic metadata context of associated Predictions. Stable Saved View references require no retargeting and display the new label after refresh.

A merge displays the source tags, target tag, number of affected Predictions, and number of affected Saved Views before confirmation. One transaction unions Prediction associations into the target, removes duplicate associations, retargets and deduplicates Saved View filters, removes the source tags, updates affected search documents, and advances the optimistic metadata context of affected Predictions. Forecast history, Journal history, freshness, lifecycle, and analytics remain unchanged.

Deletion likewise displays affected counts and requires confirmation. One transaction removes the tag's Prediction associations, removes its Saved View references, removes the retained tag row, updates affected search documents, and advances affected Prediction metadata contexts. The confirmation explicitly warns when a Saved View will become broader because its tag condition is being removed. Cancellation or any failure leaves every association and Saved View unchanged.

Because global rename, merge, or deletion changes visible Prediction metadata after creation, affected Predictions no longer qualify as untouched creation records for normal deletion. No Definition snapshot is appended because tags remain outside proposition-definition history. Stale metadata dialogs must reject saving rather than restoring pre-management tag state.

v0.5 adds no tag hierarchy, aliases, colors, automatic tagging, bulk Prediction deletion, or generic bulk metadata editor.

### 33.8 Search persistence, repair, and portability

The search engine uses SQLite FTS5 through Python's standard-library `sqlite3` binding. v0.5 adds no hosted search process, web service, ORM, external search server, embedding model, or production search dependency. Source development and the private frozen Windows build must both prove FTS5 availability before the release can close.

The first v0.5 migration advances the completed schema-version-13 database and creates a content-bearing derived full-text index with unindexed source metadata plus a projection-version marker. Each row represents one searchable fragment rather than one flattened Prediction. Canonical tables remain authoritative for every displayed value, filter, relationship, and historical record.

A data-layer projector deterministically derives the complete search-document set for one Prediction. Every existing or new application mutation that changes searchable text or current tag labels/associations rebuilds the affected Prediction's documents inside the same `BEGIN IMMEDIATE` transaction as the canonical change. Multi-Prediction tag operations rebuild every affected Prediction before committing. Independent GUI and CLI connections therefore observe a consistent old or new state rather than a partially refreshed index.

The query layer safely compiles user text, retrieves fragment candidates, evaluates Prediction-level term coverage, applies structured filters before final ranking, groups by Prediction, and returns presentation-neutral hits. Widgets and CLI renderers perform no SQL, ranking, or history replay.

The search index may be rebuilt in full from canonical state after migration, projection-version change, integrity failure, backup recovery, or an explicit repair action. Rebuilding it creates no product history and changes no canonical application timestamp. An index failure remains visible and offers repair; Reckonsolve must not reinterpret the failure as zero matches.

SQLite backup continues to copy the complete database, including Saved Views and the physical derived index. Recovery verifies canonical migration history and either verifies or deterministically rebuilds the index before reporting success. Current relational CSV export is format version 5: it reflects current tag rows and associations but excludes the derived index, Saved Views, query text, ranking data, and spelling vocabulary.

Stable and development identities retain separate databases and therefore separate indexes, tag libraries, and Saved Views. Tests and private smoke workflows use only explicit temporary paths.

### 33.9 Desktop and CLI boundaries

Desktop search lives in the Predictions screen so browsing, structured filters, Saved Views, result explanation, and contextual Detail navigation remain one coherent archive workflow. Search input is keyboard-first and may use a short debounce, but a pending query must not block ordinary navigation or display stale results as though they belong to the latest text.

v0.5 adds a read-only CLI search command through both paired identities:

```text
rsc search "QUERY" [filters]
rscd search "QUERY" [filters]
```

The long `reckonsolve-cli` and `reckonsolve-cli-dev` names expose the same command. CLI search supports the same All/Any word mode, history inclusion, status, forecast type, repeated tag filters with All/Any semantics, attention filter, date range, and deterministic sorts where they have a meaningful textual representation. It displays Prediction ID, Question, type, status, current forecast or terminal summary, best source label, snippet, and additional-match count. A suggestion is printed as a suggestion, never executed automatically.

The CLI can list Saved Views and execute one by exact case-insensitive name or stable identifier through the shared application query. Saved View creation, update, rename, and deletion and all tag-library mutations remain desktop-only in v0.5. Existing `list`, `show`, creation, active forecasting, lifecycle, backup, and export commands retain their prior contracts.

Search and Saved View execution are side-effect-free and do not require an interactive prompt. v0.5 adds no machine-readable output, shell query language, noninteractive mutation flag, background watcher, or live push refresh between already-open processes.

### 33.10 Search-quality and evaluation contract

Search is not accepted merely because FTS5 returns rows. Before UI weighting is finalized, the repository must contain a representative, synthetic, privacy-safe relevance corpus with named memory scenarios and expected inclusions, exclusions, and ranking positions.

The corpus and tests cover at least:

- exact current Questions;
- reordered words;
- words distributed across a Question and another fragment of the same Prediction;
- quoted phrases that must remain within one fragment;
- partial final words;
- case and common Latin-diacritic differences;
- punctuation, apostrophes, hyphens, percentages, and query characters meaningful to FTS syntax;
- one-edit spelling mistakes and deliberate acceptance or rejection of a suggestion;
- overlapping common terms that should not outrank a stronger Question match;
- identical text in multiple fragments without duplicate Prediction rows;
- effective Journal and terminal text after corrections;
- superseded-only text excluded by default and labeled when history is included;
- Binary and exact Numeric results;
- every structured filter, null date, tag mode, and deterministic sort boundary;
- immediate visibility after GUI and CLI writes, restart, and migration;
- independent connections, bounded lock failure, and atomic index rollback; and
- index corruption or incompatibility reported as repairable failure rather than empty search.

Every approved memory scenario must place its intended Prediction within the top three relevant results, and an unambiguous exact current-Question search must rank that Prediction first. Tests assert stable ordering only where the contract makes order meaningful; they do not freeze incidental floating-point relevance values.

The hardening milestone records search time and result completeness against a synthetic corpus substantially larger than expected ordinary personal use. The goal is perceptibly immediate first-page retrieval without introducing infrastructure for hypothetical web scale. A fixed cross-machine millisecond assertion is not a correctness criterion, but an observed regression that makes typing or opening results visibly sluggish blocks release until investigated.

Reckonsolve stores no hidden query history, click profile, or behavioral ranking telemetry. When real use exposes a poor retrieval case, a privacy-safe reproduction becomes a regression scenario before weights or matching rules change.

## 34. Desktop presentation contract

The native visual system, shared shell, metadata parity, responsive layouts, and accessibility requirements originated in v0.6. These remain the current implemented baseline; Section 36 incorporates the v0.8 creation and badge refinements. Proposed replacement interfaces and workflows follow the [change-authorization rules](#proposed-changes-and-authorization), preserving protected product rules; a proposal does not mark a replacement as implemented.

The governing objective is:

> Make the existing forecasting journal feel calm, deliberate, responsive, and internally consistent without changing what any saved forecasting fact means.

The interaction and visual discipline of Super Productivity is inspiration at the pattern level only. Reckonsolve does not copy that application's task-management structure, source code, artwork, branding, or feature density. The implementation remains native PySide6 and preserves Reckonsolve's identity as a personal forecasting journal.

### 34.1 Included in v0.6

v0.6 includes:

- a centralized, palette-aware desktop visual system for spacing, typography, surfaces, borders, radii, icons, control states, action roles, focus, and restrained motion;
- a reorganized application shell that distinguishes primary destinations, the New Prediction action, contextual Prediction Detail, and Settings;
- manually toggleable and remembered expanded and compact sidebar modes;
- contextual return navigation from Prediction Detail without making Detail a permanent primary destination;
- comfortable, consistent page headers, content panels, status indicators, action groups, rows, dialogs, empty states, and error states;
- clear primary, secondary, quiet, and destructive action hierarchy;
- nonblocking status notifications for routine acknowledgments, while retaining persistent messages and modal confirmation when the information requires attention or a decision;
- responsive layouts that remain usable at the supported minimum window size and under common Windows display scaling;
- safe restoration of window geometry, maximized state, and preferred sidebar mode as noncanonical presentation preferences;
- documented keyboard shortcuts, deliberate tab order, visible keyboard focus, accessible names, and no essential hover-only interaction;
- type-aware visual refinement across Dashboard, New Prediction, Prediction Detail, Predictions, Analytics, Settings, tag management, and existing dialogs;
- type-aware **Edit Details** parity for Binary and Numeric Predictions while keeping Numeric unit and decimal precision immutable; and
- migration-free backup, CLI, search, frozen-build, and release hardening proving that presentation changes leave canonical behavior untouched.

### 34.2 Product and visual principles

#### Existing behavior is the baseline

v0.6 restyles and reorganizes existing desktop behavior. It does not redefine Prediction eligibility, lifecycle, revision history, Journal anchoring, Review freshness, terminal correction, scoring, search matching, Saved View membership, tag identity, backup, or export semantics.

A visual refactor must not quietly create a new product rule. If a proposed layout would require a new domain state, workflow, database fact, or interpretation of history, that work is outside v0.6 unless the specification is revised again.

#### Calm, comfortable density

The desktop should resemble a thoughtful journal rather than a dense task manager, trading terminal, or enterprise dashboard. Ordinary controls have comfortable targets and breathing room. Increased polish must not reduce legibility merely to display more information at once.

Question and the current type-appropriate forecast remain the strongest elements in creation and Detail. Supporting metadata, timestamps, tags, historical annotations, and explanatory text use quieter presentation without becoming inaccessible.

#### Consistency over decoration

The visual system uses a small shared scale rather than screen-specific pixel choices. It defines semantic roles for:

- compact, ordinary, and section spacing;
- body, secondary, label, section-title, page-title, and forecast-emphasis typography;
- base, raised, selected, input, warning, error, and destructive surfaces;
- subtle panel borders and corner radii;
- primary, secondary, quiet, and destructive controls;
- hover, selected, pressed, disabled, and keyboard-focus states; and
- short entrance or disclosure motion where it improves continuity.

Exact values are implementation details, but they must be centralized and tested in context rather than independently improvised in each widget.

#### System theme and native window behavior

Reckonsolve continues to follow the operating system's effective light/dark palette. v0.6 may add a centralized palette-relative Qt stylesheet and reusable presentation widgets, but it adds no theme framework, theme gallery, custom stylesheet editor, bundled font, or independent Light/Dark setting.

The native Windows title bar, window controls, resizing, taskbar behavior, and standard dialogs remain native. v0.6 does not adopt a custom-drawn title bar, glass background, wallpaper, or translucent application shell.

The current restrained green cue becomes Reckonsolve's single ordinary accent family. Separate contrast-safe light and dark values may be tuned during implementation. Status, warning, destructive, and analytical colors retain their semantic roles. No meaning may rely on green or any other color alone.

#### Content before chrome

Visual chrome must not compete with the forecast. Icons support labels rather than replace unfamiliar actions. Shadows remain minimal, borders remain subtle, and animation never delays navigation, saving, or error display.

### 34.3 Application-shell and navigation contract

The completed desktop still contains Dashboard, New Prediction, Prediction Detail, Predictions, Analytics, and Settings screens, but v0.6 changes how the shell presents them.

The expanded sidebar has this information hierarchy:

1. Reckonsolve identity and the compact/expanded toggle;
2. a visually distinct **New prediction** action;
3. the primary destinations **Dashboard**, **Predictions**, and **Analytics**;
4. flexible empty space; and
5. the utility destination **Settings** anchored at the bottom.

**New prediction** opens the existing creation screen but is styled and exposed as an action rather than as one peer among navigation destinations. It remains available by keyboard and retains the existing atomic creation behavior.

**Prediction Detail** is contextual and no longer appears as a permanent sidebar destination. Selecting a Prediction from Dashboard or Predictions, or successfully creating one, opens the same type-appropriate Detail host as before. Detail displays a clear return action. That action returns to the immediately preceding primary screen when one exists and otherwise returns to Predictions. Returning to Predictions preserves its current search text, filters, Saved View state, sort, loaded results, and scroll context when practical; it must not silently rerun a different query solely because Detail was opened.

The compact sidebar shows the same destinations and creation action using icons. Every compact item has an accessible name and a concise tooltip. Labels are either completely visible in expanded mode or deliberately hidden in compact mode; they must never be clipped into ambiguous fragments. Compact mode must retain clear active, hover, pressed, disabled, and keyboard-focus states.

The user may toggle the sidebar manually. The preferred mode is remembered separately for stable and development identities. Resizing the window must not overwrite that preference. The sidebar may enforce only the width required by its declared mode and may not squeeze the main content below its supported minimum.

Opening a contextual screen must not create a fake navigation destination or select an unrelated sidebar item. Exactly one primary destination may appear active at a time; New prediction has its own active-action treatment while its form is visible.

### 34.4 Shared visual language

#### Typography

Reckonsolve uses the native application font and respects operating-system text and display scaling. It adds no bundled typeface. A centralized relative type scale distinguishes:

- page titles;
- section titles;
- the current Binary probability or complete five-quantile Numeric forecast;
- ordinary body text;
- labels and compact row metadata; and
- secondary explanatory or historical text.

Manual per-widget point-size additions should be replaced when practical by shared semantic helpers. Long Questions and user-authored text wrap naturally and remain selectable where they are currently selectable. Styling must not truncate canonical user text in Detail or dialogs.

#### Surfaces and panels

The main canvas, sidebar, input areas, raised content panels, selected rows, and modal dialogs use a restrained surface hierarchy derived from the active palette. Reusable panels replace inconsistent native-looking boxes where doing so improves hierarchy. A panel is not added around every label merely for decoration.

Borders and separators must remain visible in both system modes without becoming the most prominent elements. Rounded corners are used consistently. Layout shadows, if any, are subtle and never the sole indication that two regions are separate.

#### Status and forecast emphasis

Binary probability or the complete Numeric forecast remains readable without opening another view. Lifecycle and forecast type may use compact badges or labels, but the words **Open**, **Locked**, **Resolved**, **Invalid**, **Binary**, and **Numeric** remain present. Attention classifications remain explicit text and are not reduced to color or an unexplained icon.

Tags remain text labels with their stored display spelling. v0.6 does not introduce tag colors or semantic color assignment.

#### Icons

The existing local Lucide assets remain the icon source. Icons continue to derive legible colors from the active Qt palette and retain visible text for unfamiliar or consequential actions. Icon-only controls are limited to conventional shell actions such as collapsing the sidebar or closing a dismissible notification, and they require tooltips and accessible names.

v0.6 does not copy Super Productivity icons, assets, or branding.

#### Motion

Motion is limited to short sidebar width changes, disclosure expansion, and nonblocking status-notification entrance or exit where supported cleanly. It must not animate data values, charts, row ordering, or lifecycle changes in a way that obscures the final state. When Qt or the platform indicates that widget animation should be reduced or disabled, Reckonsolve follows that preference. A motion failure must degrade to an immediate state change.

### 34.5 Controls and action hierarchy

Every existing action is assigned a shared presentation role:

- **Primary**: the intended next committed action in the current context, such as Create Prediction, Save Revision, or Resolve Prediction inside its deliberate dialog.
- **Secondary**: a normal alternative, such as Add Journal Entry, Keep current forecast, or Edit details.
- **Quiet**: navigation or maintenance that should remain available without competing with the main action, such as Clear filters, Refresh, Back, or a disclosure toggle.
- **Caution**: Mark Invalid and its confirmation use the shared orange tone.
- **Destructive**: Delete uses the shared red tone and requires explicit confirmation.

One dialog or action region should ordinarily contain no more than one visually primary committed action. A Cancel action remains plainly available and never receives destructive styling. Disabled state must be distinguishable from ordinary text and must retain an explanation through nearby text or a tooltip when the reason is not obvious.

Hover, mouse selection, keyboard focus, and activated state are distinct. Hover must never masquerade as selection, and merely entering Predictions must not automatically select its newest row. Essential actions cannot exist only on hover; any hover-revealed convenience must have an equivalent keyboard-accessible and persistently discoverable route.

Buttons retain concise visible labels where consequences matter. Existing confirmation text, optimistic-concurrency checks, and no-op validation remain authoritative regardless of visual role.

### 34.6 Page and workflow presentation

#### Shared page frame

Every primary or contextual screen receives a consistent page header with a page title, optional concise supporting text, and an action region when needed. Header, content, empty state, and persistent error placement remain stable as content changes. A zero-result, loading, or error state must not cause the search controls or other page header content to jump vertically.

Form-like and reading-focused content may use a comfortable maximum readable width. Archive results, filter controls, tables, and charts may use the available width. The choice follows content type rather than applying one fixed width to every screen.

#### Dashboard

Dashboard retains its implemented Open, Locked, Needs Attention, Ready to Resolve, and Needs Postmortem behavior. v0.6 may refine section headers, counts, empty states, rows, spacing, and navigation affordances, but it adds no Review Forecasts queue, scheduling rule, notification, or new attention classification.

Each row keeps Question, type-appropriate current forecast or terminal summary, lifecycle or attention labels, and last-considered or relevant date context readable. Empty sections remain explicit. Visual compactness must not conceal the fact that attention sections can overlap.

#### New Prediction

The creation screen keeps Question and the type-appropriate forecast inputs visually primary. Binary remains the default forecast type. Adaptive keeps optional details collapsed; One-Shot follows Section 36's visible Background/Rationale/Tags layout. Optional fields must not acquire new required-looking styling, and no decorative stepper may imply that creation has multiple mandatory stages.

The form gains consistent label alignment, field spacing, error placement, button roles, focus order, and responsive wrapping. Switching type, validation failure, cancellation, and successful atomic creation retain their existing behavior.

#### Prediction Detail

Detail begins with a compact identity region containing the complete Question, forecast type, lifecycle state, current Binary probability or complete Numeric 90%/50% intervals and median, and nonempty tags. The current forecast is visually stronger than supporting metadata. The contextual Back action is always reachable by mouse and keyboard.

Common lifecycle-eligible actions remain immediately visible and use the shared action hierarchy. Rare correction, invalidation, or deletion actions may be grouped in a clearly labeled secondary area or menu only if their wording, availability, keyboard access, confirmation, and discoverability remain intact. No action may be hidden solely to achieve a cleaner screenshot.

Metadata, terminal summary, scorecard, history chart, timeline, Definition history, correction history, and Journal edit history use consistent sections and disclosures. Existing rules about hiding or de-emphasizing empty optional content remain. Collapsing a visual section changes no product data.

Binary and Numeric Detail must share the same visual grammar while retaining type-appropriate values and operations. User-authored rationale, Journal, Review, terminal, Postmortem, and correction text remains plain, selectable, wrap-safe, and historically explicit.

**Edit Details** has the same lifecycle availability and safety contract for Binary and Numeric. Editable metadata is Question, Background, Resolution Criteria when applicable, tags, and Adaptive Expected Resolution. Adaptive Forecast Deadline is read-only; One-Shot has no Deadline or Expected Resolution editor. Numeric unit, precision, and value constraint stay immutable; quantiles and forecast rationale belong to forecast history rather than metadata edits.

Question and Resolution Criteria clarifications receive the proposition-meaning warning and append a complete immutable Definition snapshot. Ordinary Background, Expected Resolution, and tag edits do not fabricate Definition history. Cancellation and no-ops write nothing. Every save transactionally rechecks the reviewed metadata version so a stale dialog cannot overwrite a newer GUI or CLI change.

The metadata row, tag associations, metadata version, Definition snapshot when required, and derived search documents update atomically. Editing metadata creates no Numeric ForecastRevision, Journal entry, Review, terminal record, scoring observation, or freshness reset. Elapsed time may change the derived Open/Locked display; metadata editing never changes the immutable Forecast Deadline. The action remains desktop-only; v0.6 does not add CLI metadata editing.

#### Predictions and search

Predictions retains the complete v0.5 search, filter, sort, Saved View, tag-management, failure-retention, and matched-context navigation contract. v0.6 changes presentation only.

One result row continues to represent one Prediction. Question is primary; forecast or terminal summary and lifecycle remain immediately legible; type, tags, dates, best matching source, snippet, and additional matches use a consistent secondary hierarchy. Clicking an ordinary row body or pressing Enter on a keyboard-selected row opens it. Hover alone selects nothing and opening the screen starts with no selected Prediction.

Search, Words mode, history scope, status, type, tags, attention, date, sort, Saved View, and maintenance controls wrap into deliberate rows or disclosures as width decreases. Their logical values and combination order remain unchanged. Empty and failed-result states occupy the result region without moving the search and filter frame.

Search emphasis remains safe and source-explainable. A cosmetic refactor must not flatten historical labels, hide suggestions, replace retained-results warnings with an empty list, or change ranking.

#### Analytics

Analytics retains exactly the existing observation selection, filters, Binary/Numeric separation, unit boundaries, score calculations, sparse-data guidance, tables, and chart summaries. v0.6 may organize headlines, tables, charts, guidance, and retrospective feedback into consistent panels with improved responsive sizing.

Visual emphasis must not imply that a sparse or descriptive metric is statistically conclusive. Charts continue to expose nonvisual summaries, and color remains supplementary to labels, axes, marker shapes, or text.

#### Settings, tag management, and dialogs

Settings uses consistent sections for attention preferences and data management. The canonical database path, backup time, destination, and export results remain selectable and persistent where the user may need to inspect or copy them.

Tag management retains current previews, counts, confirmations, stable identity rules, and transactional behavior. Modal and secondary windows receive consistent spacing, action placement, focus, error regions, and safe minimum sizing.

Dialogs must remain usable at the supported window and display scales. Expected validation appears within the relevant dialog without destroying entered text. The default focused button must not make a destructive or terminal action easy to confirm accidentally.

### 34.7 Feedback and nonblocking status notifications

v0.6 distinguishes acknowledgment, retained information, failure, and decision:

- A routine successful action that is immediately visible in refreshed content may show a short nonblocking status notification, for example **Forecast revised to 65%**, **Journal entry added**, or **Saved View renamed**.
- Information the user may need to copy or revisit, including a backup or export destination, remains in a persistent inline status region rather than disappearing automatically.
- An expected or unexpected failure remains visible until the user retries, dismisses it deliberately where safe, or leaves the affected context. A failure must never auto-dismiss into apparent success.
- An action requiring a decision, including permanent deletion, Resolution, Invalidation, score-affecting correction, tag merge, or tag deletion, retains an explicit modal confirmation before the write.

Routine notifications appear in a stable application-level overlay or reserved shell region that does not reflow the active page. They are plain text, announced through Qt accessibility support, and dismiss automatically after a short readable interval unless the pointer or keyboard is interacting with them. Repeated identical acknowledgments may be coalesced; notifications must not accumulate into a permanent log or obscure a required dialog.

Closing or missing a routine notification loses no unique information: the committed result must remain visible in the refreshed canonical view or recoverable from existing history. v0.6 adds no Windows notification-center integration, background alert, reminder, sound, or telemetry.

### 34.8 Responsiveness and presentation preferences

The supported desktop minimum remains a usable window approximately equivalent to the existing 760 by 520 logical-pixel minimum. At that size and at ordinary larger desktop sizes:

- sidebar labels are fully visible or deliberately compact, never partially clipped;
- the main page has a usable content region;
- control groups wrap or scroll rather than overlap;
- primary committed actions remain reachable;
- long Questions and metadata wrap without horizontal page scrolling;
- charts retain their documented nonvisual alternative when visual space is constrained; and
- empty, loading, success, warning, and error states do not unexpectedly relocate page controls.

The implementation must also be exercised at common Windows scaling factors, including 100%, 150%, and 200%, using Qt's logical sizing and font metrics rather than assuming one physical pixel density.

Reckonsolve remembers the user's preferred sidebar mode, last safe normal window geometry, and maximized state using Qt's platform-local presentation settings or an equivalently isolated presentation store. It does not restore a minimized state. On startup it restores geometry only when a meaningful portion intersects an available screen; otherwise it uses the tested default size and placement. Removing a monitor, changing scale, or corrupting presentation settings must not make the application inaccessible.

These values are disposable interface preferences, not forecasting records. They are separated by stable and development application identity, omitted from SQLite backup and CSV export, never indexed or searched, and never accessed by the CLI. Clearing them restores safe defaults without affecting a Prediction or any canonical history.

v0.6 does not persist transient notifications, open dialogs, hover state, keyboard focus, temporary form input, current scroll position across process restart, or a new history of visited screens. Existing Saved Views remain the only persisted archive-query configurations.

### 34.9 Keyboard and accessibility contract

The desktop adds these default global shortcuts where they do not conflict with active text editing or a modal dialog:

- **Ctrl+N** opens New Prediction and focuses Question;
- **Ctrl+F** opens Predictions and focuses Search;
- **Ctrl+1** opens Dashboard;
- **Ctrl+2** opens Predictions;
- **Ctrl+3** opens Analytics;
- **Ctrl+,** opens Settings;
- **Ctrl+B** toggles expanded and compact sidebar modes; and
- **Alt+Left** returns from contextual Prediction Detail to its source screen.

Existing dialog and multiline-text conventions, including Ctrl+Enter where already specified, remain unchanged unless a milestone explicitly verifies an equivalent safe mapping. Global navigation shortcuts must not submit, resolve, invalidate, delete, correct, or otherwise mutate a Prediction.

Shortcuts are discoverable through tooltips, accessible descriptions, or a compact reference in Settings or README; v0.6 does not add a command palette or configurable shortcut editor.

All interactive controls have meaningful accessible names. Logical focus order follows visual reading order. Focus is visibly distinguishable in both system modes. Enter and Space activate conventional controls, Escape cancels or closes only where safe, and returning from a dialog restores focus to a sensible initiating control when practical.

No essential information or action depends exclusively on hover, color, animation, a chart, or an icon. Status labels, analytical summaries, and historical relationships remain available as text.

### 34.10 Technical and data boundaries

Presentation changes do not add canonical fields or alter stored forecasts, lifecycle, scoring, or search semantics. The current schema is 20; schema changes belong to authorized domain/persistence work, not visual preferences.

The visual system belongs in a small centralized UI boundary rather than scattered widget-local styles. Reusable page headers, panels, action roles, badges, status regions, and palette helpers may be introduced where they remove real repetition. Domain, analytics, application, and data-access modules must not import the visual layer.

Qt palette roles, font metrics, style hints, layouts, and local Lucide resources remain authoritative inputs. v0.6 adds no production dependency, web renderer, Material framework, QML rewrite, second GUI toolkit, external theme package, or copied Super Productivity component.

Presentation preference storage is opened and tested independently of the canonical SQLite data path. Failure to read or write a presentation preference falls back to safe defaults and must not prevent database startup or a forecasting operation. Automated tests isolate presentation settings just as they isolate databases and must never read or modify the user's real settings.

Stable and development CLI commands share current product operations. Visual preferences and metadata editing introduce no CLI command, option, prompt, or persistence rule. Simultaneous reads and sequential GUI/CLI writes retain their existing contract; a CLI-side tag or other metadata-context change must still cause an already-open Numeric Edit Details dialog to fail safely as stale.

Backup remains complete SQLite recovery; CSV remains analytical format 5. Neither artifact contains window geometry, sidebar mode, transient messages, or other presentation state.

## 35. Adaptive forecasting contract

v0.7 introduces exact forecasting commitments and supports Binary trajectory
and five-quantile Numeric Predictions. The original staged plan preserved legacy
workflows; the user-approved 2026-09-20 amendment retires those workflows before
release, without rewriting or deleting their records. It incorporates the
following accepted design inputs:

- [Question selection](guides/forecasting-guide.md#before-saving) and [Adaptive Deadline guidance](guides/forecasting-guide.md#choose-an-adaptive-deadline);
- [Binary scoring](maintainer/design/binary-scoring.md); and
- [Numeric scoring](maintainer/design/numeric-scoring.md).

Those maintained documents explain the current scoring rules, examples, and
mathematical derivations. Release-specific design proposals are preserved in
[the archive](archive/README.md#forecasting-design-history). This section is the
repository's governing implementation contract. If later wording in a supporting document appears to conflict with
this section, surface the conflict and revise this specification deliberately
rather than choosing silently.

The release promise is:

> Make only forecasts that measure judgment rather than self-control, commit
> each new forecast to an exact immutable forecasting window, score the whole
> standing Binary probability path, and represent every new Numeric belief as
> one fixed five-quantile distribution.

Shared requirements above govern behavior not changed by this contract. Section 35.3 supersedes historical legacy-support and coexistence promises. Adaptive requires exact immutable Deadlines, trajectory Binary scoring, and fixed five-quantile Numeric forecasts. Section 36 supplies the explicit One-Shot exception. Completed M46-M55 plans remain in the archived specification.

### 35.1 Included scope and governing invariants

v0.7 includes:

- durable, local guidance on [which questions belong in Reckonsolve](#352-admissible-questions-and-intervention-policies);
- durable forecast-model and scoring-contract identities that do not depend
  on application version or optimistic-concurrency metadata;
- one mandatory, exact, timezone-aware, immutable Forecast Deadline for every
  newly created Binary or Numeric Prediction;
- separate effective-resolution and recorded-at instants for every new-model
  Resolution, including append-only correction of effective resolution time;
- duration-weighted Binary Trajectory Brier with neutral truncation after
  early resolution;
- Binary Initial Brier, Final Brier, hold-initial counterfactual, Updating
  Gain, and Active Forecast Fraction diagnostics;
- a new Numeric model consisting of the 5th, 25th, 50th, 75th, and 95th
  percentiles, presented as a 90% interval, median, and 50% interval;
- exact five-quantile WIS, individual score decomposition, and
  initial-versus-final WIS diagnostics;
- continuous-style and whole-number Numeric value constraints with
  discrete-aware calibration;
- an implied central CDF that distinguishes elicited quantiles from
  interpolation and invents no outer-tail shape;
- explicit retirement of legacy Binary and interval-v1 Numeric workflows,
  preserving supported v0.7 data and refusing legacy-containing databases safely;
- matching GUI and CLI workflows over the same canonical database; and
- migration, search, backup, relational CSV export, recovery, and private
  frozen-build hardening for the new records.

The following invariants govern the release:

- A ForecastRevision remains immutable regardless of model.
- Forecast-model identity and scoring-contract identity are immutable
  Prediction-level facts and are not inferred from the running package
  version.
- `metadata_version` remains only an optimistic-concurrency token; it never
  doubles as model or scoring identity.
- New creation offers only the new v0.7 model for the selected Binary or
  Numeric forecast type. It does not expose a legacy/new model selector.
- Existing v0.7 Predictions retain their models, facts, history, and scores.
  Legacy records retain their original meaning in their original database but
  are not supported by the post-M54B application; refusal never implies deletion.
- No migration invents an exact deadline, effective resolution time,
  probability trajectory, quantile, or WIS for a legacy record.
- New Binary and Numeric Predictions share a forecasting lifecycle but retain
  deliberately different scoring rules.
- Every eligible Resolved Prediction contributes at most one
  Prediction-level observation to its compatible aggregate.
- Invalid and unresolved Predictions remain excluded from scoring.
- Corrections recompute from immutable source facts; they never rewrite
  ForecastRevision history or the original recorded-at audit instant.
- All behavior remains offline, local-first, single-user, and shared between
  only the paired stable or development GUI and CLI identities.

### 35.2 Admissible questions and intervention policies

Reckonsolve trains calibrated observational judgment, not compliance with
goals, promises, habits, or commitments. A forecast may be personal because
its outcome matters to the user; it need not be about the user.

Before creating a Prediction, the user should check that it is personally
relevant or genuinely interesting, meaningfully uncertain, and objectively
resolvable. The user should also identify realistic post-forecast actions
that could materially affect the outcome and consider whether seeing the
forecast could turn it into a goal or change behavior enough to contaminate
the result.

Users can classify questions into three groups.

- **A - Observational**: little meaningful discretionary control remains
  after commitment.
- **B - Policy-conditioned**: substantial realistic influence remains, but a
  clear precommitted behavioral intervention policy can hold that influence
  fixed.
- **C - Inadmissible**: the question mainly measures future agency,
  self-control, compliance, or a manipulable result and does not belong in
  Reckonsolve.

This classification is guidance rather than a persisted product field.
v0.7 adds no A/B/C database column, scoring split, archive filter, or required
attestation. Desktop New Prediction omits the "Choosing a forecasting commitment"
expander following the v0.8 closeout review. The public forecasting guide covers
[checking a question](guides/forecasting-guide.md#before-saving) and
[choosing an Adaptive Deadline](guides/forecasting-guide.md#choose-an-adaptive-deadline).
Optional CLI guidance remains available.
Creation copy uses sentence case. The 2026-11-24 presentation refinement uses
**Deadline** with an accent-colored required-field label, accessible required
description and tooltip, retaining the existing validation.
The unset shortcut prompt and explanatory Deadline footer are omitted; a chosen
date/time summary and validation messages remain available.

Prefer uncertain consequences after major discretionary choices have already
been made or frozen. Do not pretend a forecast is observational merely
because an unlikely theoretical intervention exists; judge practical,
realistically available control in the ordinary course of events.

For a policy-conditioned forecast:

- the policy is part of the forecast's meaning;
- it uses objective behavioral language, covers material channels of
  influence, and distinguishes allowed ordinary interaction;
- it must be realistic enough not to distort normal life;
- it is written as a clearly labeled subsection of Resolution Criteria;
- it is fixed once the initial forecast is committed; and
- a material breach makes the Prediction Invalid rather than scored with a
  post-hoc excuse.

v0.7 does not add a dedicated Intervention Policy field because the software
does not yet need separate programmatic semantics. Resolution Criteria
continues to hold the policy text. A material change to the target, policy,
source of truth, unit, measurement window, or scoring window is not a normal
metadata correction. Resolve under the original contract when possible;
otherwise mark the original Invalid and create a new Prediction.

Real-world welfare takes precedence over preserving a score. The user should
intervene when life requires it and invalidate the forecast if that
intervention breaks the committed policy. Such invalidation protects the
learning record and is not a forecasting failure.

Personal forecasting guidance may evolve independently of this specification.
Changes to that guidance do not alter the product contract. A later clarification must not
retroactively relabel, rescore, or condemn Predictions made under an earlier
accepted contract.

### 35.3 Durable model and cohort identity

Every Prediction has one immutable forecast-model identity and one immutable
scoring-contract identity. Exact stored names are an implementation detail.
The original staged implementation distinguished these four cohorts; only the
right-hand column remains supported after M54B:

| Forecast type | Legacy cohort | New v0.7 cohort |
|---|---|---|
| Binary | one final captured probability with ordinary Brier | standing probability trajectory with Trajectory Brier |
| Numeric | `interval-v1`: lower, median, upper, chosen confidence | `quantiles-5-v2`: q05, q25, q50, q75, q95 with WIS |

The earlier M46–M54 implementation identified and preserved legacy records rather
than reinterpreting them. That remains the historical description of those
milestones, not a requirement to retain legacy editors or scoring in the release.

The supported contract after M54B is:

- `create binary` creates only the Binary trajectory model;
- `create numeric` creates only `quantiles-5-v2`;
- there is no normal conversion command or model selector;
- all reads, writes, anchors, scoring, and rendering dispatch from stored
  model identity rather than guessed table population.

#### Approved legacy-retirement policy (2026-09-20)

The user confirmed that legacy records were disposable tests rather than a real
forecasting archive. The product will begin genuine use with the v0.7 models.
Maintaining old-model workflows is therefore outside the revised release scope.

- **Retire behavior, not history:** remove legacy editors, lifecycle/revision
  dispatch, individual scorecards, aggregate sections, CLI paths, and their
  runtime-only helpers. Do not merely hide legacy cards while keeping a second
  supported forecasting system underneath.
- **Preserve v0.7 data:** a supported upgrade must retain every v0.7 Prediction,
  model/scoring identity, exact Deadline, revision, Journal and correction,
  Review, definition change, effective/recorded terminal fact, Postmortem record,
  tag relationship, and Saved View. Rebuilt derived state must reproduce the
  same retrieval and scoring results. Retirement does not reset either identity.
- **Refuse mixed and legacy databases:** if even one legacy Prediction exists,
  reject the whole database before migration, search repair, or normal writes.
  This applies to Open, Locked, Resolved, and Invalid records, and to GUI and CLI.
  Do not hide unsupported rows and operate on the remaining subset. A new-model
  database containing an unknown or mismatched identity is also refused.
- **Explain refusal clearly:** identify the unsupported model/database and explain
  that no conversion or deletion occurred. An old database or SQLite backup
  containing legacy records will not open in the new application. Keep the
  original artifact usable with a compatible earlier version; do not overwrite it
  or promise that a v0.7 analytical export can restore it.
- **No implicit cleanup permission:** this contract authorizes no purge, reset,
  automatic conversion, timestamp inference, or bulk deletion. Cleaning disposable
  test data is a separate explicitly approved operation with identified targets,
  backup/recovery guidance, and preservation of any v0.7 records the user keeps.
  Until then a mixed database may legitimately prevent launching the new build.
- **Separate history from shared infrastructure:** retain tables, revision anchors,
  Brier-loss math, correction relationships, and migration machinery still needed
  by the supported models. A table's age or name alone does not make it obsolete.
  Any schema cleanup must be versioned, transactional, and preserve supported data;
  never modify an already-applied migration in place. Keeping necessary historical
  migration SQL is not a promise of legacy application support.

Fresh databases and valid pre-retirement v0.7-only databases are supported inputs.
M54B must inventory and test the supported upgrade paths, including supported schema-18 v0.7-only databases and their schema-20 upgrades. Older backups are classified by their stored
schema and model contracts, not their filename, identity folder, or package-version
label. Unsupported schemas and malformed/missing identities produce a clear,
non-mutating compatibility error rather than guessed models or a fresh replacement.
Never strand valid v0.7 history as a convenience for simplifying the schema; surface
any such migration obstacle before implementation proceeds.

### 35.4 Shared exact forecasting-window and resolution-time contract

For each new v0.7 Prediction, define:

- `t0` as the immutable system-generated commit instant of its sequence-one
  ForecastRevision;
- `T` as its Forecast Deadline;
- `R` as its effective resolution time; and
- `C = min(R, T)` as its scoring cutoff.

#### Forecast Deadline

`T` is:

- required during initial creation;
- one exact timezone-aware instant converted to canonical UTC for storage;
- strictly later than `t0`;
- committed atomically with the Prediction and first ForecastRevision;
- immutable after commitment; and
- the exclusive end of the forecasting window. Revisions and Reviews must commit strictly before `T`.

Forecasting is allowed on the half-open interval `[t0, T)`. At exactly `T`,
an otherwise nonterminal Prediction is Locked. Resolution and Invalidation
remain available after locking, and Journals retain their existing Locked
behavior.

The creation UI must make Forecast Deadline prominent, explain that it cannot
be edited later, and distinguish it from Expected Resolution. It should
discourage deadlines chosen merely to match the modal expected outcome,
unnecessarily short cutoffs, distant safety buffers, and choices optimized
for a desired score. Input may use local date, time, and zone-aware platform
controls, but the committed value must resolve to one unambiguous instant.

M54C replaces the desktop required-field checkbox with an initially unset
deadline picker shared by both forecast types. Explicit shortcuts are **End of
today**, **End of tomorrow**, **7 days**, and **30 days**, plus **Custom…**.
Shortcuts use the local calendar date at the time of the click, adding 0, 1, 7,
or 30 calendar days and choosing 23:59:00. They are conveniences, not recommended
forecasting horizons. The selected exact date/time is always shown and editable;
opening the screen alone chooses nothing. Custom opens editable date/time fields
with today's 23:59 as a visible starting choice. Seconds are zero.

Local entry uses the system time zone's rules for the chosen date, including
future daylight-saving changes, and displays the resulting zone and UTC offset.
An optional **Use another UTC offset** control retains explicit-offset entry.
A nonexistent local time is rejected without shifting it; a repeated local time
requires a deliberate choice between its two offsets. Invalid or expired input
remains visible for correction, and the existing transaction still enforces
`T > t0`. Switching forecast type retains the draft deadline; successful creation
resets it to unset. Expected Resolution remains independent. This change adds
no schema, CLI prompt, persisted preference, or scoring behavior.

For the new cohorts, Edit Details displays Forecast Deadline as immutable
context and offers no addition, change, or removal action. The retired date-only
legacy editor is not part of the post-M54B application.

#### Expected Resolution

Expected Resolution remains optional, editable, date-only planning metadata.
It predicts when the answer may become knowable and retains the existing
Ready to Resolve behavior. It never changes `T`, `R`, lifecycle locking,
revision eligibility, a scoring denominator, or an analytical observation.

#### Revision timing

New-model ForecastRevision instants are system-generated and cannot be
backdated or forward-dated by the user. Each new revision must commit strictly
after its preceding revision and strictly before `T`. If the supplied system
clock does not produce a later canonical instant, the operation rejects the
save clearly rather than inventing elapsed time or rewriting a timestamp.
Forecast Reviews must commit before `T` but do not split a scoring interval.

#### Effective resolution and recorded-at

`R` is the earliest defensible exact instant at which the outcome became
fixed and ascertainable under the committed Resolution Criteria and source of
truth. The user enters or confirms this value during Resolution. When an
objective source supplies an exact time, that source time should be used.

`recorded_at` is the immutable system-generated instant when the Resolution
was entered into Reckonsolve. It remains the audit and terminal-ordering fact.
`R` must not be later than `recorded_at`. Delayed data entry never changes
scoring because scoring uses `R`, not `recorded_at`.

A revision committed before the Resolution was recorded but at or after `C`
remains visible immutable history and is excluded from scoring. The
application does not delete it or pretend it never stood before Reckonsolve
learned the effective facts.

If `R <= t0`, the Prediction may retain an honest Resolution record but is not
a meaningful scored forecast. It produces no Trajectory Brier, WIS, or
calibration observation, and the UI explains why rather than substituting the
initial revision or a zero-duration score.

### 35.5 Binary standing forecasts and Trajectory Brier

For a Binary outcome `y` in `{0, 1}` and probability `p` on the zero-to-one
scale, ordinary Brier loss remains:

```text
B(p, y) = (p - y)^2
```

For one eligible Binary trajectory Prediction, consider only revisions with
commit instants strictly before `C`. Each probability stands from its commit
instant until the next scoring-relevant revision or `C`. Journals, Journal
corrections, Forecast Reviews and notes, metadata clarifications, terminal
text, and Postmortem activity do not split or weight this path.

Let the actual standing segments have exact elapsed durations `d_i` and Brier
losses `B_i`. Define neutral truncation duration:

```text
d_N = T - R, when R < T
d_N = 0,     when R >= T
```

Then the primary Binary score is:

```text
Trajectory Brier =
    (sum(d_i * B_i) + d_N * 0.25)
    / (T - t0)
```

Lower is better, and the result remains between zero and one.

If `R < T`, actual forecast weighting stops at `R` and the remainder of the
predetermined window contributes neutral Brier loss `0.25`. This neutral
truncation:

- preserves the denominator chosen before the outcome;
- does not create a synthetic 50% ForecastRevision;
- does not state that the user believed 50%; and
- is Binary-specific.

If `R >= T`, standing probabilities score only through `T`. Waiting to record
or learn a late outcome adds no post-deadline time. If `R = T`, there is no
neutral interval. Exact elapsed durations use normalized instants and
sufficient precision for sub-day updates; the implementation must not
discretize the path into calendar days.

Every eligible Binary trajectory Prediction contributes one Trajectory Brier
to its aggregate regardless of whether its window lasted hours or months.
Time weighting occurs within a Prediction; longer Predictions do not receive
more aggregate weight.

### 35.6 Binary diagnostics, scorecards, and analytics

For each eligible Resolved Binary trajectory Prediction, the scorecard shows
Trajectory Brier as the primary score and may progressively disclose:

- **Initial Brier**: Brier loss of the sequence-one probability against the
  effective outcome;
- **Final Brier**: Brier loss of the latest revision strictly before `C`;
- **Hold-initial Trajectory Brier**: the counterfactual score obtained by
  retaining the initial probability through the active portion while using
  the same fixed deadline, effective time, neutral truncation, and
  denominator;
- **Updating Gain**: hold-initial Trajectory Brier minus actual Trajectory
  Brier, where positive means the recorded revision path mechanically helped,
  zero means no net effect, and negative means it mechanically hurt; and
- **Active Forecast Fraction**: `(C - t0) / (T - t0)`, shown as the portion
  of the planned window that contained actual forecasting.

Updating Gain is a mechanical hindsight counterfactual, not proof that
updating caused skill. Active Forecast Fraction explains heavy neutral
truncation and never alters the score.

Binary Analytics separates:

- the new trajectory cohort, with count, equal-Prediction mean Trajectory
  Brier, distribution or time summaries, and clearly labeled diagnostics;
- final-probability calibration for eligible new-model Predictions, using one
  final probability strictly before `C` as a diagnostic rather than a
  trajectory score.

Legacy aggregate sections are removed by M54B. Ordinary Brier remains necessary
for the supported trajectory calculation and Initial/Final diagnostics; retiring
legacy forecasts does not retire that shared mathematics.

No headline silently averages legacy Brier and Trajectory Brier. No revision
is an independent aggregate observation. v0.7 adds no metric called
trajectory calibration, no time-weighted calibration construction, and no
Binary log score.

### 35.7 Five-quantile Numeric model

Every new Numeric Prediction forecasts one well-defined scalar random
variable in one required immutable unit. A combined target such as cost and
duration must be represented as two Predictions.

In addition to unit and the existing exact fixed decimal precision, the
Prediction records one immutable value constraint:

- **Decimal / continuous-style**; or
- **Whole-number**.

This is not a third forecast type. Both constraints use the same five
quantiles and WIS. Whole-number mode requires every quantile and realized
value to be mathematically integral, permits repeated quantiles, and uses
discrete-aware calibration. v0.7 adds no probability-mass-function editor.

Each `quantiles-5-v2` ForecastRevision contains exactly:

- `q05`, the 5th percentile;
- `q25`, the 25th percentile;
- `q50`, the median or 50th percentile;
- `q75`, the 75th percentile;
- `q95`, the 95th percentile;
- an optional rationale;
- one immutable system-generated commit instant; and
- deterministic per-Prediction sequence.

The UI presents those values as:

```text
90% interval: q05 to q95
Median:       q50
50% interval: q25 to q75
```

There is no chosen confidence level. Every new Numeric revision always
expresses the same 90% interval, median, and 50% interval.

Required ordering is:

```text
q05 <= q25 <= q50 <= q75 <= q95
```

Equality is valid. Crossed quantiles are rejected and never silently sorted.
Negative, zero, positive, whole, and supported exact decimal values remain
valid subject to the Prediction's fixed precision and value constraint.
NaN, infinities, and textual sentinels are invalid.

One revision is a complete five-quantile statement. Changing any subset
appends all five current values atomically; a save identical to all five
current values creates no revision and directs deliberate unchanged
reconsideration to Forecast Review. Revision input is prepopulated and may be
edited in any order. Reckonsolve may suggest the outside-in sequence 90%
interval, median, then 50% interval, but it must not enforce a wizard or
cognitive ordering.

The Numeric Review action uses model-neutral wording such as **Keep current
forecast** or **Keep current distribution**, not **Keep this interval**.
Reviews and Journals preserve their existing history and freshness semantics
and never change quantiles or scoring.

Resolution Criteria should define the target, measurement start and end,
source of truth, unit conventions, inclusions and exclusions, aggregation or
rounding rules, exceptional cases, and any intervention policy when material.
Unit, precision, value constraint, Forecast Deadline, and material target
definition are scoring-critical and may not be redefined after commitment.

### 35.8 Numeric scoring selection and WIS

For an eligible Resolved `quantiles-5-v2` Prediction, the final scoring
revision is the latest valid five-quantile revision committed strictly before
`C = min(R, T)`.

If `R < T`, the last revision before effective resolution is final. If
`R >= T`, the last revision before the deadline is final. A revision at
exactly `C` is ineligible. Numeric scoring has no neutral truncation, no
post-resolution contribution, and no trajectory score in v0.7.

For interval `[L, U]`, realized value `y`, and tail probability `alpha`:

```text
IS_alpha(L, U; y) =
    (U - L)
    + (2 / alpha) * (L - y), when y < L
    + (2 / alpha) * (y - U), when y > U
```

Only the applicable miss term is added. Equality with an endpoint has zero
outside-distance penalty.

The canonical five-quantile Weighted Interval Score is:

```text
WIS =
    (0.5 * abs(y - q50)
     + 0.25 * IS_0.50(q25, q75; y)
     + 0.05 * IS_0.10(q05, q95; y))
    / 2.5
```

This is equivalent to the mean of the five corresponding quantile scores.
Scoring uses exact stored values, never rounded display text or interpolated
CDF points.

WIS is lower-is-better and retains the target's unit and scale. It is useful
for comparing revisions within one Prediction and interpreting one resolved
forecast, but it is not a universal personal skill score. v0.7 does not
average raw WIS, interval width, median error, or WIS improvement across
heterogeneous Numeric questions; matching unit labels alone do not guarantee
comparable scale or difficulty.

A resolved Numeric scorecard shows:

- actual value;
- primary WIS;
- median absolute error and signed median miss;
- 50% and 90% interval width;
- whether each interval was below, inside, or above the actual;
- miss direction and distance when outside;
- each interval score and weighted contribution; and
- correction-history presence when an effective scoring fact changed.

The scorecard may progressively disclose dispersion, underprediction, and
overprediction decomposition, but WIS remains the canonical summary.

Initial WIS uses sequence one. Final WIS uses the final scoring revision.
`Delta WIS = Initial WIS - Final WIS`, so positive means the final
distribution scored better, zero means equal, and negative means worse.
Across heterogeneous Predictions, only counts and fractions better/equal/
worse may be combined; raw Delta WIS magnitudes are not averaged. Do not call
this Numeric Updating Gain.

### 35.9 Numeric calibration and implied-distribution presentation

Global five-quantile Numeric analytics are calibration-first. Each eligible
Resolved `quantiles-5-v2` Prediction contributes exactly one observation
using its final scoring revision and latest effective actual value.

The view includes:

- sample size;
- calibration at nominal levels 5%, 25%, 50%, 75%, and 95%;
- 50% interval outcomes split into below, inside, and above;
- 90% interval outcomes split into below, inside, and above;
- median balance; and
- Wilson binomial uncertainty intervals or an equivalently explicit
  small-sample treatment for displayed proportions.

For Decimal / continuous-style targets, quantile calibration compares each
nominal level `tau` with the empirical frequency of `y <= q_tau` and shows
the perfect-calibration diagonal. It does not generate synthetic Numeric
10%-through-90% confidence bins.

For Whole-number targets, equality may carry real probability mass.
Calibration therefore reports both empirical `P(y < q_tau)` and
`P(y <= q_tau)` as a tie band around each nominal level. Interval and median
views preserve below/equal/inside/above information and do not label a
closed-interval coverage rate above nominal as automatically miscalibrated.

The current Numeric forecast has an implied central CDF derived only between
the five elicited anchors:

- distinct adjacent quantiles connect by piecewise-linear interpolation in
  cumulative-probability space;
- repeated adjacent quantiles render as a vertical probability jump without
  division by zero;
- elicited anchors are visually distinguishable from interpolated segments;
- approximately 5% below `q05` and 5% above `q95` may be described with
  discrete-aware wording where needed; and
- no normal, lognormal, exponential, minimum, maximum, full density, or other
  unsupported outer-tail shape is invented.

The CDF is presentation derived from the quantiles. Interpolation never
changes WIS, calibration, stored history, or export values. Every revision
and its five exact quantiles remains recoverable from the textual timeline,
so the chart is not the sole historical representation.

M54B removes legacy `interval-v1` containment bins and raw aggregate summaries.
They never enter five-quantile calibration or WIS feedback. Binary/Numeric
selection, tag and exact-unit filtering, and continuous-style/whole-number
separation retain their supported meanings.

### 35.10 Creation, Detail, lifecycle, and correction workflows

New Prediction retains the Binary/Numeric choice and calm v0.6 visual system,
but the minimum committed fields become:

- Binary: Question, whole-number probability from 0% through 100%, and exact
  Forecast Deadline;
- Numeric: Question, unit, precision, value constraint, q05, q25, q50, q75,
  q95, and exact Forecast Deadline.

Rationale, Background, Resolution Criteria, Expected Resolution, and tags
remain optional. For policy-conditioned forecasts, [Section 35.2](#352-admissible-questions-and-intervention-policies)
advises placing the policy in Resolution Criteria. The software does not force prose.
The Prediction, immutable model identities, deadline, optional details and
tags, and first complete revision commit atomically.

Binary and Numeric Detail must show:

- forecast type and model cohort;
- complete Question and lifecycle;
- exact immutable Forecast Deadline;
- optional Expected Resolution separately;
- current type-appropriate forecast;
- full causal timeline and Review/Journal distinctions;
- relevant history visualization;
- terminal effective and recorded times when Resolved; and
- type-appropriate scorecard or explicit unscored explanation.

Legacy editors, scorecards, and normal navigation are absent after M54B.
Compatibility errors must be calm, clear, and never suggest automatic conversion.

The shared active lifecycle is:

- **Open** before `T` and before a terminal decision: revisions, Reviews, and
  Journals are allowed.
- **Locked** at or after `T` while nonterminal: revisions and Reviews are
  rejected; Journals, Resolution, and Invalidation remain allowed.
- **Resolved**: no new forecast activity; effective outcome, `R`, and
  `recorded_at` are retained for scoring and audit.
- **Invalid**: preserved, unscored, and unavailable for forecast activity.

Needs Attention remains based on the later eligible Revision or Review.
Journal activity does not reset it. Ready to Resolve remains driven only by
optional Expected Resolution. Needs Postmortem remains a Resolved-only
completion queue. No v0.7 score changes these attention classifications.

For a new-model Resolution, the user supplies outcome or exact actual value,
effective resolution time, optional Resolution notes, and optional
Postmortem. Reckonsolve supplies recorded-at. Resolution is atomic and
one-way.

The existing append-only correction workflow is extended so one confirmed
new-model correction may change the effective outcome, Resolution notes,
Postmortem, and/or effective resolution time. A change to outcome, actual
value, or effective resolution time requires a nonempty explanation because
it may change scoring selection or score. Before/after effective-time facts,
changed-field flags, reason, and correction timestamp are preserved.
Recorded-at never changes.

For supported Resolutions, canonical scoring selection is derived from immutable revision timestamps,
immutable `T`, and latest effective `R`. An audited correction to `R` may
therefore change the final eligible revision without rewriting any revision
or original Resolution fact. Any cached revision identifier is derived and
must not override those canonical facts.

Question and Resolution Criteria retain Definition-history protection.
Clarifications that preserve meaning may be audited. A material target,
policy, source, or convention change follows Invalid/new-Prediction guidance.
For new models, the immutable Deadline is not part of an editable Definition
snapshot because no normal edit exists.

### 35.11 Archive, search, Saved Views, Dashboard, and CLI

Dashboard and Predictions remain one Binary/Numeric archive. Each row renders the
stored forecast type, model-appropriate current forecast or terminal summary,
lifecycle, tags, dates, and attention labels. A new Numeric row shows the
90% interval, median, and 50% interval without a confidence selector.
Desktop Dashboard, Predictions, and Prediction Detail show an exact immutable
Forecast Deadline as a readable local date and time, separate from the forecast
value. Detail keeps the offset-bearing instant available in a tooltip while the
canonical Deadline and CLI exact-time display remain unchanged.
Deadline date filtering projects an exact new-model deadline into the
query's one local-calendar view. No legacy rows are silently omitted: their
presence prevents opening the database under Section 35.3.

Search keeps the v0.5 lexical, explainable, grouped behavior. Five-quantile
values, score values, model identities, and timestamps remain structured
facts rather than undifferentiated indexed prose. New revision rationales,
Reviews, Journals, definitions, terminal text, and correction explanations
enter the same current/effective and superseded projection rules. Search
repair remains derived-only and cannot change model or scoring facts.

Saved Views remain dynamic query configurations. Tags retain their stable
identity and transactional rename/merge/delete behavior. v0.7 does not turn
model cohorts into Collections or persist result membership. Existing status,
forecast-type, tag, attention, date, and sort semantics remain unchanged
unless a later explicitly approved slice adds a model-cohort filter.

The existing CLI command family remains the companion interface:

- `create binary` requires probability and an exact Forecast Deadline;
- `create numeric` creates only the five-quantile model and prompts for unit,
  precision, value constraint, all five quantiles, and exact Forecast
  Deadline;
- `revise` dispatches to Binary trajectory or Numeric five-quantile from
  stored model identity;
- `review` uses current-forecast wording and retains no-change semantics;
- `resolve` collects a type-appropriate outcome plus effective resolution
  time and preserves automatic recorded-at;
- `show` displays model identity, exact deadlines, all five quantiles,
  effective and recorded resolution facts, correction history, and
  type-appropriate score information; and
- `list` and `search` display model-appropriate summaries for both supported types.

CLI prompts remain human-directed and line-oriented. The CLI reuses the same
application operations, validation, migrations, model dispatch, and SQLite
transactions as the GUI. It does not calculate scores, issue ad hoc SQL, or
create a synchronization system.

### 35.12 Persistence, migration, backup, and export

The implemented M46 migration followed schema version 15 and established the
shared prospective contract. Its historical requirements were:

- add durable forecast-model and scoring-contract identities;
- mark every existing Binary and Numeric Prediction with its exact legacy
  identity;
- add exact immutable deadline storage for new models without replacing or
  guessing legacy date-only values;
- add prospective effective-resolution storage and append-only correction
  support while retaining original recorded terminal instants;
- preserve every existing row and derived search document; and
- be idempotent, history-validated, foreign-key checked, and covered by a
  forced-failure rollback test.

The implemented Numeric persistence migration added a clean immutable five-quantile
revision representation rather than repurposing `numeric_forecast_revisions`.
The physical layout may use generic child rows keyed by allowed quantile
level, but the domain transaction must require exactly one value for each of
5, 25, 50, 75, and 95 and no others. Journal, Review, Resolution, correction,
search, and timeline relationships must anchor unambiguously to the
model-appropriate complete revision.

M54B supersedes the earlier legacy-upgrade promise with Section 35.3's support
boundary. Detect unsupported legacy records before mutating an existing database;
test supported v0.7-only upgrades and rollback separately from refusal cases.
Do not delete supported rows to make a database fit a simplified schema.

Canonical data includes model and scoring identity, exact deadline, every
immutable revision and quantile, effective and recorded Resolution facts,
and every correction. Trajectory Brier, WIS, calibration, CDF interpolation,
final scoring-revision selection, and model-appropriate display summaries
remain derived.

SQLite backup continues to copy and verify the entire current database. A
restored supported backup must preserve both supported models and deterministically
reproduce their scores and search projection. A backup containing retired models
is subject to the same non-mutating refusal as a live database.

The Adaptive relational layout originated in **format version 4**. Current format 5 retains it and adds the One-Shot files specified in Section 36.5.
It preserves every historical relationship applicable to v0.7 records, with enough
explicit files or columns to preserve:

- forecast-model and scoring-contract identity;
- exact new-model Forecast Deadlines;
- Numeric value constraint;
- complete five-quantile revision values and levels;
- effective and recorded resolution times;
- effective-time corrections and their explanations;
- revision sequence and immutable timestamps; and
- the Binary trajectory versus five-quantile Numeric model/scoring boundary.

Exact Numeric values remain scaled integers paired with precision or another
documented exact base-ten form. The version-four data dictionary explains
how to reconstruct each standing Binary segment, select the final Numeric
revision, distinguish the supported scoring contracts, and interpret nulls.
The format documents the retirement of legacy-only files or columns instead of
pretending to be a format-3-compatible export. CSV remains an
analytical export, not an import or restoration format. Saved Views,
application settings, presentation preferences, derived scores, CDF points,
and search-index rows remain excluded.

The implementation should record consequential ADRs for model-version
identity and prospective exact-time/scoring semantics. It must not introduce
an ORM, migration framework, external analytics library, charting library,
web service, or new production dependency without a separately demonstrated
need.

### 35.13 Implementation history

M46-M55, including M54A/M54B/M54C, are complete. Their plans and acceptance history are in the [archived specification](archive/product-spec-through-v0.8.md#3513-implementation-milestones). Historical legacy-preservation steps are not instructions to restore retired models.

### 35.14 v0.7 acceptance criteria

v0.7 is not complete unless all of the following are true:

1. All supported v0.7 workflows and existing records retain their meaning through
   retirement and release hardening. Legacy behavior is absent after M54B rather
   than silently remapped onto supported models.
2. Legacy-only and mixed databases, unknown/mismatched identities, and unsupported
   schemas fail clearly before normal mutation in both GUI and CLI. No legacy
   record is deleted, assigned invented values, converted, or silently omitted.
3. Every new Binary and Numeric Prediction has one exact immutable Deadline
   strictly after its initial revision and commits parent, model identity,
   deadline, optional details, and first revision atomically.
4. New-model revisions are system-timestamped, strictly ordered, and rejected
   at or after Deadline; Reviews are rejected at or after Deadline and never
   split scoring.
5. Expected Resolution remains optional editable planning metadata and has no
   effect on Deadline, effective time, locking, or scoring.
6. New-model Resolution retains distinct effective and recorded times and
   uses effective time for scoring cutoff.
7. A post-effective revision remains in history but never enters a segment or
   becomes the final scoring revision.
8. A score-affecting outcome or effective-time correction is append-only,
   explained, and deterministically recomputes from immutable source facts;
   recorded-at remains unchanged.
9. `R <= t0` produces an explicit unscored record rather than a fabricated
   zero-duration result.
10. Binary Trajectory Brier uses exact standing durations, the fixed
    denominator, 0.25 neutral truncation only for `R < T`, and no synthetic
    ForecastRevision.
11. Binary Initial Brier, Final Brier, hold-initial, Updating Gain, and Active
    Forecast Fraction match their defined formulas and remain diagnostics.
12. Each eligible Binary trajectory Prediction has equal aggregate weight;
    legacy and trajectory scores are never silently averaged.
13. Each Numeric v2 revision contains exactly q05, q25, q50, q75, and q95,
    preserves exact precision, permits equality, rejects crossing, and
    enforces its value constraint.
14. Numeric creation and revision expose the fixed five quantiles, not a chosen
    confidence or legacy-model selector. No normal GUI or CLI path operates a
    retired forecast model.
15. Numeric final-revision selection is strictly before `min(R, T)` and has
    no neutral truncation or trajectory component.
16. WIS, its two interval scores, median term, boundary behavior,
    decomposition, and five-quantile-score equivalence are correct from exact
    stored values.
17. Raw WIS and Delta WIS are not averaged across heterogeneous Predictions;
    cross-Prediction update feedback uses only better/equal/worse counts or
    fractions.
18. Continuous-style calibration uses exactly the five elicited levels;
    whole-number calibration preserves strict/inclusive ties; both show
    sample size and uncertainty.
19. The CDF distinguishes elicited anchors and interpolation, handles repeated
    quantiles as jumps, invents no outer-tail distribution, and never affects
    scoring.
20. GUI and CLI create, mutate, resolve, display, and search the same canonical
    Binary trajectory and five-quantile Numeric data through shared application
    operations.
21. Dashboard, Predictions, Saved Views, tags, attention, Definition history,
    Journal history, Reviews, Postmortems, and search retain their established
    semantics for both supported models.
22. Backup, the format-4 layout retained within current format 5, migration, search repair, restart, and the
    private frozen build preserve every supported historical fact and enforce
    the documented unsupported-database boundary.
23. Tests and smoke workflows use only explicit temporary databases and never
    read or write stable or development user data.
24. The complete v0.7 application remains offline, local-first, single-user,
    and proportionate to a personal forecasting journal.
25. Retirement never performs personal database cleanup implicitly. Backup/reset
    or selective removal of disposable tests remains a separate explicitly
    authorized operation; retained v0.7 records are not collateral deletion.

### 35.15 Explicitly outside v0.7

- Persisted A/B/C admissibility classification, a mandatory attestation, or
  automated judgment of whether a user's question or policy is admissible.
- A dedicated structured Intervention Policy field or automatic policy-breach
  detection.
- Conversion of a legacy Prediction to a new model, inferred legacy
  quantiles, reconstructed legacy trajectories, or silent mixed-cohort
  aggregates.
- Numeric trajectory scoring, Binary trajectory calibration, Binary log
  score, a universal cross-question Numeric score, or causal updating claims.
- More than the fixed five Numeric quantiles, arbitrary quantile grids,
  multiple distributions per revision, a discrete PMF editor, parametric
  distribution fitting, invented outer tails, or automatic unit conversion.
- Multiple-choice, date-distribution, conditional, relational, or any other
  new forecast type.
- A Forecast Review queue, review schedule, anti-anchoring session, concealed
  prior forecast, or required forecast-writing wizard.
- Collections, structured Sources/Evidence, attachments, prediction graphs,
  reminders, background monitoring, automatic probability changes, or
  recommendation feeds.
- Semantic/vector/web search, an external service, cloud sync, accounts,
  profiles, sharing, collaboration, or telemetry.
- CSV import, JSON or Markdown export, restoration from analytical export,
  machine-readable CLI mutation API, or bulk editing.
- A new GUI framework, ORM, external search or analytics server, unnecessary
  production dependency, or infrastructure for hypothetical scale.
- Logo creation, a normal Windows installer, code signing, automatic updates,
  public binary distribution, or other packaging expansion.

---

## 36. One-Shot Prediction contract

Implemented in v0.8.0 on schema 20, with format-5 export. Adaptive remains the default. Completed M56-M60 plans and release acceptance are preserved in the archive.

This is a **v0.8.0** feature rather than a v0.7.1 patch: it introduces new durable
scoring contracts, a versioned SQLite migration, creation and Detail workflows, GUI/CLI
operations, separate analytics, and a new relational export format. It adds a mode
within the existing Binary and Numeric Prediction types; it does not replace their v0.7
Adaptive workflows or add a third forecast type. The [One-Shot forecasting rules](guides/forecasting-guide.md#one-shot-forecasting-rules) supply user-facing guidance. This
section governs behavior if the guide or older sections appear to conflict.

### 36.1 Purpose, admission, and boundaries

A **One-Shot Prediction** is one final probabilistic judgment made before the user
checks an answer that already exists and can ordinarily be revealed soon by a specified
observation, measurement, or lookup. It may ask a Binary Yes/No question or forecast one
Numeric quantity. The user may work through drafts privately; only the final values they
settled on before checking are the One-Shot forecast. Examples include estimating a
tree's height before measuring it or assigning a probability that the tree exceeds a
stated height threshold before checking the measurement.

The answer's physical state may predate the forecast. For this mode, *reveal* means the
user first checked the previously unknown answer using the chosen source or method; it
does not mean the quantity first came into existence. This is a deliberately different
contract from Section 35's `R = earliest fixed and ascertainable` rule and `R <= t0`
exclusion. Those exact-time rules continue to govern Adaptive Predictions only.
One-Shot is for observational uncertainty, not goals, controllable results, general
future-event forecasts, or a way to avoid a Deadline on an ongoing question. “Soon” is
guidance, not a hard elapsed-time or scoring limit.

The source and measurement convention should be considered before looking. **Background**
is visible and optional, and encourages recording the context and checking method; the
application does not require boilerplate for a simple question. A material post-answer
change to the target, threshold, unit, measurement method, source of truth, or answer
convention does not become a transcription correction. Resolve against the original
meaning when possible; otherwise preserve the record as Invalid and create a new
Prediction. The [observational and non-intervention principles in Section 35.2](#352-admissible-questions-and-intervention-policies)
also apply to One-Shot.

### 36.2 Durable model, recorded history, and time

Each One-Shot Prediction has one immutable mode/model and scoring-contract identity,
separate from both Adaptive cohorts and the retired legacy identities. The Binary
forecast is one whole-number Yes probability from 0% through 100%. The Numeric forecast
uses the same exact fixed unit, precision, continuous-style or whole-number constraint,
and ordered q05/q25/q50/q75/q95 values as the supported v0.7 Numeric representation. It
has **no Forecast Deadline** and no ordinary revision or Forecast Review operation.
Draft changes before the user commits the original forecast are not revisions. The first
canonical forecast statement and all initial details are saved atomically.

Reckonsolve records its own immutable entry instant automatically. It must never present
a later transcription from a phone note as though Reckonsolve itself had recorded the
forecast before the answer. The form asks when the user finalized the forecast and when
they checked the answer; both reported times may be approximate or left blank. An
optional note may describe when the user started thinking. Preserve a reported date and
wall-clock minute as entered, visibly labeled as user-reported, rather than converting
it into a falsely exact UTC event instant. An explicit offset, if supplied, remains
documentary context. These times are not revision timestamps, eligibility cutoffs, score
inputs, or proof of an external commitment. Equal minute-level times are allowed; the
application never invents seconds to order them. The user is responsible for entering
only a forecast settled before they checked the answer; choosing One-Shot makes that
meaning clear without a mandatory evidence upload, precise clock time, or separate
attestation questionnaire.

The answer and its app-recorded entry instant remain distinct from the optionally
reported reveal time. A One-Shot entered after the answer is known may save its initial
forecast and answer in one transaction; a One-Shot entered before checking may save
without an answer and add it later. The first path does not create a fictitious in-app
forecasting interval or backdate the canonical entry instant. The second path uses the
app's actual entry time for its audit trail but does not gain Adaptive updating or
trajectory scoring. Neither path requires an exact elapsed duration, and the existence
or absence of reported times cannot alone make an otherwise valid One-Shot score or fail
to score.

The original forecast statement, original answer when present, original reported
metadata, and system entry instants remain recoverable. **Correct transcription** is
an append-only, timestamped before/after correction of a copied forecast value,
answer, or reported time. It changes the effective displayed fact and recomputes its
one-shot score. It never updates or deletes the original statement, creates a forecast
revision, or claims that the user made a new forecast before reveal. A correction note
is optional; the
before/after values, correction action, and app time are mandatory audit facts. Question
and previously saved Resolution Criteria clarifications retain protected Definition history; a material
target change follows the Invalid/new-Prediction rule. Corrections of optional prose
keep the existing transparent text-history discipline. Both entry and correction
transactions are atomic and reject stale context.

### 36.3 Creation, Detail, and lifecycle

New Prediction continues to open on the current Adaptive form. A prominent
**One-Shot** action opens a tailored screen using the existing Binary or Numeric input
controls. Required fields are Question and the type-appropriate forecast values, plus
unit, precision, and value constraint for Numeric. The answer is optional at creation.
Optional rationale, Background, tags, reported times, and other established supporting
metadata remain available without obscuring the forecast. Following the user's M57
interface review, Background, Rationale, and Tags are visible in that order within the
Forecast card, immediately after the forecast's reported-time controls and above Include
the answer now, with no More details expander. Background holds both context and the
checking method; no separate How I will check the answer / Resolution Criteria field is
offered for new One-Shots. It uses the existing Background metadata field and editing
rules, without duplicating its text into Resolution Criteria. The Question placeholder
is What did you predict? Background asks for context and how the answer will be checked,
while Rationale asks what led to the prediction. The [forecasting guide](guides/forecasting-guide.md#define-the-answer-before-looking)
advises choosing the source or measurement convention before looking. The form
placeholder omits this advice.
Expected Resolution is not offered in One-Shot creation or editing, including
the CLI; any value already stored is preserved as historical metadata.
Both creation modes use the same page background and card placement, with reciprocal
top-right One-Shot / Adaptive switches. Switching modes retains unsaved drafts.
The user-approved name **Adaptive** replaces With Deadline / Deadline-based in current
presentation. Adaptive forecasts allow revisions and Reviews until their permanent
Forecast Deadline. This is presentation terminology only: the immutable model/scoring
identities, Deadline rules, and stored `deadline` mode retain their meaning. CLI `list`
and `search` accept `--mode adaptive`; `--mode deadline` remains a compatible alias.
Adaptive New Prediction also supplies optional Background and Resolution Criteria
placeholders explaining context and how the question will be settled. These prompts are
placeholder text only and are never saved as user content.
Reported times use separate date and time controls: a calendar date picker defaults to
today when enabled, beside one segmented hh:mm AM/PM time field. Type hours, Tab,
minutes, Tab, then A or P; Shift+Tab goes backward and Up/Down adjusts the selected
section. Clicking a section permits replacing it. Valid one- or two-digit entries stay
in the section until Tab, so typing 7, Tab, 30, Tab, P produces 7:30 PM without skipping
minutes. An entry above the section's maximum is bounded and advances to the next
section (for example, hour 13 becomes 12 and selects minutes); the field never stores
an invalid hour/minute. The 12-hour format maps 12 AM to midnight and 12 PM to noon.
Time defaults to the current local minute when first enabled. An
Approximate time choice and optional explicit offset context remain available. Reported
times start unset until Record date and time is checked, and remain documentary wall
times, including during repeated or nonexistent local hours.
Date controls leave room for the complete displayed date, including the four-digit year.
Shared date/time and dropdown styling keeps the arrow inside the rounded field outline.
Any previously saved Resolution Criteria remains available in Detail and metadata
editing with its established protected Definition history; no existing text is deleted
or combined with Background. A form with an answer
shows no Brier, WIS, or score-driven suggestion before Save. Cancel and validation
failures create no partial forecast or answer. Successful creation with an answer goes
directly to Resolved Detail. Creation without an answer goes to **Waiting for answer**
Detail.

Waiting for answer is a One-Shot presentation of the existing nonterminal state, not a
new canonical lifecycle state. It offers **Add answer**, permits ordinary Journal and
metadata work under established safeguards, and allows Invalidate. It never offers
Revise, Forecast Review, a Deadline editor, or Needs Attention based on forecast
staleness. One-Shot does not use Expected Resolution or Ready to Resolve planning.
Once answered, it is Resolved and retains the
existing Postmortem, Skip Postmortem, terminal correction, and guarded
deletion/invalidation behavior where applicable. One-Shot Detail keeps Question,
forecast, tags, selectable notes, original/effective facts, correction and Definition
history, Journal history, terminal facts, scorecard, and reflection. Its language omits
probability history as an updating path, initial-versus-final comparisons, trajectory
timing, and “keep current forecast” actions.

The One-Shot Timeline uses the same Journal-card pattern as Adaptive Detail:
each entry appears once at its original recording position with its current corrected
text. An unchecked Edit history control reveals the original and earlier versions;
matched search results for superseded Journal text open that history and highlight the
matching version. Journal corrections remain append-only and do not create forecast
updates or separate top-level Journal events.

The one-shot correction action is available after Save, including after Resolution, so a
user can correct a copied value or measured answer. The current scorecard uses the
latest effective corrected forecast and answer, while Detail and CLI `show` keep the
original and every correction inspectable. A correction is an audited repair to the
transcription, not an unmarked edit to history or an opportunity to add a new
retrospective forecast.

### 36.4 Individual scores and separate analytics

Every eligible Resolved One-Shot contributes at most one observation. Binary uses
ordinary `Brier = (p - y)^2` for its one effective probability and Yes/No answer. It has
no standing durations, neutral truncation, Trajectory Brier, hold-initial
counterfactual, or Updating Gain. Numeric uses the existing exact five-quantile WIS
formula on its one effective distribution and actual value. It has no cutoff-based
revision selection, Numeric trajectory score, Initial/Final/Delta WIS, or updating
direction. Missing answers and Invalid Predictions have no score. User-reported times
and the later app-entry time never enter either score. No reported-time comparison
substitutes for the user's declaration that the forecast preceded checking the answer.

Analytics adds a **separate combined One-Shot view** regardless of whether the answer
was entered with the forecast or later. Its Binary section shows resolved count, mean
ordinary Brier, and the established probability calibration presentation. Its Numeric
section reuses the five elicited-level and 50%/90% interval calibration rules, with
continuous-style and whole-number results separate, count and uncertainty visible, and
exact-unit filtering retained. One-Shot Numeric WIS is a per-Prediction score, not a
cross-question mean; raw WIS is never pooled merely because unit labels match. One-Shot
and Adaptive records never share a score mean or calibration denominator.
Individual Detail and export distinguish app-recorded times from optional user-reported
times; no phone-versus-app aggregate split, source selector, or filter is required.
Analytics should briefly note that externally transcribed results rely on the user's
record and that selectively entering exercises can bias apparent calibration; this is
interpretation guidance, not a proof or attestation flow.

The Analytics **Prediction mode** selector defaults to **Adaptive** and offers
**One-Shot**. Forecast type and tag filters apply within the selected mode; choosing
Numeric enables the exact-unit filter. Binary bins remain 0–9%, 10–19%, through
90–100%, with count, mean forecast, observed Yes frequency, and a pointwise 95% Wilson
interval for that frequency. The interval describes observed frequency, not uncertainty
in mean Brier. Empty bins have no invented means or uncertainty bounds. Numeric tables
retain the established pointwise Wilson intervals, inclusive interval endpoints, and
strict/inclusive whole-number tie bands. Every chart has a text-table alternative.

### 36.5 Retrieval, interfaces, compatibility, and portability

Dashboard, Predictions, search, Saved Views, tags, and Detail include supported One-Shot
records rather than silently omitting them. Rows show Binary/Numeric type, One-Shot
mode, current effective forecast, Waiting for answer or terminal state, and relevant
attention labels without a fabricated Deadline. One-Shot Waiting for answer badges use
the shared yellow warning tone in Predictions (including search results) and Dashboard;
Needs Postmortem uses the blue informational tone, and Resolved retains its green
success tone. An explicit mode filter lets users find One-Shot or
Adaptive Predictions and may be saved dynamically; date filters do not
invent a Forecast Deadline for One-Shot. Search keeps grouped text provenance and
indexes effective text and transparent superseded corrections under existing repair
rules, not numeric values or scores as prose.

The CLI offers interactive One-Shot Binary and Numeric creation with an optional answer
in the same command, later `resolve`, and type-aware `list`, `search`, and `show`. The
CLI and desktop share application operations, canonical validation, atomic transactions,
and scoring. `revise` and `review` reject One-Shot clearly; Journal and ordinary
supported lifecycle commands remain model-aware. As with the existing desktop-only
terminal-correction workflow, desktop **Correct transcription** and CLI read-only
correction history are sufficient for v0.8; no new CLI correction or metadata command is
implied. Both launchers enforce the closed supported contract set before any migration
or derived repair.

Schema version **19** adds One-Shot model/scoring pairs, optional reported-time
facts, and append-only forecast/answer transcription corrections while preserving every
supported schema-18 row and all earlier canonical history. Do not reuse the retired
`binary-final-v1` identity or make old legacy archives loadable. Existing valid
v0.7-only archives must upgrade without changing their Deadline, revision, resolution,
score, tag, search, or Saved View meaning. Legacy-only, mixed-with-legacy, unknown, and
mismatched archives continue to fail without mutation. SQLite backup remains the
complete recovery artifact. Relational CSV advances to **format 5** to export One-Shot
identity, original/effective values, reported versus app times, correction chain, and
data dictionary; it remains analytical, not restorable. M60 replaces the earlier
format-4 refusal with complete format-5 export. The existing format-4 files retain their
column layouts. Three additional files provide `one_shot_original_facts.csv`,
`one_shot_effective_facts.csv`, and `one_shot_corrections.csv`. These retain the original
forecast and first answer, app-entry instants, optional wall-minute reports with
approximation and offset context, and every correction's complete before/after values,
sequence, note, and app timestamp. The effective snapshot is explicitly derived, not a
second scored observation. Shared forecast, resolution, Journal, Definition, tag, and
Postmortem files retain their original relationships. Empty archives still export all
headers. One consistent checked read produces each ZIP; failures preserve an existing
destination. The dictionary explains later-answer replay without treating an earlier
correction's blank answer as deletion of a later original answer.

The user-approved M58 amendment adds schema version **20** solely to retain an optional
`deadline` or `one_shot` mode in each dynamic Saved View. Existing views migrate with a
null mode, meaning All modes; their names, tags, other filters, and dynamic membership
remain unchanged. The migration is atomic and does not alter Prediction history,
scoring, or the existing export layout.

No mobile app, synchronization, note import, attachment system, proof of phone-note
authorship, web service, new forecast type, or new production dependency is part of this
contract. v0.7 release notes and historical Rulebook promises remain descriptions of
v0.7; this section prospectively adds the One-Shot exception without reconstructing an
older Prediction.

### 36.6 Implementation history

M56-M60 are complete and manually accepted where applicable. See the [milestone plans](archive/product-spec-through-v0.8.md#366-proposed-implementation-milestones), [release acceptance](archive/releases/v0.8-acceptance.md), and [validation evidence](archive/releases/v0.8-validation.md). New work requires separate authorization.

### 36.7 v0.8 acceptance criteria

1. Default New Prediction still creates the current Adaptive contract; the
   One-Shot action opens its tailored Binary/Numeric form and never stores a fabricated
   Deadline.
2. One-Shot forecast and optional answer save atomically; cancel, invalid input, lock
   contention, or stale context leaves no partial or rewritten history.
3. The app distinguishes its own entry time from optional user-reported forecast and
   reveal times. Approximate, missing, or equal-minute reported times do not gate or
   alter one-shot scoring.
4. A saved one-shot forecast has no ordinary revision or Review operation; Waiting for
   answer offers Add answer, and Resolved/Invalid behavior retains established
   historical safeguards.
5. Correcting a transcription preserves the original and every correction, changes the
   effective score deterministically, and cannot silently redefine the question.
6. Binary individual and aggregate scores use one ordinary Brier observation; Numeric
   individual score uses one exact five-quantile WIS and aggregate calibration never
   pools raw WIS. Neither mode enters Adaptive aggregates.
7. GUI and CLI create, answer, retrieve, and show the same one-shot record. Search,
   Saved Views, tags, Dashboard, Postmortems, backup, and format-5 CSV include it
   without data loss or unsupported-cohort omission.
8. Supported v0.7 history and scores survive schema-19/20 upgrade unchanged; retired or
   malformed archives remain safely refused. Tests and private-build review use only
   disposable databases.

### 36.8 Explicitly outside v0.8

- General deadline-free ongoing forecasting, multiple committed One-Shot revisions,
  Forecast Reviews, or time-weighted One-Shot scores.
- Verified external timestamping, evidence attachments, automatic import from phone
  notes, mobile or cloud clients, sync, and social sharing.
- Automatic policing of whether the user had seen the answer, mandatory proof, or
  mandatory measurement prose.
- Reinstating retired Binary-final or interval-v1 runtime models, converting them to
  One-Shot, or merging their aggregates with supported cohorts.
- Numeric trajectory scoring, pooled raw WIS, extra quantiles, additional forecast
  types, or a universal skill score.

---

## 37. Instruction to coding agents

Before implementing a milestone:

1. Read this specification fully.
2. Identify the milestone and affected invariants.
3. Inspect the existing code and tests.
4. Propose or implement the smallest coherent vertical change.
5. Add tests for historical integrity and domain behavior.
6. Verify the user-visible workflow end to end.
7. Report any product ambiguity instead of inventing a scope-expanding feature.

The guiding rule is:

> Let the user change their mind freely, but never let the application rewrite the fact
> that they used to think something else.

---

## 38. Journal-centered redesign: approved future requirements

**Status:** Published in v0.9.0 on 2026-11-27, with four bounded software slices and requested refinements implemented. Earlier requested slice walkthroughs, combined journeys and refinements retain scoped acceptance. Technical and representative native-screen evidence is recorded under Section 38.14. The user completed the final integrated visual review and approved v0.9.0 on 2026-11-27, then merged, tagged and published the source release. The historical v0.8.0 contract remains recognizable above. Only a separately authorized software slice may introduce further behavior; completed work grants no new software, schema, personal-data or release permission.

**Separately authorized work — updated 2026-11-13:** The user explicitly authorized the first slice in [Section 38.10](#3810-authorized-first-implementation-slice), New Prediction/Prediction Detail in [Section 38.11](#3811-authorized-second-implementation-slice), Performance/ordinary Settings in [Section 38.12](#3812-authorized-third-implementation-slice), journal relocation in [Section 38.13](#3813-authorized-fourth-implementation-slice-journal-relocation), final integration in [Section 38.14](#3814-authorized-final-integration-pass), and the feedback refinements in [Section 38.15](#3815-authorized-post-review-workspace-refinements). Software permission, native acceptance and release remain distinct. Protected personal-data and Git publication boundaries remain in force.

For this source desktop, the Journal-centered shell, filtering/rows, source-aware returns, creation completion, Detail writing/confirmation, comprehensive Performance, Settings results and manual appearance rules below deliberately replace the corresponding earlier desktop presentation/workflow requirements. The recovery-backed Saved View retirement and CLI-only threshold route are implemented compatibility/interface changes under Section 38.10. All other protected shared/Adaptive/One-Shot history, exactness, lifecycle, scoring, refusal and recovery requirements remain in force. Earlier interface requirements describe the published v0.8.0 baseline where the accepted implemented slices replace them. Preserve their unaffected protected rules; final integrated acceptance and publication remain separate.

### 38.1 Scope, visual target and protected baseline

Reckonsolve remains a single-user, local-first native Windows forecasting journal. Keep Python/uv, PySide6, standard-library SQLite, existing layers and local assets. The redesigned destinations are Journal, New Prediction, Prediction Detail, Performance and Settings. Illustrative examples do not select new field defaults or fixed native geometry. No web runtime, additional forecasting model, automated personal advice or production dependency is selected.

Preserve the four closed mode/type/model/scoring contracts, exact quantities and instants, immutable originals and audited corrections, transaction-time eligibility/stale checks, terminal finality and atomic success/failure. Adaptive Deadline stays immutable after initial commitment; metadata editing never changes it. Expected Resolution remains optional date-only planning metadata. One-Shot gains no Deadline, ordinary revision/Review, updating attention, trajectory or cutoff. Never pool mode denominators or raw Numeric WIS/Delta. SQLite backup remains complete recovery and CSV remains analytical only. The original published baseline is schema 20/search projection 3/CSV 5; the implemented schema 21/CSV 6 retirement/provenance extension is authorized in Section 38.10 and leaves earlier migrations unchanged.

### 38.2 Shared shell, appearance and navigation

| Visible page | + New | Performance | Settings gear | Appearance | Return behavior |
| --- | --- | --- | --- | --- | --- |
| Journal | Yes | Yes | Yes | Yes | Journal is home; omit redundant home self-navigation. |
| Prediction Detail | Yes | Yes | Yes | Yes | One Journal return restores its retrieval and useful browsing vicinity. |
| Performance | Yes | No self-action | Yes | Yes | Back returns to its originating Prediction or Journal. A separate Journal icon in the right-hand utilities always opens Journal. |
| New Prediction | No | No | No | Yes | Untouched cancellation returns to its origin; entered work uses the selected discard guard. Successful landings are specified below. |
| Settings | No | Yes | No self-action | Yes | Back returns to its recorded Journal/Detail/Performance source. Journal and Performance utility icons open those destinations directly. Completed tools stay for inspection until deliberate navigation. |

Use a compact persistent shared app bar, no persistent sidebar or peer destination tabs, and one clear Journal page heading. Keep ordinary actions blue across both palettes while preserving semantic status/caution/destructive/analytical roles. Preserve existing brand assets and verify their legibility at representative sizes in both appearances.

The quiet appearance action sits between Performance and Settings where those controls exist. It immediately selects the opposite effective light/dark appearance, with an action-specific icon/name/tooltip and ordinary keyboard access. It changes no page, draft, filter, disclosure, focus/selection or reading position. Settings offers Follow Windows / Light / Dark for the same identity-scoped persistent preference. Initially follow Windows; the shortcut chooses an explicit override, and selecting Follow Windows restores tracking. Apply without restarting the app. Keep native modal behavior; a modal does not make background toolbar actions reachable. Invalid/missing presentation preferences use safe defaults. If persistence fails, preserve forecasting work and explain that the current session's choice could not be remembered; do not claim a successful saved preference. CLI does not access appearance preferences.

Ctrl+N opens creation from Journal/Detail/Performance and preserves the current task when already on New; Ctrl+F reveals/focuses the existing Journal search only on Journal; Ctrl+, opens eligible Settings and is unavailable on New. Retire Ctrl+1/2/3, Ctrl+B and app Alt+Left navigation. Preserve native text editing, modal keys, visible focus, guarded exits and accessible names; add no global Back hotkey or appearance shortcut. Appearance is a display adjustment and does not invoke a discard guard.

Keep one current source per workspace rather than a general navigation stack. An ordinary Settings detour from Performance preserves Performance's independent origin, filters/disclosures and useful position. Guard an unfinished record-writing form before navigation changes the page; Keep editing retains it, explicit discard creates no history and never later resurrects it. Source targets must be freshly checked. A verified unavailable source Prediction permits the established Journal fallback with its preserved retrieval and an explanation. A transient failure does not prove deletion; archive-level compatibility refusal retains its blocking/error contract rather than opening an empty replacement. Invent no record, query or old writing task. No persistent draft manager or restart-restored navigation history is selected.

### 38.3 Journal retrieval, filters and ordering

Default to All, blank search, default All words, no advanced/history constraints and automatic Recently active. All includes every supported lifecycle/mode/type; Unresolved includes Open/Locked Adaptive and One-Shot Answer Pending; Needs postmortem includes Resolved with blank effective reflection and no explicit Skip. Answer Pending is the desktop One-Shot display label for the same nonterminal state, not a new canonical lifecycle; CLI wording remains Waiting for answer. Show the three quiet quick views without badges, persistent attention queues or catch-up prompts.

Search is immediately available with the visible placeholder Search predictions and a stable accessible name. Preserve the current full corpus/ranking/matching meanings; remembered Question words are the main cue, not the only searchable content. Search, quick views, Filters and Sort scroll with the page; the shared bar remains. Search narrows the chosen view and applied constraints. Switching view or Mode retains query and applied constraints, including valid zero-result combinations. Do not introduce hidden per-view settings or silently remove constraints to manufacture results.

Filters is one conventional modal draft: Mode/type, existing search-and-choose tags, optional inclusive date range, and less common All/Any words and superseded-history options. Sort stays beside Filters above the list. Each optional From/Through boundary has its own checkbox; unchecked values are ignored, both unchecked means no date constraint, and one checked boundary is open-ended. Preserve existing date meanings and absent-date exclusion; One-Shot has no invented Deadline/Expected Resolution. Apply commits one complete valid configuration and closes; incomplete/invalid/reversed dates retain all inputs and apply nothing. Cancel changes no page state. Clear filters inside the dialog clears only its advanced/search-option draft, retaining outside text/view/sort until Apply.

Only applied nondefault constraints appear as removable page chips. Tags have one chip each under explicit All selected tags / Any selected tag text. Removing one removes only that tag; removing the last removes the empty default group. Any word and Include superseded history have explicit removable applied chips. Clearing text retains other applied options. Reset View restores the complete Journal default above; there is no second page-level Clear filters action. A deliberate query/view/filter/chip/sort/reset change starts at the top; same-retrieval return/refresh preserves useful browsing vicinity while applying current membership/order.

Automatic sorting is Recently active for blank search and Relevance for active search. An applicable manual order persists across text/view changes until changed/reset. Clearing text discards manual Relevance; later search does not revive it. One grouped menu contains Automatic, Recently active, Created newest/oldest, Question A–Z/Z–A, Last considered newest/oldest, Expected Resolution soonest/latest, terminal decision newest/oldest, and Relevance when applicable. Preserve documented null/applicability semantics and deterministic ties; the event/tie requirements below complete that ordering contract.

Use live search only with measured responsiveness; the adopted explicit submission refinement below governs current text entry. Coalesce requests and permit only the latest current retrieval to apply. A different pending retrieval replaces prior rows/count with Updating results; no old row is actionable under new controls. Under Section 38.15, a same-request background/return check retains readable rows and unchanged widgets until freshly checked publication. Publish current rows and applicable full matching-Prediction count together. Show that count for text/advanced retrieval, not ordinary browsing, quick-view-only selection or manual sort alone. Count Predictions, not fragments or loaded rows. Successful zero results, first loading and definitive failure must be distinct. On failure retain controls and no false zero/stale listing; offer Try again for identified temporary reads, Repair search only for an identified rebuildable projection fault, and preserve archive-level refusals. An accepted narrow local spelling offer may change text after an eligible zero-result search; retain scope and omit the initial feature if meeting responsiveness requires substantial machinery. No silent correction, direct Any-word empty-state offer or redundant Search All action is selected.

Prefer practical continuous browsing with reliable anchors and bounded loading. Load more is an accepted fallback if seamless loading is costly. Do not make advanced virtualization a prerequisite. The separate lifecycle-status refinement and elapsed Last considered controls stay deferred; their old semantics are preserved history, not this build's queue. Existing CLI retrieval remains except explicitly reconciled changes.

### 38.4 Journal rows, recency and matched history

Use one continuously sorted vertical list with full wrapped Questions and no fixed-height or ellipsis cards. Each row opens Prediction Detail. Place the forecast directly below the Question, with no routine committed/saved caption. Numeric rows show five exact percentile/value groups in order with the forecast unit beside them. Place scoring eligibility, exclusions, and transcription qualifiers under the forecast where applicable. Group the actual outcome, status and dates, then place mode/type and tags in a separate metadata row. Keep source-labeled search excerpts below that metadata and keep the Current wording cue attached to its Question when a superseded version matches. Preserve signs, precision, ties and readable reflow. Use no interval drawings or ordinary rationale previews in Journal.

**Aligned line — selected 2026-11-26:** Within the outcome row, use the same text
size and vertically align padded status chips with adjacent facts on each wrapped
line. Emphasize the actual outcome/value, with quieter Actual/Outcome captions and
dates. Keep type/tag text smaller and subdued, retaining rounded chips and exact
selectable names. Preserve the existing fact order, date meanings and suppression
of redundant Last active dates.

Open/Locked Adaptive shows its committed forecast. Resolved Adaptive summarizes the scoring-eligible forecast strictly before the effective cutoff, with a quiet excluded-later-revision cue when needed; Binary's summary does not replace its trajectory score. When no forecast qualifies, show the actual and explicit Unscored / No eligible forecast, not an ineligible ordinary summary. Invalid shows Last forecast / Not scored. One-Shot uses effective corrected forecast/answer with an appropriate transcription-corrected cue and access to originals; changing only documentary time must not imply a repaired forecast.

Last active derives from committed substantive work: creation, changed Adaptive revision, deliberate Review, new Journal, first outcome/answer, initial Mark Invalid, and a Postmortem save filling a blank effective reflection, including after an audited clear. Exclude viewing/retrieval, automatic locking, metadata/Definition/Journal/terminal repairs, edits/clears of existing reflection, Skip and every Correct transcription repair. Documentary One-Shot times never backdate recency. Qualifying work and forecast freshness remain distinct. If one transaction contains several qualifying facts, it contributes its one real commit instant, without fabricated ordering; a correction timestamp alone is insufficient. The provenance/tie requirements below preserve these classifications.

Use absolute local dates including year. Adaptive Open/Locked adds actionable Forecast Deadline date/time without a persistent zone suffix; Resolved adds effective Outcome known date; Invalid adds original Invalidated date. One-Shot has only Last active. Suppress redundant Last active when its local date equals the contextual date. Exact instant/offset remains inspectable in Detail. Windows/system time governs routine display and one consistent local-date view per query; retain explicit-offset entry and DST repeat/gap handling, with no app-wide time-zone override.

During search, emphasize matching Question text safely without repeating it as a snippet. Put non-Question source-labeled excerpts after the ordinary row; keep the best match primary and additional matches behind N more matches. In the selected Question-plus-Journal split-word case, initially reveal the necessary supporting passage; do not expand every extra match by default. Superseded-only matches require applied history inclusion and explicit version labels, show the historical excerpt without a parallel current excerpt in the row, and reach that exact historical source/version in Detail. Ordinary revisions/Reviews retain their existing default corpus meaning.

If a previously current Journal passage changes after results load, verify the same record/entry still exists and open its current body at the original anchor with a brief changed-text explanation; do not fabricate highlighting or broaden history/query. Exact deliberate historical matches still open their exact version. Back refreshes the unchanged retrieval with current membership/order, even if the sole result disappears. Restore useful prior browsing vicinity rather than following a newly reordered record to the top; never create a temporary membership exception.

### 38.5 Focused creation and completion

Both Binary creation modes provide the same 10%, 20%, through 90% probability presets in ten-point steps. A preset populates the editable probability input without saving a record. Manual whole-percentage entry from 0% through 100% remains available; these are entry shortcuts, not recommended forecasts.

**Creation presentation — refined 2026-11-24:** A quiet horizontal rule separates
each creation page's heading/mode action from its form. Question begins the form
without a redundant Forecast heading. Both forms label Binary/Numeric selection
**Type**. Adaptive labels its required exact closing time **Deadline**, using the
blue accent with required status in tooltip/accessibility text and unchanged
validation. Omit the New One-Shot purpose subtitle; this supersedes its retention
in the earlier desktop-copy audit. Probability entry uses quiet side-by-side
minus/plus controls instead of native stacked/beveled arrows, retaining native
percentage input, keyboard adjustment, bounds and presets. Do not change mode/type
drafts, saving, confirmation or forecasting contracts.

Preserve the existing Adaptive/Binary defaults and four mode/type form capabilities in one dedicated creation workspace. Mode/type switches retain their entered work. Adaptive keeps its required Question/forecast/immutable exact Deadline, current presets/validation/Numeric preview and optional More details. One-Shot keeps visible Background/Rationale/Tags, optional reported times and optional included answer; no Deadline/Expected Resolution/criteria input, updating machinery or score preview is added. All five Numeric values remain exact and editable; preview only valid supported central interpolation, without fabricated tails or silent sorting/rounding.

Untouched cancellation returns to the originating workspace. Leaving entered creation work offers Keep editing or explicit discard; confirmed discard clears the whole creation task across retained forms/modes. Ordinary Adaptive and unanswered One-Shot saves return to the preserved Journal with quiet Prediction created, even outside its query, with no reveal link or All switch. An answered One-Shot save opens its answered Detail with the established Journal return. Successful atomic save clears the whole creation task; when the other mode contains entered work, use the selected pre-save explanation/confirmation. Cancel or failed save retains both forms and creates no partial history. Ctrl+N on New never creates another task. Creation close has the selected keep/discard protection; no persistent unfinished-task restoration is introduced.

Numeric validation preserves every input, brings the conflicting fields into view and explains the error near the forecast fields. Ties are valid; crossed values are not repaired. New may change appearance without losing work. Guarded creation cancellation and record-saving actions remain separate from pure appearance changes.

### 38.6 Prediction Detail and record-writing behavior

Keep the full Question and roomy persistent committed forecast/Deadline context while reading history. Adaptive Numeric uses a proportional horizontal interval with all five exact values, grouped ties, an all-equal collapsed mark and connector labels when distinct values crowd. Timing below the interval aligns legend/Forecast Deadline labels and last revised/last considered/deadline values; Binary follows the same timing rhythm. Do not mix draft or scored-earlier forecasts into a header labeled current committed. Numeric Timeline uses full 90% interval / median / 50% interval text; visualize the current committed distribution only, with the established central-CDF limits and text alternatives.

Open/Locked Overview uses about 60/40 Timeline/context; Resolved/Invalid reading uses 50/50 under Section 38.15. Change automatically to about 40/60 for revision and ordinary contextual writing. Mark Invalid preparation is the selected 60/40 exception. Keep independent pane scrolling and ongoing-task positions; no initial manual divider. Main headings are TIMELINE and OVERVIEW or ARCHIVAL CONTEXT, with Title Case subsections; contextual tabs suppress the duplicate inner Overview heading. Evaluate light bidirectional motion without delaying work and honor reduced motion. Keep true chronology, newest/oldest reading, full Revisions/rationale, expandable Journal previews/readable Reviews, a marker at the actual Current Committed Revision and its Current Revision jump action with the persistent Timeline reading controls. Fresh ordinary Detail visits reapply selected disclosure defaults, without per-Prediction expansion memory; exact historical reveal and ongoing-task state override that ordinary-entry presentation as required.

Revision keeps existing Binary elicitation and all five aligned Numeric Current committed / Draft revision values, outside-in 90% interval → median → 50% interval guidance with free editing, and rationale below. The header/graph/history remain committed-only. Temporary Overview / Revision · unsaved tabs retain the populated draft. Successful save updates the complete saved state and returns Overview; invalid/no-op/stale/locked failure retains inspection and creates no partial history. Deadline rejection uses the selected brief right-side notification near Commit plus a compact repeatable failure cue, not a permanent error section. In Locked Detail, the status and Deadline communicate closure. Revise/Review are hidden and eligible Journal and terminal actions remain available.

New Journal and Journal body correction use the shared right-hand form, preserving criteria/Timeline and original body anchor/position/history. New entries require a nonterminal Prediction; eligible transparent body corrections remain possible after terminal decisions. Replacing an unfinished revision with Journal writing is explicitly guarded. Edit Details uses one focused dialog; Question/criteria review and final confirmation stay inside that dialog, with ordinary metadata-only saves direct. Long criteria reading from Overview uses the selected wider read-only dialog. No editor may silently overwrite current-context changes or discard failed inputs.

Prepare Adaptive Resolution nonmodally with Timeline/criteria, then use a separate explicit terminal confirmation with actual outcome/value, effective time and truthful forecast context. Resolved leads with factual results/scorecard or an explicit unscored explanation; Numeric scored-forecast context initially collapses. Resolution-time Postmortem starts collapsed. Later reflection uses its selected writing context; written reflection is expanded in reading with history on request. Nonblank Postmortem-only addition/edit saves directly under the narrow future confirmation exception; clearing, Skip, mixed factual/score-affecting corrections and terminal decisions retain their safeguards. Skip sits quietly beside Write and changes membership without advancing activity.

One-Shot answered Detail leads with effective forecast/answer and pure Brier/WIS, discloses originals on request and retains exact historical navigation. Later reflection is inline below results; saved Journal entries have their own visible section and transparent body history. Waiting for answer leads with its saved forecast and one compact Add Answer dialog: a visible terminal consequence and one deliberate final save, without redundant second confirmation. Correct transcription is inside More and uses one focused editing/review dialog, preserving complete originals/snapshots, documentary facts and one scored observation. Invalid leads with recorded reason/Not scored and archive context; reason corrections stay distinct from the original decision date, and Binary historical chart is on request. Prepare Mark Invalid nonmodally at 60/40, confirm separately and return to Invalid Overview. Keep confirmed Delete only for revalidated untouched Open creation mistakes under the existing full eligibility rules; prefer Invalid once meaningful history exists, and add no bulk removal/reset. No reopening or generated personal advice is introduced.

### 38.7 Performance and ordinary Settings

Performance is one stable comprehensive hub, not a route-sensitive report. Pair Adaptive Binary/Numeric, then One-Shot Binary/Numeric, stacking when needed. Keep four separate populations and existing mathematics. One report-wide Tag control scopes all sections; each Numeric section owns its unit selection. Main Numeric results prioritize interval/median feedback; supporting plots/tables start collapsed. Preserve exact-unit, whole-number strict/inclusive ties, continuous-style calibration and uncertainty/text alternatives; never pool raw WIS/Delta because labels match. The expanded whole-number chart's tie connector is not an uncertainty interval.

During the app session preserve report tag/units/disclosures/useful position while refreshing committed results. A fresh app session starts at All tags, All units in both Numeric sections, the top and supporting detail collapsed. Reset View clears only report presentation to that baseline; its wording must not imply erasing performance history. Title/introduction scroll away while compact Tag / Reset View remains under the shared app bar. Keep selected existing zero-result scopes. A verified deleted selected tag falls back to All tags with explanation and other state retained; a successfully confirmed merge follows the known target and includes its prior members, deduplicated. A failed tag load proves neither deletion nor a merge. Treat unexpected unit disappearance as a verification/failure case; a failed load must not silently broaden report scope.

Sparse/zero eligible results show truthful section/report empty states, not zero scores or hidden cohorts. Isolated analytical failure belongs in its affected section with retry while other current results remain usable; whole-report failure is explicit, without stale or fabricated results. Archive-level refusal remains global/protected. Preserve the report's source through an ordinary Settings detour.

Settings centralizes complete backup, analytical CSV export, shared tag management, search repair, data-location facts, appearance and shortcut guidance. Keep latest results beside their respective tool during that visit, persistent/selectable failures and paths, and independent canonical last-successful-backup metadata. Leave temporary result messages when leaving Settings; do not add an operation-history log. Successful tools stay for inspection, preserving source-aware return. Tag rename/merge/delete remains explicit and transactional; removal of Saved View-specific dependencies follows the retirement transition, not ad hoc query deletion. The old review-threshold GUI control stays absent; its newly adopted CLI route is specified below. Folder selection means the adopted reviewed Move and restart of the existing full journal, subject to the recovery protocol below, not switching among arbitrary journals.

### 38.8 Compatibility, recovery and retained interfaces

Saved Views are retired from the source GUI, CLI listing/execution, tag-management dependencies and active persistence under Section 38.10. Do not replace them with another named-query feature. Before an older supported journal containing configurations is upgraded, validate its recognized migration/model/scoring contracts, preserve a verified complete SQLite recovery copy, explain the retirement and recovery location, and obtain confirmation before removing those configurations. Cancellation or protection/migration failure leaves the active configurations/schema unchanged. A completed protection copy may remain after cancellation. Preserve all Predictions, history, retained tags/Prediction associations and other settings; remove only feature-owned data/objects through a new ordered atomic migration. Never edit applied migrations or use CSV as recovery.

Preserve input backup artifacts unchanged. A restored supported older copy follows the same protection/confirmation policy. Retired-only or mixed-with-retired records, missing/unknown/mismatched identities and unsupported/malformed history retain refusal before archive mutation, repair or backup. With no Saved View configurations, no legacy-management task is required, while supported upgrade integrity, rollback and recovery guarantees remain. The pre-upgrade copy restores its earlier state through a compatible build; it cannot include later writes and does not promise a lossless downgrade or automatic merging. Keep older/current active writers excluded through the transition, not only at subsequent startup. Retired CLI spellings must fail clearly before data access. Ordinary CLI invocations must not silently confirm retirement; when this upgrade decision is pending, direct the user to the desktop review. Help/version remain database-free.

Keep the stored attention threshold and legacy CLI attention classification configurable through a small CLI-only route, with the GUI control absent. Preserve existing values, the default 14 complete 24-hour periods and whole-integer validation from 1 through 9999. The implemented commands are `settings attention-days` to read the stored value and `settings attention-days --set N` to validate, persist and show its new value, under Section 38.10. Use the shared application operation and matching stable/development identity/active-location resolver. Invalid input changes nothing. Changing this setting alters neither recency, forecast/Review history, Deadline, scores nor the redesigned Journal views.

Journal relocation means moving the existing complete active supported database after Choose folder, a current/destination review and explicit Move and restart, then reopening a fresh Journal. Keep appearance/safe geometry as ordinary identity-scoped preferences. A visual-preference reset must not lose the active journal location. Both GUI and CLI must resolve one authoritative location per identity; preserve stable/development isolation, default-path compatibility and explicit disposable-test path injection. Do not add arbitrary journal switching, import or synchronization. Do not overwrite another journal, mix identities, move unrelated backup/export files, or modify unrelated destination files.

Validate real path/ownership, required storage semantics and source/destination support. Reject unsafe/conflicting/unavailable targets or unsafe active use without switching location; do not force-close another process. Preserve ordinary concurrent reads/sequential writes outside relocation. Use a verified complete snapshot and recoverable installation/location-switch ordering; do not copy a live database while ignoring its journal/WAL state. Prove interruption handling across staging, installation, location persistence, restart and post-restart verification before enabling this capability. Do not report completion or allow new writes under uncertain authority, and never silently fall back to an empty default database. Retain a verified original recovery copy until explicitly authorized safe cleanup. Protect against already-open or subsequently launched older entry points writing a diverging old-path journal; a new resolver alone is not proof. The exact coordination/legacy-path mechanism and supported storage matrix require verified engineering criteria rather than an assumed implementation.

Derive substantive activity from actual committed facts with a creation fallback and deterministic ordering. Multiple qualifying facts in one atomic save use the same real commit instant, without fabricated microseconds. Use stable Prediction ID descending as the final Recently active tiebreaker; preserve explicit null/applicability rules for the other sorts. New standalone One-Shot reflection saves must have enough durable validated provenance to distinguish them from excluded transcription repairs. Preserve the existing complete-snapshot audit/replay path and do not infer legacy user intent from prose or the current form. Older unclassified correction rows remain repairs for this recency rule. Specify any required new metadata/migration explicitly; if canonical exportable audit facts are added, version the analytical export/dictionary extension rather than silently altering format 5. Complete SQLite recovery must retain the necessary provenance. Forecast/scoring contracts remain unchanged.

Before shipping the corresponding Journal behavior, verify effective cleared reflection consistently across Detail, the reflection queue, archive and search using controlled-clock temporary fixtures for both types/modes. A blank effective reflection without Skip enters Needs postmortem; a retained Skip excludes it, and re-added text remains current with older versions inspectable. Exercise restart, separate connections, later corrections and exact historical search, preserving scores/originals. The authorized first-slice repair and its dated evidence are recorded in Section 38.10; these invariants remain ongoing regression criteria, not blanket acceptance of untested conditions.

Required software evidence includes supported schema-16/17 Binary and schema-18/19/20 upgrade/refusal fixtures, Saved View options/references, no-view/new-profile cases, backup/confirmation cancellation and failure, rollback, old-backup recovery and unchanged forecasting/history facts. Verify CLI parser/help/read/set bounds and isolation; native relocation with current/older active handles and interrupted phases; substantive-event/tie/provenance cases; and effective-reflection consistency. A future schema number, export version or technical mechanism is not authorized merely by publishing these target requirements. Obtain the relevant implementation scope and prove its gates before enabling the affected feature.

### 38.9 Acceptance and implementation gates

The following criteria govern the combined desktop. The slice/readiness records identify the source, requested human walkthroughs and latest refinement acceptance actually evaluated; retain their environment and version limits instead of inferring a complete Windows/device matrix:

- Exercise all four creation mode/type combinations and Detail Open/Locked/Resolved/Invalid/Waiting for answer, preserving exact facts, originals, anchors, and distinct current/draft/scoring-eligible context. Failed/no-op/stale/expired/cancelled writes append nothing; successful saves are complete and visible immediately.
- Exercise these integrated journeys: historical retrieval/reflection/changed membership; retained revision/Overview → guarded Settings; Detail → Performance → Settings → retained Performance → original Detail; and creation cancellation versus ordinary/answered save landings. Include other editor/window-close, unavailable/current-target and failure cases as applicable.
- Validate live retrieval/count/anchor behavior with realistic large and long-history disposable corpora, rapid out-of-order requests, background changes, true empty/error/repair distinctions and fallback loading. Preserve labels/focus and current scope. Select a concrete performance budget with runnable evidence.
- Check the supported 760 × 520 logical-pixel baseline, larger windows and 100%/150%/200% Windows scaling, keyboard-only operation, readable full Questions/values/units, reachable primary actions, visible focus, selectable history and chart alternatives. Any changed minimum requires explicit reconciliation.
- Verify both palettes, switching during entered New/revision/Journal/reflection work, correct next-action labels, same-page state retention, preference persistence/failure and modal focus. A fresh session resets retrieval/report state while retaining safe geometry and the chosen appearance preference.
- Run relevant domain/data/UI regressions for the authorized slice, the required full milestone checks at closure, and human visual review on development/disposable data. Do not use stable personal data as a presentation fixture or carry old passing evidence forward as later runtime acceptance.

Implement only an explicitly authorized coherent slice after resolving its relevant contract and compatibility prerequisites. Validate on disposable development data with focused regressions and human visual review, then reconcile the current specification, guides and architecture on acceptance. Publication of requirements alone does not authorize software, a prototype, personal-data movement, bulk removal, packaging or release. Explicitly authorized work remains bounded by Sections 38.10–38.15.

### 38.10 Authorized first implementation slice

**Search submission refinement — adopted 2026-11-10:** The measured 2,000-Prediction fixture exceeded the local 750 ms warm live-retrieval budget. For this slice, text is submitted with **Enter or Search**, as explicitly adopted by the user. Editing text removes prior rows/count and presents a submission hint; polling never submits unfinished text. Clearing text, accepting an explicit spelling offer and deliberate retrieval controls may retrieve directly. Preserve full corpus/ranking, complete counts, checked snapshots, current-generation-only results and distinct pending/error/empty states. Automatic text submission remains deferred pending new responsiveness evidence; this refinement governs the conditional live-search direction above.

**Authorized 2026-11-10; implemented locally with automated checks and the requested native walkthrough accepted.** The [2026-11-11 checkpoint record](archive/releases/2026-11-11-journal-workspace-review.md) identifies source, evidence and remaining integration limits. This slice delivers the shared native workspace/appearance controls and Journal home/retrieval described above. Integrate responsibility-based modularization, readable code, comments explaining non-obvious safeguards/tradeoffs and aligned documentation in this slice. Preserve functioning creation, Detail, analytical and Settings destinations through scoped adapters; their full body redesigns follow separately. Do not replace them with stubs or claim the whole redesign is complete.

Begin with controlled-clock temporary fixtures and independent connections. Reproduce the affected paths before narrowly repairing effective-reflection classification, post-commit response-read failures or expected database-error translation. Prove required upgrade exclusion/recovery mechanisms before activating the dependent startup/Journal behavior. A failed proof blocks that path; it does not relax the requirement or authorize silent retirement. Normal GUI/CLI concurrency remains supported outside the protected transition.

The authorized storage/interface scope is a new ordered schema-21 upgrade and analytical CSV format 6, subject to that proof. Preserve applied migrations 1–20 unchanged. Retire Saved Views under Section 38.8, preserving every supported Prediction/history/tag association and unrelated setting, with a verified complete recovery copy and confirmation where configurations exist. No artifact migration, purge or movement on personal data is authorized by this software instruction.

Add an immutable `source_action` to complete One-Shot correction snapshots with the closed values `transcription` and `postmortem`. Existing rows and Correct transcription operations use `transcription`; never infer older intent. Only a dedicated, current-context-validated Postmortem operation on an eligible answered record may use `postmortem`, and it must preserve forecast, answer, documentary times and all other snapshot facts. That operation contributes to Last active only for a blank-to-nonblank reflection transition at its real commit instant. Edits/clears and all transcription repairs remain excluded. Preserve originals, full replay, atomicity and scoring. Provide the shared operation and its checks in this slice; the full dedicated Detail form follows its own slice. CSV format 6 retains existing files/meanings and extends `one_shot_corrections.csv` with `source_action`, documented explicitly; complete SQLite recovery retains it.

Supply the CLI-only attention read/change route when removing its GUI control. Keep current identity-scoped database locations; relocation, location descriptors and Move and restart remain outside this slice. Choose and document exact upgrade guards/coordination only after disposable native proof. A materially different storage/export/provenance contract or additional destructive scope must be resolved explicitly before implementation.

Journal widgets collect/render; shared application/data read models own faithful row/query facts and checked snapshots. Separate navigation/task origins, applied query state, filter drafts, request/result coordination and row rendering. Reuse existing exact inputs, domain/scoring functions, visual components and preference seams. Any background retrieval uses a connection created for that context, without auto-upgrading archives or sharing the UI connection across threads. No new production dependency/framework, general navigation history stack or persistent draft manager is selected.

Measure request-to-display/count completeness and responsiveness on an initial mixed corpus of 2,000 Predictions, 500 per contract, including long histories and corrected/superseded text. Record a concrete local response budget before enabling live retrieval; preserve ranking/corpus semantics, current-generation-only publication, distinct pending/error/empty states and the accepted bounded-loading fallback. Native acceptance covers Section 38.9, integrated returns/guards and both appearances on explicitly injected disposable data, with a focused human visual review. Run the relevant regressions and full milestone checks; reconcile the implemented specification, architecture and affected guides on acceptance.

This authorization covers the bounded software/verification work and necessary aligned documentation. It grants no access to either real user journal as a fixture and no live-data upgrade/move/purge, installed stable-tool replacement, packaging/release, staging, commit or push. Stop the affected path and surface evidence for a failed safety gate, protected-rule conflict or genuinely new consequential choice; routine module names and visual tuning within the approved behavior need no separate approval.

### 38.11 Authorized second implementation slice

**Authorized 2026-11-11; implemented and requested completion review accepted at `166686c` on 2026-11-12, with recorded evidence limits.** The [verification checkpoint](archive/releases/2026-11-11-prediction-detail-verification.md) records automated evidence, the qualified user review and later tuning separately. Implement
the focused four-contract creation workspace and complete Prediction Detail
requirements in Sections 38.5–38.6, preserving the accepted first-slice Journal,
toolbar, appearance, presets and source returns. Deliver reading layouts and
writing/confirmation flows as one scoped package, with bounded human checkpoints.

Separate creation composition, shared view/operation contracts, committed header,
Timeline/context layout, task/editor state and focused dialogs into straightforward
modules. Remove migrated responsibilities from the monolith; retain compatibility
exports where existing callers need them. Widgets collect/render; shared application
operations retain eligibility, exact validation, transaction-time/stale checks and
atomic saves. Reuse current scoring, charts and input components.

Include exact Numeric header/tie/connector/all-equal presentation, independently
scrolling panes, contextual writing and temporary Overview, guarded exits,
lifecycle-appropriate reading, conditional review inside focused dialogs, deliberate
terminal confirmation, One-Shot answer/transcription flows and the narrow nonblank
reflection-only confirmation exception already specified above. Failure retains work;
drafts never become committed history or charts before a successful save.

Keep schema 21, projection 3, CSV 6 and applied migrations unchanged. Preserve CLI,
backup/refusal, scoring and immutable-history rules. Use disposable data and controlled
clocks, run focused and full checks, align current documentation with implementation,
and review actual native output in both appearances. Earlier first-slice evidence
does not accept later screen edits. Full Performance/Settings redesign, relocation,
personal-data operations, installed-tool replacement, packaging/release, staging,
commits and pushes remain outside this package.

### 38.12 Authorized third implementation slice

**Authorized and implemented; requested three-journey review accepted at `336abb5` on 2026-11-12, with recorded limits.** The [third-slice checkpoint](archive/releases/2026-11-12-performance-settings-verification.md#reported-slice-3-acceptance--2026-11-12) separates source verification, reported acceptance and publication. The user
explicitly approved implementing the third slice: Performance and ordinary Settings
under Section 38.7, preserving the accepted Journal/New/Detail and shared workspace.

Deliver the four-section paired/stacked comprehensive report, report-wide tag and
local Numeric units, initially collapsed supporting detail, Reset View and selected
session/restart rules. Refresh truthful committed results without inheriting source
filters. Preserve separate cohorts, exact scoring/calibration, uncertainty, text
alternatives and explicit section/report empty/failure states. Verified tag deletion
and successfully confirmed merge retain their selected scope behavior; failed reads
never prove disappearance or silently broaden a unit selection. Keep archive refusal
global. Retain source-aware returns through Settings.

Organize existing Settings backup, analytical export, tag maintenance, search repair,
data-location facts, appearance and shortcut guidance. Put each tool's latest result
beside it for that Settings visit, preserving selectable failures/paths and canonical
last-successful-backup metadata. Keep confirmations, shared operations, CLI-only
attention configuration and retired Saved Views boundaries.

Separate presentation state, query coordination, section rendering and tool results;
remove migrated orchestration responsibilities and keep SQL/scoring out of widgets.
Reuse existing exact analytics, charts, native inputs and identity-scoped preferences.
Add only the read/application coordination needed for this report; keep domain and
analytics independent of Qt. No production dependency or schema change is selected.
Measure responsiveness on disposable representative/dense data and use current-only
request publication if background reads are needed. Each worker owns a read-only
connection and cannot upgrade, repair or mutate the archive.

Use controlled disposable fixtures for all four cohorts, sparse/empty/failure,
corrected history, tags/units, session/reset, navigation, palette, focus and responsive
layouts. Run focused/full checks, align guides/architecture, and provide one bounded
native review; implemented, manually accepted and published remain distinct.

Relocation/Choose folder/Move and restart and active-location changes remain outside
this slice pending their recovery/legacy-writer/interruption proof. Do not expose a
chooser implying an implemented move. Personal data, installed-tool replacement,
packaging/release, staging, commits and pushes remain excluded. The user owns Git
publication; other protected history, scoring, compatibility and recovery rules stay.

### 38.13 Authorized fourth implementation slice: journal relocation

**Authorized and implemented; requested relocation walkthrough accepted at `961d202` on 2026-11-12, with recorded limits.** The [fourth-slice verification record](archive/releases/2026-11-12-journal-relocation-verification.md#reported-slice-4-acceptance--2026-11-12) separates final source checks, native safety evidence, reported acceptance and publication.
The user instructed implementation of the next relocation slice. Implement the
existing Sections 38.7–38.8 Choose folder → review → Move and restart → fresh
Journal contract. Preserve the accepted first three slices and their recorded
evidence limits. This grants software/test/documentation work, not an actual move
of either personal journal, installed-tool replacement, packaging or Git publication.

Keep one fixed bootstrap directory per existing identity, containing location/move
state and presentation preferences. Both GUI and CLI resolve the same active journal
before SQLite opens; explicit test database paths remain isolated from user bootstrap.
Only a genuinely new uninitialized default profile may create a database. Existing
managed locations require recognized migration history and open without create rights;
an empty/unrelated existing file must not be initialized.
Missing/unreadable/malformed configured targets, identity conflicts and interrupted
moves fail visibly without initializing a replacement or selecting another copy.
Ordinary concurrent GUI/CLI use remains supported; only relocation needs exclusivity.

The bounded storage target is a local fixed NTFS volume on Windows, without reparse
aliases, hard-linked journals or known cloud/synchronization roots. Reject network,
removable, conflicting and unavailable targets; preserve unrelated files. Arbitrary
third-party synchronization cannot be inferred reliably, so the chooser/review and
guide must require an unsynchronized local folder. No existing journal or retired
location notice is overwritten by folder selection. Moving to a new unused folder
again is supported; arbitrary switching/import is not introduced.

Before enabling the chooser, prove the mechanism against native current/older
connections and process interruption. Use an identity-scoped shared-runtime / exclusive
move lease plus a Windows source write fence that also excludes already-open writable
SQLite handles. Capture a checked, complete SQLite image under quiescence, retain and
verify a distinct recovery copy, and verify destination equivalence before retiring
the source. Persist a companion move notice and native read-only protection before
retiring the source header to a non-SQLite notice, without a missing-path window. This
also blocks legacy writes when WAL can supply page one. If interruption precedes the
header notice, explicit verified completion may retain the original read-only source
with its companion notice; never temporarily unprotect it to finish a move. Older
ordinary entry points cannot create a writable empty replacement there.
This changes location/compatibility artifacts, not historical facts in either verified
SQLite copy. Explain the retained recovery and notice in the move review and guide.

A durable phase record precedes multi-file changes. Do not pretend filesystem writes
and the locator form one database transaction. Verify identity, hashes, paths and
phase before explicit interrupted-move recovery; ambiguous/tampered states block.
No writes resume until a single authority is selected, verified and resolved through
the shared boundary. Preserve recovery and identified staging artifacts; no automatic
personal cleanup is authorized. Failed moves before source retirement retain its
authority; later failure blocks with actionable recovery. Restart recreates the
runtime with the same identity, preserved appearance/geometry and fresh transient
workspace state. Complete only after reopening/verifying the intended journal.

Keep schema 21, applied migrations, scoring, projection 3, CSV 6 and dependencies
unchanged. Add meaningful native lease/legacy-handle, complete-data/WAL, refusal,
alias/conflict/space/permission, restart and interruption tests using disposable roots.
Run focused/full checks, align architecture/guides and give one bounded native review.
If a required gate fails, keep relocation unavailable rather than weakening it.


### 38.14 Authorized final integration pass

**Authorized and implemented locally — 2026-11-13; source verification passed.** The user subsequently checked the combined journeys and latest refinements successfully. Their scoped acceptance and the technical readiness continuation are recorded separately below. The [final integration record](archive/releases/2026-11-13-final-integration-verification.md) identifies the evaluated changes, regression/capture evidence and remaining limits. Following
acceptance of the four requested slice walkthroughs and the saved acceptance edits,
the user explicitly instructed implementation of the final integrated review and
readiness work. Audit the combined approved package against Sections 38.1–38.13,
repair demonstrated integration/presentation defects within that behavior, and align
current source documentation. Preserve prior acceptance and its evidence limits.
This scope adds no forecasting model, new workflow or persistence/dependency change.

Complete the cross-screen source/guard/failure and keyboard/focus checks using
disposable databases. In particular, returning to a refreshed Journal must leave a
usable keyboard target: restore the originating Question where it remains in the
preserved browsing vicinity; otherwise use a nearby current result, or search when
no result remains. Never restore a stale row, alter membership, jump to a reordered
record outside that vicinity, or steal focus from work begun while retrieval runs.
Background replacement of a focused result must likewise retain usable focus. Numeric interval labels must reflow after inherited/direct font or stylesheet metrics change, even at unchanged width; preserve all five exact values/percentile roles, tie groups and proportional anchors without clipping.

Carry forward existing source/runtime and human evidence with its evaluated version.
Check both palettes, baseline/larger geometry and scaled text/native scaling where
available; state the difference between simulated scale and human Windows evidence.
Add meaningful regressions for demonstrated repairs, run focused and full checks,
and give one bounded combined walkthrough for remaining integration/review gaps.
Human acceptance is recorded separately from technical checks. No personal-data operations,
installed-tool replacement, packaging, version/tag change, commit, push or publication
is authorized by this pass.


**Readiness continuation — authorized 2026-11-13:** The user explicitly requested
readiness implementation and checks, and subsequently reported the latest saved
refinements checked with no remaining issues. Carry that scoped human acceptance
forward without claiming an unreported Windows scaling/accessibility matrix.
Audit the agreed implementation and existing delivery/recovery instructions; repair
demonstrated defects within the selected behavior. Validate source distributions and
wheels in disposable environments with locked runtime dependencies, complete recovery,
supported upgrades/refusal and database-free help/version entry points. Prepare a
reviewable everyday-use backup/update/recovery plan. This continuation authorizes
isolated source-package checks, not an installed-tool replacement, personal-data
operation, frozen executable release, version/tag change, merge, commit or push.

**Final candidate readiness — authorized 2026-11-19:** After saving the requested
presentation refinements, the user authorized a whole-app visual review, fresh full
verification, packaging checks, correction of demonstrated defects within the
selected behavior and release-handoff preparation. The user separately selected
0.9.0 package metadata while keeping the changelog Unreleased. Verify disposable
source/wheel/private-build delivery and retain evidence tied to the tested source
and payload. Agent screen inspection does not grant final human visual acceptance.
No normal installation, personal-data operation, commit, merge, tag or publication
is authorized. The [current readiness record](archive/releases/2026-11-13-redesign-readiness.md#final-candidate-review--2026-11-26)
owns results and limits.

**Final human visual acceptance — 2026-11-27:** The user reports completing the
latest integrated visual review and explicitly approves the candidate for v0.9.0.
Remaining UI refinements may be handled in future patches. The
[acceptance record](archive/releases/2026-11-13-redesign-readiness.md#final-visual-approval--2026-11-27)
keeps this human judgment separate from the existing technical evidence and
user-owned installation and release operations. No additional implementation is
authorized by this acceptance.

**Verified source publication — 2026-11-27:** The user published
[Reckonsolve v0.9.0](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0)
at 08:45:43 UTC. Its tag points to the approved redesign merge commit
`8d1b66299a78cc1b814b0a30496258b53ffe0bb6`. The
[publication record](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27)
identifies the verified release and tagged contents. Earlier candidate-only
authorization limits describe their dated stages. Installation refresh and future
changes remain separate user-authorized operations.

### 38.15 Authorized post-review workspace refinements

**Authorized and implemented locally — 2026-11-13; source verification passed,
focused human recheck accepted with recorded limits.** The [refinement record](archive/releases/2026-11-13-workspace-refinement-verification.md)
identifies source/capture/timing evidence and limits. The user checked the combined
journeys at `fe6a3df` and reported eight presentation/responsiveness refinements.
Preserve that functional feedback, prior slice acceptance and the later refinement
acceptance recorded below. Implement the following package without changing history,
scoring, migration, analytical export or protected time-entry rules.

- Same-retrieval refresh keeps current readable rows while a fresh checked read runs;
  reuse unchanged row widgets and replace only changed display facts. Current-request
  membership/counts remain coherent. New query/filter/view/sort controls still mask
  previous-request rows until publication. Idle polling must not repeatedly blank an
  unchanged Journal, restart overlapping work or disturb reading/focus. Recognized
  failure and archive refusal remain visible/protected, never stale success. Measure
  first paint and returns on the 41-Prediction profile; preserve large-corpus safeguards.
- Give Binary/Numeric One-Shot Detail the shared surfaces, hierarchy, spacing and
  contextual reading/writing vocabulary with content suited to one immutable forecast.
  Keep checked answer/pure Brier or WIS, inline later Postmortem, a visible Journal
  section, and disclosed originals/corrections/recorded facts. Add no Adaptive revision,
  Review, Deadline or trajectory controls. Preserve exact historical navigation and
  the established Add Answer/transcription/Invalid/metadata guards and eligibility.
- In Settings offer DD-MM-YYYY, MM-DD-YYYY and YYYY-MM-DD, initially YYYY-MM-DD,
  as an identity-scoped GUI presentation preference beside appearance. Apply throughout
  desktop dates/readouts/pickers without changing canonical values, analytical export
  or CLI contracts. Preserve the setting across restart/relocation and use a safe
  default for missing/corrupt preference data. Windows remains the time-zone source;
  Settings shows its zone/name/current offset with no zone override. Ordinary reading
  omits repeated UTC offsets; exact time entry and consequential confirmation retain
  offset/DST cues needed to distinguish instants. The user explicitly adopted this
  clarification, preserving Windows-time policy while replacing fixed GUI date order.
- Use deliberate Title Case for principal labels/actions, including Current Committed
  Revision, Current Revision, Keep Forecast and Needs Postmortem. Main pane headings
  are OVERVIEW / TIMELINE, or ARCHIVAL CONTEXT; subordinate sections such as Resolution
  Criteria use ordinary section styling and Title Case rather than all capitals.
- Resolved and Invalid reading uses equal 50/50 panes. Open/Locked Adaptive retains
  60/40 reading and eligible contextual writing retains the existing 40/60/Mark Invalid
  exceptions. One-Shot adopts the corresponding terminal balance for its own content.
  Preserve smooth transitions and the minimum-window/scroll fallback contract.
- When contextual tabs identify Overview and the current unsaved task, suppress the
  duplicate inner Overview heading; restore the standalone main heading in ordinary
  reading. Tabs/width changes preserve entered work and source/history position.

Use disposable current-contract data, meaningful regressions, native captures and
focused/full verification. Give a bounded recheck of the eight feedback points.
Personal data, installed tools, packaging, version/tag changes, staging, commits,
pushes and publication remain outside this refinement package.

**One-Shot visual follow-up — authorized 2026-11-13:** After checking and saving the
package above, the user reopened Binary/Numeric One-Shot presentation. Give the
scorecard its own full pane width beneath a separate Checked Answer, with the score
prominent and supporting interpretation/breakdown secondary. Results, Postmortem and
Journal Entries have distinct reading hierarchy. Recorded History, reported/recorded
facts and originals/corrections use compact chevron disclosures rather than full-width
rounded action buttons; retain exact historical reveal and keyboard access.

The user explicitly retained Skip's existing meaning: complete the Postmortem task
while permitting later reflection. On One-Shot Detail show Postmortem Skipped and its
date as a settled state, remove prominent Write/Skip controls, and offer later
Write Postmortem through More. A later reflection preserves the original Skip fact;
written reflection remains readable with Edit available. Keep the existing inline
writer, exit/stale/save guards and immutable history/scoring. This is presentation
refinement, not a permanent ban on later reflection or a new completion policy.

This follow-up is implemented locally with passing source verification; its
[narrow One-Shot visual recheck](archive/releases/2026-11-13-workspace-refinement-verification.md#one-shot-results-and-reflection-follow-up)
is included in the later reported acceptance below; publication remains separate.

**Journal preview rhythm and Adaptive disclosure — authorized 2026-11-13:** After
accepting the One-Shot follow-up, the user requested closer Numeric Journal groups,
a slightly smaller Binary row forecast with matching Numeric value size, and compact
Forecast used for scoring disclosure in Adaptive Detail. Keep Numeric values in
q05/q25/q50/q75/q95 order with exact signs/precision and the unit once. Size the group
to its content with consistent comfortable gaps instead of stretching five columns
across a wide window. Both modes use the same Journal preview grammar. Use one smaller
row-specific forecast text role for Binary percentages and Numeric values; retain
secondary percentile labels and unchanged Detail forecast typography. Preserve small-
window reflow and selectable values. Use the existing compact chevron disclosure for
terminal forecast context, retaining its current facts/default and keyboard access.
This is presentation tuning; retrieval, scoring eligibility, history and storage remain
unchanged. Other accepted journeys/checks carry forward; recheck only these refinements.

This tuning is implemented locally with passing source verification. The narrow
three-point visual recheck is included in the later reported acceptance below; it grants
no publication or additional scope.

**Further presentation feedback — authorized 2026-11-13:** Journal percentile
headings use 5th / 25th / 50th / 75th / 95th; omit Median only in Journal previews,
retaining its role label on Detail's proportional intervals. The WIS Actual diamond
uses a distinct gold chart fill/contrasting outline in both appearances rather than
borrowing the warning-text color. Warning/readout contrast and exact geometry remain.
One-Shot expanded Times & Recorded Facts and Originals & Corrections use consistent
rounded content panels with inset padding and wrapping text. Group original, Before
and After snapshots with clear spacing, preserving every value, note, reported time,
immutable version and historical destination. Keep compact chevron controls and
ordinary disclosure defaults. These refinements extend the uncommitted presentation
checkpoint, without changing history, scoring, storage or the user-owned Git boundary.

The combined candidate is implemented locally with passing source verification;
the scoped label/marker/expanded-facts visual recheck is included in later reported
acceptance below.

**Adaptive Overview disclosure consistency — authorized 2026-11-13:** Following
acceptance of the preceding fixes, the user requested compact chevron reveals for
the other inline Overview disclosures: Probability History on Invalid Adaptive
Binary, More Information on both types, and Latest Committed Distribution on
terminal Adaptive Numeric. Apply the same treatment to supporting scored-forecast
context. Preserve content, visibility, fresh-visit defaults, exact search reveal and
ongoing-task retention; charts that were directly visible remain so. Editing and
dialog actions keep their existing behavior. This extends the uncommitted presentation
checkpoint and changes no history, scoring, data or dependency boundary.

This reveal consistency pass is implemented locally with passing source verification;
its short visual recheck is included in later reported acceptance below. Release
remains separate.

**Adaptive Numeric definition visibility — authorized 2026-11-13:** Unit and Decimal
Places are essential interpretation facts. Show their existing immutable values as a
compact two-field row directly below Resolution Criteria at the top of Overview or
Archival Context, before notes/reflection/score details. Keep the values selectable
and long units readable at supported widths, with no duplicate in More Information.
That disclosure retains the remaining optional context and definition history; empty
content is stated clearly and an unavailable history remains an error, not a false
empty result. This presentation refinement adds no editing, conversion, precision
change, new canonical fact or scoring/storage behavior and extends the same uncommitted
candidate. Other accepted journeys/defaults carry forward.

This placement is implemented locally with passing source verification. The preceding
label/marker/expanded-facts fixes, new placement and remaining Adaptive reveal check
are included in the scoped reported acceptance below, separately from publication.

**Final utility/presentation follow-up — authorized 2026-11-13:** Use Answer Pending
for the desktop One-Shot nonterminal status chip and matching Detail heading, retaining
warning yellow and the existing Open lifecycle. This supersedes earlier desktop
Waiting for answer wording; CLI, storage and eligibility are unchanged. Reserve full
Reset View text space before/after focus and clicks in Journal and Performance.
Performance's supporting diagnostics, percentile detail and Binary calibration tables
use the existing compact chevrons, retaining content, keyboard access, session state
and Reset View defaults. Actual actions such as retry and reset remain actions.

Performance and Settings always offer a quiet notebook icon beside the right-hand
utilities, with tooltip/accessibility label **Journal**, opening the current Journal
view without resetting its retrieval. This explicitly replaces the earlier
different-destination-only home rule. Back remains source-aware and independent,
including when both actions lead to Journal. Omit the home self-action on Journal
and do not add it to focused creation or Detail. Existing exit, archive refusal,
Settings visit-result and Performance continuity safeguards remain. This extends the
same uncommitted presentation checkpoint; the user retains staging/commits/pushes.

This follow-up is implemented locally with passing full-source verification. Its
four-point visual recheck was later reported accepted below; publication remains separate.

**Settings Performance access — authorized 2026-11-13:** Settings also exposes the
existing Performance chart icon beside Journal and appearance. Opening Performance
from Settings retains the underlying Journal/Prediction origin. If Settings was a
Performance detour, retain that report's existing independent origin, scope and useful
position. Back must not form a Settings/Performance cycle; this extends the existing
one-origin model without introducing a navigation stack. Settings visit-local results
still clear on leaving. Creation restrictions, archive refusal, report refresh/reset
and the direct Journal action remain unchanged. This extends the same uncommitted
presentation checkpoint, with commits/pushes retained by the user.

This Settings extension is implemented locally with passing full-source verification;
its focused toolbar/return recheck is included in the reported acceptance below.

**Latest reported acceptance — 2026-11-13:** During the separately authorized readiness
pass, the user explicitly reported the latest saved refinements, including Settings →
Performance, checked with no remaining issues. Earlier pending recheck descriptions
above identify their pre-acceptance checkpoint states. Preserve prior accepted journeys
and the actual review limits; no Windows scaling percentage or complete accessibility
matrix was supplied. The [readiness record](archive/releases/2026-11-13-redesign-readiness.md)
owns technical source-package checks and the controlled adoption handoff. No installed
tool, personal data, version/tag, merge or publication is changed by this acceptance.

**Focused Journal and Detail sizing — authorized 2026-11-13:** The user explicitly
instructed implementation of the reviewed focused-width treatment on both screens,
including Balanced Journal typography. Center the shared toolbar/page workspace at
a comfortable maximum width: 1,024 logical pixels for Journal and 1,120 for Prediction
Detail, shrinking to the available window width below those limits. These constrain
content, not native window resizing. Preserve the existing safe initial geometry,
remembered normal/maximized state and 760 × 520 minimum. Other destinations retain
their existing sizing. No new display preference or outer-canvas palette is selected.

Journal uses a calmer row-specific type scale: Question remains stronger/larger than
forecast, forecast values share the same size across types/modes, and supporting
labels/dates become more readable. Keep the page title above row Questions, full
wrapping/selectability, compact exact Numeric groups and existing row facts/order.
Retain Detail typography, committed-only forecast context, independent scrolling,
60/40 nonterminal reading, 50/50 terminal reading and the existing contextual-writing
ratios/motion. Notifications remain associated with the working area. Repair the
demonstrated Binary Timeline heading-height gap without changing the Journal body,
chronology or disclosure meaning. Verify both palettes, narrow/enlarged windows,
all four Detail contracts and retained editing/focus. This is presentation work;
history, scoring, storage, dependencies, installed tools and user-owned Git/release
operations remain outside the change. Human review of the implemented result remains
separate from the accepted comparison.

**Focused Performance sizing — authorized 2026-11-13:** The user explicitly
approved extending the focused-width treatment to Performance. Center its shared
toolbar/report workspace at a maximum of 1,280 logical pixels, using available
width in narrower windows. Retain the existing paired Adaptive and One-Shot sections,
stacking at the current narrow-width breakpoint, and align the pinned Tag / Reset
View strip with the report. Preserve typography, expanded supporting charts/tables,
session tag/unit/disclosure state, useful reading position, source-aware returns,
truthful loading/error/empty states and all score/population meanings. Use the same
native layout constraint as Journal/Detail; native window geometry/preferences and
the remaining screens keep their existing behavior. No new setting, schema,
dependency, installed-tool/data operation or Git/release action is selected. Verify
wide/narrow layouts and retained scope/disclosures in both palettes; human visual
review remains separate from source checks.

**Scrollbar and Detail width tuning — authorized 2026-11-14:** The user requested
less intrusive scrollbars across the redesigned screens and slightly more Detail
width while retaining side margins. Increase Detail's maximum working width from
1,120 to 1,200 logical pixels; Journal and Performance retain their existing limits.
Preserve native window sizing/preferences and the existing reading/writing pane
proportions, exact forecast context, source returns and retained drafts/scroll state.

Use a shared quiet scrollbar treatment in both palettes: transparent tracks, rounded
neutral thumbs, clearer hover/pressed/focus feedback and no end-arrow boxes. Keep a
usable native hit area around the narrower painted thumb, visible position feedback
when scrolling is available, and readable nontext contrast. Retain native wheel,
keyboard, track paging and dragging; keep existing scrollbar visibility policies and
independent Detail panes. Add no custom scrolling engine, auto-hide behavior, setting,
dependency or canonical data change. Verify both orientations/palettes and native
styles, screen overflow, draft retention and supported scaled/narrow geometry.
Technical evidence and human visual acceptance remain separate.

**Journal width and narrative Detail — authorized 2026-11-14:** The user accepted
the preceding scrollbar/Detail-width review, then requested a wider Journal and
Detail reading that follows the reviewed narrative references. Journal now shares
Detail's 1,200-logical-pixel cap; Performance keeps its 1,280-wide chart workspace.
All retain centered margins in larger windows and available width below their caps.

Replace enclosing rounded reading cards in Prediction Detail with flat sections.
Timeline forecasts, Reviews, Journal entries and recorded terminal/correction events
use thin separators and a shared event heading with its recorded date/time beside
it. Wrap naturally when a narrow pane or larger font cannot fit the complete header.
Keep event names stronger than body prose, timestamps quieter, and pane headings
above subsection/event headings. Preserve prominent forecast/score values, the
current-revision marker/jump, selectable text, complete exact facts, correction and
search anchors, disclosure defaults, retained row identities and useful scroll state.
Apply the same reading treatment to One-Shot results, Journal entries, recorded
history and original/corrected facts. This supersedes earlier rounded reading-panel
directions; it adds no new workflow or fact. Inputs, native actions, dialogs and
semantic status/error/focus feedback retain their established controls. Preserve
task proportions/motion, draft guards and history/scoring/storage boundaries. Verify
both palettes, all four contracts, narrow/scaled geometry, long-history reuse and
historical search navigation; human visual acceptance remains separate.

**Framed workspace surfaces — authorized 2026-11-14:** The user accepted the
narrative Detail and wider Journal, then requested a visible boundary and tonal
separation between centered content and the side margins, referring to the reviewed
screen outlines. Give the shared toolbar/page workspace one quiet outline with
restrained outer corners. Keep its accepted interior palette and flat reading
sections; use a slightly deeper, related outer canvas in both appearances to lift
the working surface. Apply the common boundary on other routes without changing
their sizing. Preserve the 1,200 Journal/Detail and 1,280 Performance caps, native
geometry, content spacing/type, pane proportions/motion, focus/scroll and drafts.
This is shared shell presentation only, with no new setting, shadow/animation
effect, dependency, workflow or data change. Check actual border/background paint,
all routes, both palettes and narrow/scaled geometry. Human visual acceptance of
the new framing remains separate from the accepted interior composition.

**Structural rules and Detail headers — authorized 2026-11-14:** The user accepted
the framed workspaces, then requested closer alignment with the Journal/Detail
references. Omit the duplicate product/development name from the shared toolbar;
retain the native window's stable/development identity and all toolbar action scopes.
New stays above Journal in the toolbar. Add a quiet toolbar/content rule and a
Journal rule between search/filter controls and results. Use the bundled Lucide
search symbol at the leading edge of Search predictions, retaining explicit
Enter/Search submission, clear behavior, keyboard focus and palette refresh.

Detail adds a rule below its question/forecast/actions block and a noninteractive
vertical rule between Timeline and Overview/task content. Follow actual automatic
60/40, 40/60 and 50/50 pane geometry through resize and motion without a manual
splitter or history rebuild. Place the full Question first, followed by mode/type,
status and tags in a wrapping metadata row. Show exact selectable tag names as
quiet outlined chips without a generated hashtag prefix, distinct from filled
type/status chips. Preserve original names, search/history targets and all tag
relationships. Numeric Detail's interval legend uses an actual thin 90% line,
thick 50% line and vertical Median mark alongside readable text, matching the
committed interval's palette and leaving exact values, ties and units unchanged.
Apply the shared presentation consistently across supported Detail contracts,
retaining guards, focus, draft/source/scroll state, disclosure defaults and scoring/
storage boundaries. Verify rules, metadata/legend wrapping, pane motion, both
palettes and narrow/scaled geometry; human visual review remains separate.

**Flat surfaces, expanding scroll thumbs and focused Settings — authorized 2026-11-19:**
The user requests removing rounded rectangles from noninteractive content throughout
the desktop, especially clipped forecast context in Detail tasks. Use flat sections
and rules for ordinary read-only panels and unboxed, selectable, naturally wrapping
forecast context. The outer workspace outline, metadata/status labels and semantic
messages keep their boundaries/colors where useful, with square corners. Inputs,
buttons, dropdowns and native interactive controls retain their control treatment.
This supersedes earlier rounded noninteractive surface directions; preserve exact
facts, task guards, focus and historical targets.

Shared scrollbars paint a thin resting thumb that expands on hover, keyboard focus
or dragging within the existing stable native hit lane. Keep visible position,
contrast, native dragging/track paging/wheel/keyboard behavior, scrollbar policies
and independent Detail scroll areas; expansion must not resize or reflow content.
Center Settings and its toolbar at a 1,200-logical-pixel maximum, using available
width in narrower windows, preserving administration actions, results, navigation
and geometry preferences. Journal/Detail remain 1,200 and Performance 1,280. Broader
proposals about margins, criteria visibility, pane ratios or document scrolling are
not adopted by this presentation refinement. Verify both palettes/orientations,
native styles, narrow/scaled geometry, complete wrapped context and retained drafts;
human review remains separate from automated/offscreen evidence.

**Wider focused workspaces and compact Settings — authorized 2026-11-19:** The user
accepted the flat-surface/scrollbar refinement, retains proportional scroll-thumb
lengths after explanation, and requests wider focused workspaces plus Settings with
all ordinary options visible without scrolling. Increase Journal/Detail/Settings
caps from 1,200 to 1,320 logical pixels and Performance from 1,280 to 1,440, retaining
centering, available narrow width, native geometry, exact content and pane behavior.

Settings uses compact paired sections, reduced redundant margins/gaps and a concise
header, preserving readable text and existing controls, labels, shortcuts, results
and source-aware navigation. Include the actual folder chooser controls in fit
verification. Ordinary Settings must fit at supported minimum geometry and normal
fonts without page scrolling. Retain safe overflow for unusually long paths/results
or enlarged native fonts rather than clipping, hiding settings or reducing text
below the shared readable scale. This is presentation only; no administration,
relocation, data/history/scoring, preference, dependency or navigation-model change
is authorized. Check both palettes, narrow/wide/scaled geometry, keyboard order,
expanded tool results and retained Detail/Performance state. Human visual acceptance
of the new widths/composition remains separate.

**Rounded Detail metadata exception — authorized 2026-11-19:** Restore restrained
rounded corners to mode/type, lifecycle/status and tag chips below the Question in
all four Prediction Detail contracts. Scope this exception to the header metadata
row, preserving filled identity/status and quieter outlined literal tag names.
Other flat/square surfaces, controls, text, spacing, pane behavior and widths retain
their existing presentation. Detail remains capped at 1,320 logical pixels;
discussion of 1,440 is not adoption or implementation authorization. Verify both
palettes, narrow/wide geometry, complete selectable names and unchanged canonical
facts; human review remains separate from focused source/native checks.

**Journal preview metadata extension — authorized 2026-11-19:** Apply the same
rounded mode/type, lifecycle/status and tag chip grammar to Journal preview rows.
Use the current canonical-summary tag names as quiet outlined, selectable labels,
without generated hashtags; keep mode/status distinct and retain status meanings.
The metadata row wraps naturally, preserving Question/forecast hierarchy, complete
Numeric summaries, dates, result navigation, match excerpts and browsing/return
state. Extend the scoped metadata exception shared with Detail; retain other flat
surfaces, current widths and all retrieval/history/scoring/storage rules. Verify
all four contracts, exact/long tag names, both palettes and narrow/wide geometry.

**Focused New Prediction presentation — authorized 2026-11-19:** Align Adaptive
and One-Shot creation with the shared centered workspace: cap the toolbar/page
surface at 1,320 logical pixels and expose the existing deeper side canvas in
wider windows. Keep the current 980-wide inner form columns, square outer outline,
shared palette, flat reading surfaces and readable input/action hierarchy. Narrow
windows use their available width; creation retains native scrolling when needed.
Both creation modes share the same surface/viewport treatment. Preserve every field,
default, disclosure, mode/type switch, validation/confirmation, save/cancel/source
return, keyboard flow and draft guard. Toolbar creation restrictions remain. This
is presentation only, with no data/history/scoring, preference, dependency or
workflow change. Check all four contracts, both palettes, wide/minimum/scaled
geometry, visible canvas separation, complete inputs and retained drafts; human
visual review remains separate from focused source/native evidence.

**Compact Journal reading — authorized 2026-11-19:** Keep Journal Entry, its original
date/time and Correct Entry as a compact wrapping header, with a visible native
keyboard-focus treatment. Header actions use inline spacing rather than form-button
padding; edited-date labels use their natural reading height when space permits.
Show the Journal body immediately below that header. Adaptive Numeric Journal rows
omit the repeated 90% interval/Median/50% interval block, with no replacement forecast
disclosure. The committed header and actual forecast revision rows retain full exact
values. Adaptive Binary retains its brief Forecast at the time percentage below the
body; One-Shot reading remains distinct. Preserve every stored Journal anchor,
timestamp, original/corrected body, causal position, search/history target, correction
action and eligibility rule. Numeric Forecast Reviews retain their existing context.
This changes presentation only. Check corrected/uncorrected entries across all four
contracts, both palettes, narrow/wide/scaled geometry, enlarged fonts, focus and
unchanged canonical history; human visual acceptance remains separate.

**Detail save responsiveness — authorized 2026-11-20:** Saving from an Adaptive
Detail writing pane must reconcile newly read Timeline facts incrementally,
retaining unchanged row widgets and native layout items instead of discarding
their layout caches. Append or replace only affected rows, including changed
current-revision/scoring annotations; sorting retains the loaded items in true
chronological order. Preserve fresh canonical reads, shared validation/transactions,
stale/error draft retention, exact history, independent pane state and existing
bidirectional motion/reduced motion. Check real Journal, Review and revision saves
on long Binary/Numeric histories, corrections, order and external changes using
disposable data. Record save-handler and deferred redraw timing separately; human
responsiveness review remains separate from controlled measurements. This is a
presentation optimisation, with no change to data, lifecycle, scoring or persistence.

**One-Shot Reading layout — authorized 2026-11-20:** Implement the selected stacked
reading composition for Binary/Numeric Detail within its existing sections and
workflows. Keep the separate Checked Answer above a full-pane-width prominent
Brier/WIS score; use ruled Postmortem and Journal Entries sections with consistent
subsection/body/documentary text hierarchy. Overview leads with Resolution Criteria,
then available Background/Rationale and other existing context, using the full prose
width without a permanent label rail. Keep compact audit chevrons, exact original/
effective and reported/recorded distinctions, inline optional reflection and the
settled Skip/later Write through More behavior. Preserve the Question-first header,
exact forecast/interval, metadata chips, pending/Invalid content and eligible actions,
pane proportions, guards and historical targets. This changes presentation only;
verify both types/palettes, pending/answered/Invalid and corrected records, long prose,
narrow/scaled geometry, keyboard disclosures and unchanged canonical facts. Native
human visual acceptance remains separate from the selected illustration.

This presentation is implemented locally. The [verification record](archive/releases/2026-11-13-workspace-refinement-verification.md#one-shot-reading-layout--2026-11-20)
separates final source/native checks from pending human visual acceptance and
earlier package artifacts.

**One-Shot audit reading — authorized 2026-11-20:** Group Times & Recorded Facts
into Reported by You, Recorded by Reckonsolve and the existing Numeric definition.
Retain documentary approximation/offset cues and immutable recording times. Within
Originals & Corrections, keep the complete original facts and lead each correction
with its action/date, exactly changed fields and labeled Before/After values. Short
facts compare beside one another; prose uses the pane width. Keep the correction
note and complete Before/After snapshots available through a compact disclosure.
Unchanged fields need not repeat in the initial comparison. Preserve source-action
distinctions, all original/snapshot facts, historical targets, scores and workflows;
this is presentation only. Verify Binary/Numeric, sparse/terminal/corrected records,
long prose, both palettes, narrow/scaled/enlarged text and unchanged saved history.

This audit refinement is implemented locally with [focused/native verification](archive/releases/2026-11-13-workspace-refinement-verification.md#one-shot-audit-reading--2026-11-20);
its narrow human visual recheck remains pending.

**One-Shot Score Breakdown — authorized 2026-11-20:** Organize the existing Numeric
supporting readouts into Contributions to WIS, Median Error, 50% Interval and
90% Interval. Distinguish weighted contributions from raw interval scores and keep
the main exact WIS score above the disclosure. Preserve all existing terms, signs,
units, actual-location meaning and closed scoring/eligibility rules. Use the shared
ruled section/text hierarchy, selectable values, native keyboard disclosure and
safe narrow/enlarged wrapping. This is presentation only; no score is recalculated,
rounded, pooled or written by the renderer. Verify exact below/inside/above readouts,
both appearances, geometry and unchanged saved records/scores.

The score presentation is implemented locally with [focused/native evidence](archive/releases/2026-11-13-workspace-refinement-verification.md#one-shot-score-breakdown--2026-11-20);
its narrow human visual review remains pending.

**Adaptive Overview reading — authorized 2026-11-20:** Probability History uses the
surrounding workspace canvas color in both appearances, including hollow historical
markers. Latest Committed Distribution omits its repeated inner heading when the
chevron already names it; directly visible charts retain a matching subsection
heading. Organize supporting content into chart-reading guidance, exact Numeric
forecast values and history/scoring context. Keep the latest-versus-scored warning
prominent when those forecasts differ. Preserve exact values, chronology, supported
interpolation/ties, unspecified tails and chart text alternatives. Failed history
reads show their error without displaying stale distribution values.

More Information uses clearly separated optional fact/prose groups, retaining its
empty/unavailable states and exact historical targets. Numeric Overview keeps Unit
and Decimal Places below criteria, followed by a framed **Numeric Scorecard** with
grouped median accuracy and interval coverage. **WIS Breakdown** becomes a compact
keyboard-operable chevron, initially collapsed, retaining all existing diagnostics,
comparison terms, units and meanings. Keep ordinary reading flat elsewhere and
preserve existing draft consultation, fresh-visit defaults and terminal eligibility.
These changes affect presentation only, with no new score, persistence or workflow
rule. Verify both types, lifecycle states, palettes, narrow/scaled/enlarged geometry,
read failures and unchanged canonical facts/scores. Current source evidence and
pending human review are recorded in the [verification record](archive/releases/2026-11-13-workspace-refinement-verification.md#adaptive-overview-reading--2026-11-20).

**Binary Scorecard and inline history — adopted and authorized 2026-11-20:** Give
Adaptive Binary the same deliberate scorecard frame as Numeric. Show Initial/Final
Brier and the Final Eligible Forecast directly, distinguishing any later excluded
revision. Put the existing Updating/Timing diagnostics behind an underlined
**Show Timing & Updating Details** control. Keep unscored results explicit and
without fabricated diagnostics; retain existing precision, meanings and caveats.

**Desktop guide-text refinement — authorized and implemented locally 2026-11-20:**
Use concise, factual helpers instead of repeated generic cautions and instructions.
The following accepted presentation changes explicitly refine the preceding
caveat-presentation requirement without changing mathematical interpretation,
history, lifecycle, uncertainty calculations or any user-authored text:

- Binary Scorecard omits the generic hindsight/forecast-weight paragraph without
  replacement. Keep short score-direction cues, metric definitions and notices
  identifying corrected facts or excluded revisions.
- Performance omits generic page/mode introductions, Binary timing/weight and
  selective-entry paragraphs, and Numeric calibration/updating cautions. Retain
  headings and all four populations, metric/count/uncertainty results and empty
  states. Binary calibration uses “Bars: 95% Wilson intervals for observed Yes.”;
  applicable Adaptive Binary guidance retains only “N unscored”. Removed helpers
  leave no empty layout rows.
- Adaptive chart context omits Binary's generic Scoring Context paragraph and both
  types' repeated Timeline pointers. Keep symbol keys, exact Numeric values and
  latest-versus-scored/no-eligible notices. Hide empty context sections/headings.
- Empty Postmortem sections say “Not written.” One-Shot's skipped hint says “Write
  Postmortem is in More.” Adaptive completion uses “Postmortem Skipped · date”, or
  “Previously Skipped · date” when later reflection is present, matching One-Shot.
  Preserve the original completion date and later-writing behavior.
- Adaptive creation omits its page subtitle and repeated field inventories; type
  switching must not restore them. Retain actual fields, labels, validation,
  deadline controls. The later creation presentation refinement in Section 38.5
  removes the One-Shot purpose subtitle under the user's explicit request.
- Hover help defines Updating Gain as hold-initial minus actual Trajectory Brier,
  Delta WIS as Initial minus Final WIS with its positive direction, and weights as
  shares of the original window, including neutral loss 0.25 after early resolution.
  Numeric uncertainty help is “Pointwise 95% Wilson confidence intervals.” The
  whole-number band explanation identifies ties between open/filled dots and their
  possible effect on interval coverage. Keep specific chart keys, strict/inclusive
  meaning, exact observations and complete nonvisual alternatives.
- Binary revision help directs notes without a forecast change to a Journal Entry.
  Journal body corrections say “Earlier versions remain in Edit History.” Keep
  Forecast says “Record a Review without changing the forecast.” One-Shot rationale
  asks “Why did you make this forecast?”; the existing New Journal Entry placeholder
  says “Evidence, reasoning, or other notes.” Accessible descriptions remain aligned.
- Historical events keep names, immutable dates, original outcome/value and actual
  correction explanations. Omit generic fallback paragraphs about preserved history,
  before/after access or later writing. Skip events use “Postmortem Skipped”; Invalid
  events retain “Marked Invalid · Not scored”. Complete originals/corrections remain
  available through their existing disclosures and exact search targets.

Retain useful error/empty states, time ambiguity, recovery and consequential-action
instructions. The user guide continues to explain mathematical interpretation;
CLI wording is outside this desktop-copy refinement. The [copy verification record](archive/releases/2026-11-13-workspace-refinement-verification.md#binary-scorecard-copy-refinement--2026-11-20)
separates current checks from older source/package evidence and human visual review.

Replace corrected Journal **Edit History** and Adaptive **Resolution History**
checkboxes with underlined **Show…** / **Hide…** text controls and readable counts.
Expand in place, preserving selectable originals/prior versions, complete terminal
corrections, immutable dates and exact search targets. Keep the current Journal
body once, dated prior versions below it, quiet internal rules and complete wrapped
text at enlarged/narrow geometry. Preserve fresh-visit collapse, ongoing-task
consultation state and automatic exact-version reveal. This presentation introduces
no navigation, setting, score/history write, correction or lifecycle rule. Both
palettes, keyboard operation, all four Journal contracts and scored/unscored Binary
require source/native checks and a focused human visual recheck.

The adopted presentation is implemented with [current verification evidence](archive/releases/2026-11-13-workspace-refinement-verification.md#binary-scorecard-and-inline-history--2026-11-20);
human visual acceptance remains separate.

**History reading and editor submission — authorized 2026-11-20:** Expanded Edit,
Resolution and Definition histories use compact natural text heights, retaining
full original/corrected wording, meaningful line breaks, exact facts/dates and
selectability. Resizing or changing font must release an obsolete larger height.
Definition History uses the shared underlined Show/Hide link in all four contracts,
with fresh-visit collapse, draft consultation and exact historical search reveal.

Ctrl+Enter (including keypad Enter) activates the existing enabled primary action
while typing in an active Prediction editor, including creation, revision, Journal,
reflection, metadata and correction forms. Ordinary Enter remains a newline in
multiline editors. Hidden/background/read-only editors and disabled actions cannot
submit; held-key repeats must not create multiple saves. This is a local form
convention, not global navigation. Existing validation, stale/lock handling,
confirmation/review stages and Escape cancellation remain. Expose the shortcut in
button help and the compact Settings reference without compromising safe geometry.

These refinements are implemented. The [verification record](archive/releases/2026-11-13-workspace-refinement-verification.md#compact-histories-and-editor-submission--2026-11-20)
separates source/layout evidence from the pending focused human review.

**Terminal headers and disclosure consistency — authorized 2026-11-24:** Answered
One-Shot headers retain their effective saved forecast and also show the effective
Checked Answer. Numeric overlays a gold diamond and exact answer on the same
proportional interval; extend the display scale when necessary to include an
outside answer, without extending forecast bands or inventing tails. Binary keeps
its recorded Yes probability and labels the checked Yes/No answer separately.
Pending/Invalid headers must not imply a scored or checked outcome. The 2026-11-26
refinement below supersedes the separate header answer caption.

Terminal forecast-context disclosure belongs to the right of the effective/
recorded times, below the score or Not scored, with readable narrow reflow.
Use orange Caution for Invalid status consistently in Journal and Detail; case
does not create a separate lifecycle. Retire checkbox-style content disclosures
in Detail, including Reason History, and use a chevron for Adaptive creation's
More Details and Resolution's optional Postmortem. Both resolution types use the
same reflection placeholder. Retain existing value-setting date/time, offset,
Expected Resolution and included-answer options and all validation/confirmation.

Performance retains its four named sections and paired layout, omitting redundant
Adaptive/One-Shot umbrella headings. Shared Prediction form layouts keep headings,
forecast context and field labels at natural height instead of distributing spare
space between them. Nested reading/disclosure boundaries draw one ending rule,
retaining meaningful internal separators, keyboard/search access and content.
These are presentation refinements only: no canonical facts, precision, score,
eligibility, default draft, persistence, schema or dependency changes. Verify all
contracts, corrected/terminal states, outside/tied Numeric answers, both palettes,
narrow/enlarged geometry, disclosures, retained inputs and unchanged histories.

The presentation refinement is implemented. Its [verification record](archive/releases/2026-11-13-workspace-refinement-verification.md#terminal-headers-and-disclosure-consistency--2026-11-24)
separates current automated/layout evidence from pending focused human review.

**Presentation cleanup — authorized 2026-11-26:** One-Shot Results owns the
visible Checked Answer text and presents it in readable gold tones. The Numeric
header retains the gold diamond, legend, exact accessible description and
proportional mapping. Adaptive Locked headers use the Locked state, existing
Deadline and eligible actions in place of the additional explanatory sentence.
Binary Resolve omits the introductory paragraph. Its effective-time guidance,
reviewed forecast and final confirmation remain. Wrapped form labels must fit
their content at the current width. Match the creation heading divider to the
existing forecast-form bottom rule in each appearance. Broader copy and Journal
layout proposals were approved for implementation on 2026-11-26. Settings groups
preferences and administrative tools into a single column when the paired layout
cannot fit comfortably. Tool actions may move below their descriptions. Detail
keeps full selectable criteria, Timeline text and exact numeric values readable
after resizing. Numeric Revision keeps each current value beside its draft field
when the pane fits, and stacks each pair when space is limited. Numeric Resolve
puts one WIS cutoff sentence by the effective-time controls. One-Shot uses the
standard Results heading when an answer is pending and keeps the correction cue
in the header and the recorded history after transcription repair.

**Pending Results and consistent status chips — authorized 2026-11-26:** A
pending One-Shot leads from the Results heading directly into Journal Entries,
without an empty answer/score block or reserved divider. Saving an answer reveals
the Checked Answer and scorecard. Journal and all Detail headers use Title Case
lifecycle chips with matching semantic tones. Open uses blue, Locked and Answer
Pending yellow, Resolved green and Invalid orange. Answer Pending remains the One-Shot
presentation of its Open lifecycle. Numeric Performance tables share the enclosing
calibration/report ending rules rather than repeating nested panel borders.
