# Reckonsolve product specification

The published v0.9.0 baseline uses schema 21, search projection 3 and relational CSV format 6. The current source adds [unreleased journal integrity changes](#unreleased-journal-integrity-changes) in schema 22. The [release record](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) identifies the source published on 2026-11-27 and its verification. The [user guide](guides/user-guide.md) explains the workflows, and [architecture](architecture.md) describes the implementation.

## Current contract map

- [Shared product rules](#shared-product-rules)
- [33. Retrieval and organization](#33-retrieval-and-organization-contract)
- [34. Desktop presentation](#34-desktop-presentation-contract)
- [35. Adaptive forecasting](#35-adaptive-forecasting-contract)
- [36. One-Shot forecasting](#36-one-shot-prediction-contract)
- [37. Storage, compatibility, and recovery](#37-storage-compatibility-and-recovery)
- [38. Acceptance criteria](#38-acceptance-criteria)
- [Release and contract history](#release-and-contract-history)

## Proposed changes and authorization

Keep unpublished designs, workshop decisions, alternatives and roadmaps in the optional, Git-ignored `notes/` repository. The public project and its checks work without private notes. The current contract governs while options are explored.

Before software work, resolve conflicts with existing requirements and deliberately publish the accepted future requirements and their testable criteria here under a clearly labeled future scope. Obtain separate authorization for the software slice. Design approval, discussion of a prototype and publication of a plan each have their own scope. On acceptance, reconcile the current specification and affected guides and architecture. Record dated results and limits in the archive. Personal-data operations, installed-tool replacement, packaging and publication require their own authorization.

## Unreleased journal integrity changes

These changes are implemented in the source checkout after v0.9.0. The following requirements and acceptance checks apply to this revision.

- Schema 22 preserves existing IDs and starts separate Prediction and tag counters at the highest stored IDs. Once upgraded, deleting even the last row must never let a new creation reuse a committed ID within that journal. Uncommitted allocations roll back with creation. Keep migrations 1–21 unchanged and apply the same verified recovery and stale-writer exclusion rules to this upgrade. Search projection 3 and CSV format 6 stay unchanged.
- With two connections, deleting and recreating at the same instant must leave a stale Journal save or deletion unable to affect the replacement in all four contracts. A deleted tag selection must follow the existing deleted-tag behavior even if another tag is immediately created. Check restart and backup recovery.
- An Adaptive deletion and the retrieval of the remaining latest Prediction of its type must succeed or roll back together. Verify rollback on an injected retrieval failure.
- Validate the complete expected migration history on an open connection before ordinary operations and on the completed backup before installation. A changed earlier migration or an incomplete history must prevent writes, export, repair and backup replacement while preserving the previous destination and success time.

## Shared product rules

### Purpose and scope

Reckonsolve is a single-user forecasting journal for Windows. It works offline and records probabilistic judgments, reasoning, honest changes of mind, answers and calibration feedback. Adaptive is the default mode. Adaptive and One-Shot each support Binary and Numeric forecasts. The modes have distinct timing and scoring contracts.

> Let the user change their mind freely, but never let the application rewrite the fact that they used to think something else.

Keep the Question and forecast inputs primary. Optional reasoning and context stay optional. Predictions never decay automatically. Forecast freshness, Journal recency and lifecycle state describe different facts.

### Forecast history and atomic work

- Saved forecasts, Forecast Reviews, Journal originals and corrections, Definition snapshots, terminal originals and corrections, and Postmortem completions are immutable.
- Initial creation commits the Prediction, immutable identity and definition, complete forecast, metadata, tags and any included One-Shot answer atomically.
- Adaptive belief changes append a complete changed revision. Returning to a value used in an older revision is valid. An identical save creates no revision. One-Shot preserves exactly one original forecast and appends correction snapshots when needed.
- Forecast values belong to each saved statement. Current and effective facts derive from canonical history. Numeric quantities use exact base-ten values at the Prediction's immutable unit, precision and value constraint.
- Every write rechecks applicable eligibility, reviewed versions and transaction-time clock constraints. Cancelling, invalid input, a no-op, a stale context or a lock failure creates no partial work. The app never silently overwrites evidence, merges conflicting edits or fabricates an event time.

### Metadata and Definition history

Question and Resolution Criteria define the proposition. A clarification that preserves the meaning requires explicit review and confirmation and appends a complete immutable before/after Definition snapshot. Save it atomically with permitted metadata, tags, their concurrency token and the affected search documents. Cancellation and an unchanged save append nothing. A material change in target, source, policy, threshold, unit or measurement convention calls for resolving under the original meaning when possible, or using Invalid and a new Prediction.

Background, tags and Adaptive Expected Resolution are editable current metadata. They have no synthetic Definition history. Numeric unit, precision and value constraint, mode/model/scoring identity and the Adaptive Deadline are immutable. Existing One-Shot Resolution Criteria remain editable under the audited Definition rules. Earlier One-Shot planning metadata is preserved as history. New One-Shots have neither a Resolution Criteria input nor an Expected Resolution editor.

Detail collapses Definition history on an ordinary visit and opens the exact version for a historical search match. Optional values appear unset when absent. A convenience value in an enabled draft does not claim a saved fact. Metadata editing never changes the forecast, resets forecast freshness or fabricates a later event.

### Journals and Forecast Reviews

A Journal records reasoning or evidence and captures the transaction-current forecast anchor. It changes neither the forecast nor its freshness. New entries are available only on Adaptive Open or Locked records and One-Shot Answer Pending records. Body corrections are append-only and remain available after terminal decisions. They retain the entry's original date, anchor and Timeline position. Show the effective body once with an edited indicator and the original and superseded versions behind Edit History. Individual Journal deletion is unavailable.

A Forecast Review records deliberate reconsideration of an unchanged Adaptive forecast. It retains the reviewed forecast anchor and metadata context with an immutable app timestamp and optional note. Multiple genuine Reviews are allowed while Open and strictly before the Deadline. A Review creates no revision, chart marker, scored segment or additional calibration observation. Numeric Review language refers to the current forecast or distribution.

### Terminal facts, corrections, and reflection

Resolution and Invalidation are one-way. They end new Journals and further forecasting. Keep the original terminal facts and recorded-at time, and derive effective facts from append-only corrections. An Invalid reason correction changes text without moving the original decision time or changing status. A Prediction that is Invalid or still unresolved contributes no score.

Resolution notes record factual provenance. Postmortem records reflection. One effective reflection is displayed and earlier text remains inspectable. Reflection is optional at Resolution and may be added, edited or cleared later. A dedicated nonblank Postmortem-only save can proceed directly. Clearing, Skip, mixed factual corrections and scoring corrections retain the applicable confirmation. Clearing preserves the old text in history.

Needs Postmortem includes Resolved Predictions with blank effective reflection and no recorded Skip. Skip requires explicit action, appends one immutable completion and does not change status, score or Last active. Later reflection retains the skipped fact and its date. An earlier Skip still excludes the Prediction from the queue after a later clear. The queue has no reminder, penalty or required explanation.

<a name="attention-and-dashboard"></a>

### Journal and attention

Journal is the desktop home. Its views follow [Section 33.5](#335-archive-filters-and-sorting). CLI attention classifications use the same stored facts and do not change lifecycle or Journal membership.

Needs Attention for nonterminal Adaptive records uses the later eligible revision or Review and a threshold in complete elapsed 24-hour periods from canonical UTC time. Journal entries, metadata and corrections do not reset freshness. Ready to Resolve applies only to nonterminal Adaptive records with an Expected Resolution date earlier than the current local calendar date. Deadline locking is independent. One-Shot has no updating staleness or Expected Resolution-based attention. The desktop calls its nonterminal state **Answer Pending**. The CLI uses **Waiting for answer**.

### Delete versus Invalid

Use Invalid when a Prediction with meaningful history cannot fairly be resolved. Deletion is a confirmed exception for an untouched Open creation mistake. At commit, check that the Prediction is still Open, with only its initial forecast and original metadata, and no Journal, Review, Definition change, correction, terminal fact or other subsequent meaningful work. Initial rationale, metadata and tags entered as part of creation do not disqualify it. An expired Adaptive Deadline does. Delete the eligible parent and child rows atomically. Live database reset, purge or bulk removal requires separate approval of the exact targets.

### Desktop and CLI

Both interfaces invoke the same application operations, validation, scoring and SQLite transactions. They share a database only within the matching stable or development identity. Independent connections support simultaneous reads and sequential writes. Lock and stale-context failures are bounded and explicit. A successful write appears on the next matching CLI invocation or normal desktop refresh, navigation or restart. There is no push refresh or background synchronization.

The CLI supports `list`, `show`, `search`, `settings attention-days`, `create binary`, `create numeric`, `revise`, `journal`, `review`, `resolve`, `invalidate`, `delete`, `backup` and `export-csv`. `create` accepts `--one-shot` for either type. Help, version output and rejection of retired Saved View commands happen before database access. `settings attention-days` reads the Adaptive threshold. `--set N` stores a whole number from 1 through 9999, with 14 the default in new journals. It preserves history and recency and changes no score or Journal membership. Desktop Settings has no threshold control.

Prediction IDs are stable integers. Reads have deterministic output and distinguish failure from an empty result. Interactive mutations show current context and confirm terminal and deletion decisions. Ctrl+C or end of input cancels unfinished work. Prompts are line-oriented, including rationale, Journal and Review text. Desktop editors support multiline text. Output is human-readable without ANSI and renders user text as plain text. Expected failures exit nonzero.

Metadata edits, Journal and terminal corrections, Correct Transcription, later Postmortem or Skip, tag-library maintenance, search repair and relocation are desktop operations. CLI `show` displays exact forecast values, identities, applicable deadline and resolution instants, individual scores and original and effective history. CLI `revise` and `review` reject One-Shots. `resolve` dispatches to Adaptive Resolution or the first One-Shot answer according to the stored contract.

<a name="recovery-settings-and-technical-boundaries"></a>

### Technical boundaries

Use pinned Python managed by uv, native PySide6, standard-library SQLite and local bundled assets. Widgets and CLI renderers collect and display facts. Application operations coordinate use cases, domain and analytics stay Qt-independent, and SQL and persistence stay behind the data boundary. Changes to UI preferences do not create canonical history. Use temporary data and controlled clocks in tests and private build checks. See [Section 37](#37-storage-compatibility-and-recovery) for storage and transfer behavior.

### Outside current scope

- Accounts, multiple users, profiles, cloud, mobile or web clients, hosted APIs, sharing, telemetry or synchronization.
- Extra forecast types, quantile sets or distributions, automatic conversion of units, additional scoring contracts, Binary trajectory calibration, pooled raw Numeric WIS or a universal skill score.
- Structured Intervention Policy fields, persisted admissibility classifications, automatic policy enforcement, external timestamp verification or mandatory proof.
- Collections, attachments, structured evidence, forecast graphs as relationships, review scheduling, anti-anchoring sessions, reminders, automated personal advice or automatic probability changes.
- Legacy runtime workflows or conversion, CSV restore or import, JSON or Markdown export, a scripting mutation API, bulk editing or arbitrary database selection.
- New frameworks, infrastructure or production dependencies without a demonstrated need and separately approved scope, and public installers, signed releases, automatic updates or public executable distribution.

## 33. Retrieval and organization contract

### 33.1 Read-only retrieval

Journal and CLI retrieval cover every supported contract. The read checks the complete archive before applying filters. Each result represents one Prediction, even when several fragments match. Searching, sorting, filtering and opening results leave forecasts, lifecycle, freshness, metadata versions, timestamps and scores alone. Use only local canonical data and a repairable search projection.

### 33.2 Searchable corpus and historical semantics

Normal search includes current Question, tag labels, Background and Resolution Criteria. It includes each immutable forecast rationale, each Forecast Review note and each One-Shot correction note, plus explanations of score-affecting Adaptive corrections. The default searchable text for each Journal entry, Resolution notes, Postmortem and Invalidation reason is its effective version. A new forecast does not supersede the rationale or Review attached to an earlier forecast.

**Include superseded history** adds prior Question and Resolution Criteria versions, original and superseded Journal bodies, superseded Resolution notes and Postmortems, and original and superseded Invalid reasons. Earlier prose without audited history is unavailable. Forecast values, scores, mode/model identities, outcomes, statuses, dates and Postmortem completions remain structured facts. Deduplicate unchanged fragments for retrieval while retaining the underlying audit records and their identities.

### 33.3 Query and matching contract

Parse ordinary Unicode text without accepting raw FTS syntax or treating punctuation as a database error. Ignore outer whitespace. A blank query removes only the text constraint. Match case-insensitively and allow common Latin diacritic equivalents. A final unquoted word can match a prefix, and a literal substring of the current Question remains eligible. Quoted phrases require a contiguous match within one fragment.

**All words** requires every query word somewhere in the same Prediction, including words split across fragments. **Any word** is an explicit option. Both combine with every structured constraint using AND. The tag option controls how selected tags combine with one another. The desktop can offer a narrow corpus-derived spelling suggestion for a zero-result search. Apply it only on user selection and retain the other constraints. Rare names, units and acronyms do not on their own imply a typo. There is no automatic query broadening, synonym expansion, intent inference, telemetry or hidden query history.

### 33.4 Ranking, grouping, and result explanation

Favor exact or literal matches in the current Question, followed by whole-word or prefix Question evidence, current tags, current Background and criteria, committed rationale and Review notes and effective Journal text, then terminal text and correction explanations. Superseded text receives lower priority and requires explicit inclusion. Coverage, proximity, source quality and lexical relevance govern the result. Recency may distinguish close candidates without displacing an unambiguous exact Question, and a stable Prediction identity resolves remaining ties. The relevance corpus governs expected rankings rather than specific floating-point weights.

Rows always show the current Question and truthful mode, type, forecast, lifecycle, dates and tags. Emphasize matching Question text without duplicating it as a snippet. A non-Question match shows a plain-text source label and short excerpt with safe emphasis, followed by additional matches behind a count. Reveal a supporting passage when the Question and a Journal entry jointly supply necessary terms. If an earlier Question matched, label the current Question as current wording and show the superseded excerpt with its version provenance. Avoid adding a parallel current excerpt for a superseded-only match.

Opening a result loads current Detail, navigates to the matching canonical owner and reveals the exact passage or historical version. Keep the ordinary collapsed history defaults for unrelated sections. If a previously current Journal passage changed, open the current body of the same entry at its original anchor and explain that its text changed. Exact historical matches still open the selected version. Re-query or offer repair when the target can no longer be verified. Never fabricate highlighting, expand the search scope or silently substitute another version.

### 33.5 Archive filters and sorting

| Quick view | Membership |
| --- | --- |
| All | Every supported lifecycle, mode and type |
| Unresolved | Open or Locked Adaptive and Answer Pending One-Shot |
| Needs Postmortem | Resolved, blank effective reflection and no Skip |

Quick views have no counters or persistent alerts. A fresh Journal session opens on All with blank search, All words, no advanced constraints, history excluded and Automatic sorting.

Journal's **Filters** dialog edits one draft for mode, type, existing tags with All/Any matching, an optional date range, word matching and superseded history. **Apply** installs the whole valid draft. An incomplete, invalid or reversed enabled date retains all inputs and applies nothing. **Cancel** preserves the applied state. **Clear filters** resets only the dialog draft. Page chips reflect applied nondefault options, including one chip per selected tag and a clear All/Any tag grouping. Removing a chip removes only that constraint. Clearing search text preserves all the other applied options. **Reset View** resets the entire Journal scope, including query, view, filters and sort. Switching quick view or mode preserves other compatible constraints, including valid combinations with zero results. There is no separate persisted preference for each view.

Date ranges are inclusive and use Created, Forecast Deadline, Expected Resolution or original Terminal decision as the date meaning. From and Through are independently enabled. One enabled endpoint leaves the other open, both disabled remove the date constraint, and an active range excludes records lacking that meaning. Compare exact instants in one Windows local-calendar view per query. Keep date-only values as calendar dates, use the original terminal decision through any later corrections, and supply no fabricated Deadline or Expected Resolution for One-Shot.

| Sort | Applicability or meaning |
| --- | --- |
| Automatic | Recently active for blank text, Relevance for submitted nonblank text |
| Recently active | Last qualifying substantive work, then Prediction ID descending |
| Created newest or oldest | Immutable creation time |
| Question A–Z or Z–A | Current Question |
| Last considered newest or oldest | Later eligible Adaptive revision or Forecast Review |
| Expected Resolution soonest or latest | Stored planning date |
| Terminal decision newest or oldest | Original terminal date |
| Relevance | Nonblank text queries only |

An applicable manual sort persists until deliberately changed or reset. Clearing text discards manual Relevance and a later search does not restore it. Missing optional sort values follow present values and ties are deterministic. Sorting never changes eligibility. Deliberate query, view, filter, chip, sort and reset changes begin at the top. Same-retrieval refreshes and returns retain a useful browsing vicinity.

### 33.6 Saved Views

Saved Views are retired. See [schema 21 and Saved View retirement](#schema-21-and-saved-view-retirement) for upgrade review and recovery.

### Journal rows and Last active

Use one sorted vertical list with complete wrapping Questions, one forecast directly beneath each Question, outcome/status/date context, mode/type/tags and source excerpts. Show five ordered Numeric percentile/value groups with precise signs, ties and the unit once. Keep the group compact and wrap it when needed. Both types use matching value emphasis. The row uses literal tag names and does not draw a distribution or preview ordinary rationale. Keep actual outcomes prominent within their line. Include text labels for status, eligibility and correction context.

- Open or Locked Adaptive shows its committed forecast. Resolved Adaptive shows the forecast eligible for the scoring cutoff with a later-revision exclusion cue when applicable. The eligible Binary probability does not replace its trajectory score. If none qualifies, show the actual and the explicit no-eligible-forecast explanation. Invalid shows the last forecast labeled **Not scored**.
- One-Shot shows its effective forecast and available checked answer. Show when a forecast or answer changed through transcription correction. A correction only to a documentary time does not imply a change to the forecast or answer.
- Show local dates with the year. Adaptive Open or Locked shows a usable local Deadline date and time. Resolved shows the effective outcome-known date. Invalid shows the original Invalidation date. Also show Last active unless it duplicates the contextual date. One-Shot uses Last active without an Adaptive deadline or resolution date. Exact applicable instants remain inspectable in Detail.

Last active comes from creation, a changed Adaptive revision, a deliberate Review, a new Journal, the first recorded outcome or answer, the initial Invalidation, or a dedicated Postmortem save that fills a blank effective reflection, including after a clear. Views, retrieval, automatic locking, metadata edits, Definition and Journal repairs, terminal corrections, Skip, reflection edits or clears, and Correct Transcription do not advance it. One-Shot reflection qualifies only with verified `postmortem` provenance and the blank-to-nonblank transition. Neither reported wall minutes nor arbitrary correction timestamps establish recency. Qualifying facts saved together use one real commit time. Equal Last active values use descending Prediction ID.

### Journal submission, loading and return

The visible Search field accepts Enter or **Search** for submission. Typing alone hides the previous results and count and prompts for submission. Clearing text immediately retrieves the blank-text view. Search and retrieval controls scroll with the list while the toolbar remains visible. The page coalesces requests and permits only the current generation to publish. Each worker owns its read-only connection and cannot upgrade, rebuild or mutate the journal.

While a different retrieval is pending, mask prior rows and counts. For an unchanged retrieval being checked in the background or on return, keep readable rows, reuse unchanged widgets and update from the freshly checked membership and order. Publish the bounded rows and applicable full matching count together. Show counts for text and advanced filtering. Ordinary browsing, a quick view alone and a sort alone omit counts. Count Predictions across the result set including those not yet loaded. Load More may expose later rows.

Distinguish loading, genuine empty journal, successful no matches, transient read failure, projection failure and archive refusal. Failure shows no false zero or stale listing. Offer **Try again** for an identified temporary failure and **Repair Search** through Settings for an identified rebuildable projection fault. Preserve the control values. Return from Detail to current results near the prior position. Restore focus to the original Question if still suitable there, otherwise a nearby current result or Search. Never invent membership or move focus from work the user began during a read.

### 33.7 Tag-library management

**Manage Tags** in Settings lists retained tags and their Prediction-association counts, with name filtering. Rename keeps a tag's stable identity. A collision directs the user to an explicit merge. Merge names the sources and target, unions their current associations without duplicates and removes the source tags. Delete removes the tag and its current associations. Show affected Prediction counts and require explicit confirmation of each operation.

Update every affected association, metadata version and search document in one transaction. Cancellation, failure and stale review preserve prior data. Global tag changes neither create a Definition snapshot nor change forecast history, freshness, scoring, lifecycle or reflection completion. Affected Predictions cease to qualify as untouched creation mistakes. An older metadata editor cannot restore obsolete associations. There are no Saved View references in active tag management.

### 33.8 Search persistence, repair, and portability

Search projection 3 uses local SQLite FTS5 fragments with stable source metadata. Canonical tables are the authority. Rebuild affected fragments in the same write transaction as searchable text or tag changes so independent readers see a consistent old or new view. The projection can be rebuilt from supported canonical history. Repair is explicit and changes no user facts or timestamps. Missing, stale, incompatible or damaged projection state must surface as a repair condition. An unsupported archive must fail its compatibility check before any repair.

Use one isolated index per database identity. Verified SQLite recovery retains canonical and derived state and can verify or rebuild the projection. CSV omits search-index rows, query history, spelling vocabulary and ranking data. FTS5 must be available in both source and private frozen builds. See the [search evaluation procedure](maintainer/search-evaluation.md).

### 33.9 Desktop and CLI boundaries

Desktop retrieval uses Journal quick views, advanced filters and source-aware Detail navigation. The CLI uses the same checked archive, match semantics, source grouping and history opt-in. `list` provides current summaries, literal Question search and its supported status, type, mode and single-tag flags. `search` adds full-text matching, repeated tags, attention and date flags, documented sorts, labeled excerpts and additional-match counts. The CLI prints spelling suggestions for deliberate use. Keep `--mode deadline` as an alias of `--mode adaptive`. See the [CLI guide](guides/cli-guide.md) for options.

### 33.10 Search-quality and evaluation contract

Keep a synthetic relevance corpus with named expected matches and exclusions. The intended Prediction must rank in the top three for approved scenarios and an unambiguous exact current Question must rank first. Cover reordered and split words, phrase boundaries, prefix/substring matches, case and diacritics, punctuation, explicit spelling suggestions, stronger Question matches, grouped results, original/effective text, both types and modes, structured filters, null dates, sorting and recovery. Measure completeness and responsiveness on larger synthetic corpora and long histories. Exact latency is machine-dependent. Investigate a regression that makes ordinary retrieval visibly sluggish. Demonstrated real-world retrieval defects should become synthetic cases before changing ranking or matching rules.

## 34. Desktop presentation contract

### 34.1 Scope

Journal, New Prediction, Prediction Detail, Performance and Settings compose the native workspace. They present shared application facts and leave eligibility, validation, scoring and persistence to the shared operations. See [architecture](architecture.md) for the implementation boundaries.

### 34.2 Product and visual principles

Keep a shared palette-aware visual system for type, spacing, surfaces, controls, focus, status, charts and local icons. Question and the current forecast lead creation and Detail. Supporting prose, tags, dates and historical annotations use quieter but legible styling. Keep a native Windows window and standard modal behavior. Light and Dark use the ordinary blue accent for actions, with distinct caution, destructive and analytical roles. Open is blue, Locked and Answer Pending yellow, Resolved green and Invalid orange. Use the same Title Case lifecycle labels in Journal and Detail. Color is supplementary to readable labels and chart markers.

Wide windows use centered working surfaces with a quiet square outline and a slightly deeper side canvas. Journal, Detail, Settings and New Prediction have a 1,320 logical-pixel workspace cap. Performance has a 1,440 cap and New Prediction has a 980 logical-pixel inner form cap. These are content constraints. The native window remains resizable. Use flat reading sections and restrained rules, with the shared rounded mode/type/status chips and quieter outlined tag chips. Do not prepend generated hashtags to stored tag names. Keep prose and exact facts selectable where needed. Scrollbars retain a stable native hit area, readable position feedback and wheel, keyboard, track and dragging behavior. Their shared thin thumb expands during interaction without reflowing the content.

### 34.3 Application-shell and navigation contract

Use a compact persistent toolbar and one coherent workspace with Journal as home. There is no persistent sidebar or peer destination strip. The native title identifies the application and identity. Keep the primary New action prominent and ordinary utility actions quieter.

| Workspace | New | Performance | Settings | Appearance | Return or direct Journal |
| --- | --- | --- | --- | --- | --- |
| Journal | Yes | Yes | Yes | Yes | Home |
| Prediction Detail | Yes | Yes | Yes | Yes | Back to Journal, restoring the retrieval and browsing vicinity |
| Performance | Yes | No | Yes | Yes | Source-aware Back plus direct Journal |
| New Prediction | No | No | No | Yes | Source-aware cancellation, subject to the draft guard |
| Settings | No | Yes | No | Yes | Source-aware Back plus direct Journal |

Each workspace keeps its own source rather than a general navigation stack. Going from Detail to Performance to Settings and back preserves the report's separate origin and session state. Opening Performance directly from Settings keeps the underlying Journal or Detail source and does not create a Back cycle. The notebook action on Performance and Settings opens the current Journal retrieval independently of Back. A freshly verified unavailable source Prediction permits a return to Journal with an explanation. A transient read failure does not prove unavailability. Archive refusal remains blocking.

Guard navigation or closing that would discard an unfinished record-writing task. Keep Editing retains the draft. Confirmed discard clears the task and writes no history. Appearance changes preserve the active page, draft, filters, focus, selections, disclosures and useful reading position without triggering a discard prompt. The toolbar button selects the opposite effective Light/Dark appearance and communicates the next action through its accessible name, icon and tooltip. Settings offers **Follow Windows**, **Light** and **Dark**. Follow Windows is the initial value. A manual toggle sets an explicit identity-scoped override. Changes apply immediately. If preference persistence fails, keep the session and work usable and show the failure.

<a name="346-page-and-workflow-presentation"></a>

### New Prediction

Open a focused Adaptive Binary task by default. Reciprocal **One-Shot** and **Adaptive** actions occupy the top right of the same visual frame and retain entered mode and type drafts across switches. Use the same required Question and appropriate forecast input hierarchy in both modes, the **Type** label, and a quiet divider under the page heading. Keep optional fields optional. Use **More Details** for optional Adaptive context and the selected visible supporting fields in [Section 36.3](#363-creation-detail-and-lifecycle) for One-Shot. Omit redundant purpose subtitles and field inventories. Placeholder guidance is never saved as prose.

Both Binary modes offer 10% through 90% presets in ten-point steps, exact whole-number entry from 0% through 100%, and accessible minus/plus and keyboard adjustment. Presets change draft input only. Numeric inputs expose all five values and permit any editing order. Show a central-CDF preview only for a valid complete distribution under [Section 35.9](#359-numeric-calibration-and-implied-distribution-presentation). Validation keeps all inputs, visibly identifies and brings conflicting fields into reach, and never sorts or rounds values to make them fit. Adaptive labels its required exact time **Deadline**, using the shared accent, accessible required status and tooltip. A chosen time has a date/time summary, and invalid times have actionable validation. Opening the form does not choose a Deadline.

Leaving untouched creation returns to the source. Leaving entered work requires a keep or discard decision. Confirm before saving a mode when the other mode contains entered work that the successful save will clear. Failure and cancellation retain both forms. Successful creation clears the whole task. Ordinary Adaptive and unanswered One-Shot saves return to the preserved Journal with a quiet confirmation and no temporary membership override. An answered One-Shot opens its answered Detail with the ordinary Journal return. Ctrl+N on New preserves the same task.

### Prediction Detail and contextual writing

Show the complete Question, wrapping mode/type/status and tags, and the committed forecast. Adaptive also shows exact immutable Deadline context with offset-bearing time inspectable, optional Expected Resolution separately, and last revised and last considered where applicable. Keep current committed, editable draft and scoring-eligible facts clearly distinct. Numeric's proportional interval displays all five exact values with the 90% and 50% interval and median legend. Group ties, show an all-equal mark, and use connectors when values crowd. Apply the exact, naturally wrapping Numeric formatting after width or typography changes. Readable exact values and text alternatives remain available even when visual grouping changes.

Adaptive reads independently scrolling **TIMELINE** and **OVERVIEW** panes at about 60/40 while Open or Locked. Resolved and Invalid reading uses 50/50. Ordinary contextual writing gives the editor roughly 60% of the width, with the Timeline keeping 60% during Mark Invalid preparation. One-Shot uses the shared terminal balance for its distinct content. The panes have a quiet divider without a manual splitter. Honor native reduced-motion settings. Changes in presentation must not delay input, recalculate history or disrupt useful reading positions.

Timeline supports newest and oldest first, correct chronological placement and the actual current revision marker and jump action. Adaptive forecast revisions show their exact full values and rationale. Each Journal appears once at its original anchor with a compact wrapping heading and the effective text. Adaptive Binary retains its brief Forecast at the time percentage. Adaptive Numeric keeps full values on actual revisions and the committed header without repeating the interval on every Journal entry. Reviews retain their own recorded context. Correction and terminal events retain their actual dates and provenance. Compact disclosures and underlined **Show…** / **Hide…** history links reveal selectable original and effective facts with meaningful line breaks, counts where applicable and safe resize behavior. Ordinary visits use the established collapsed defaults. An ongoing task or exact historical match preserves the required disclosures.

Revision retains the committed header and Timeline, optional rationale and all draft values. Numeric shows current and draft values paired where space allows or stacked by percentile in a narrow pane. Outside-in interval guidance allows free editing. **Overview** and the unsaved-task tab allow consultation without losing the draft or duplicating the ordinary Overview heading. Save returns to the committed Overview. Invalid, unchanged, stale or deadline failures preserve work and show usable feedback. Locked Detail hides Revise and Review. Eligible Journals and terminal actions remain available.

Adaptive Journal and body correction use a contextual editor, retaining the saved criteria and timeline for consultation. Switching away from unfinished work is guarded. Edit Details provides one focused dialog, with Question/criteria review and confirmation inside it. Ordinary metadata-only saves can proceed directly. Long criteria have a wider read-only view. Recheck the transaction context on save.

Prepare Adaptive Resolution and Mark Invalid with saved context and a separate final confirmation. Resolution review shows the actual, effective time and truthful forecast context. Resolution-time Postmortem starts collapsed. In Resolved Detail, show the effective answer, score or explicit unscored reason. **Forecast used for scoring** beneath the score and beside the effective and recorded times exposes the eligible revision, including its distinction from a later excluded revision. Invalid leads with the original decision reason as corrected, **Not scored**, and the last forecast and preserved historical context. History disclosures preserve original recorded-at facts and later correction dates. Contextual reflection makes prior work available while writing. Rare or consequential operations remain discoverable under More, with keyboard access and the required confirmations.

Adaptive Numeric Overview or Archival Context shows immutable **Unit** and **Decimal Places** below Resolution Criteria. Keep those exact facts selectable and avoid repeating them in **More Information**. Provide empty and unavailable states for that disclosure. The terminal Numeric **Latest committed distribution** starts collapsed and identifies any distinct scoring-eligible forecast. It visualizes only the latest committed distribution. Invalid Adaptive Binary's probability history is available on request. Render read failure as such without displaying stale chart facts.

The framed Adaptive Binary Scorecard shows Initial Brier, Final Brier and Final Eligible Forecast directly. **Show Timing & Updating Details** expands supporting diagnostics. The framed Numeric Scorecard summarizes median accuracy and interval coverage. **WIS Breakdown** shows exact underlying components and the eligible revision comparison. Retain readable score direction, correction and exclusion notices and chart keys. For One-Shot layout and writing, see [Section 36.3](#363-creation-detail-and-lifecycle).

<a name="387-performance-and-ordinary-settings"></a>

### Performance

Performance displays four separate sections together. Pair Adaptive Binary and Numeric first and One-Shot Binary and Numeric second. Stack the pairs' sections when width requires it. One report-wide **Tag** selection scopes all sections. Each Numeric section has an independent **Unit** selection for exact saved unit labels. The report does not inherit source filters. Expose primary scores or calibration summaries as applicable and initially collapse supporting charts, tables and diagnostics. Numeric prioritizes 90% and 50% interval and median balances. Keep eligible counts, uncertainty and nonvisual alternatives. Never present sparse or unavailable samples as scored zeros. Applicable Binary guidance distinguishes unscored records.

The compact Tag and Reset View strip remains reachable during scrolling. Scope, expanded sections and useful scroll position persist in the same app session across navigation while the report refreshes. Fresh launch and **Reset View** open All tags and All units, with supporting detail collapsed and reading at the top. Reset changes no analytical facts. Keep a valid tag with zero observations selected. A verified deleted selected tag returns to All tags with an explanation. A confirmed merge follows its known target and includes the target's existing members once each. Failed reads never prove tag loss or justify broadening the selection. An unavailable exact unit remains selected with an explicit section failure until changed deliberately.

Use current committed facts in a checked read snapshot. Only the latest eligible request can publish. A genuine zero eligible observations has a different state from loading, isolated section failure, whole-report failure or archive refusal. Give an affected section a retry without hiding unaffected current sections. A whole-report failure shows no stale values as current. Archive refusal remains global.

### Settings

Settings holds appearance, date order and Windows time-zone information, journal-location facts and reviewed relocation, complete SQLite backup, analytical CSV export, tag maintenance, search repair and shortcuts. Keep ordinary controls visible without scrolling at normal text sizes and the supported minimum. Use a compact paired layout, then a single column or wrapped tool actions where needed. Unusually long paths, notices and enlarged fonts may scroll without clipping content or shrinking text below the shared scale.

Each tool's latest result remains next to that tool and is selectable during the visit. Leaving Settings clears transient receipts. The canonical last-successful-backup fact remains independent. Paths, warnings and failures stay available for inspection. Display date order applies to date readouts, pickers and visible dated receipts without rerunning the action. The identity-scoped options are **YYYY-MM-DD** (initial), **DD-MM-YYYY** and **MM-DD-YYYY**. Windows remains the time-zone source and Settings shows its name and current offset. Ordinary reading may omit repeated offsets. Exact forms, consequential confirmations and documentary reports retain the needed offset/DST cues. Date presentation changes no stored value, user prose, exported date, CLI output or filename.

### 34.7 Feedback and nonblocking status notifications

Routine successful actions may show a brief plain-text acknowledgement near the affected workspace. Preserve unique facts in the refreshed committed view or history. Announce notifications accessibly, keep them from reflowing the page or covering a necessary dialog, and let the user read or dismiss them. Do not accumulate a notification log. Keep actionable failures and recovery information available until the appropriate retry, dismissal or exit. Draft errors stay beside the relevant values and preserve input. Confirm historical, terminal and destructive actions as required by their workflows without making an unsafe confirmation the default focused action.

### 34.8 Responsiveness and presentation preferences

The supported minimum is 760 × 520 logical pixels. Controls remain reachable, and long user text, complete dates, exact numbers, long units, histories, and exceptional results wrap or scroll safely. No horizontal clipping, stale-height gaps, inaccessible primary actions or surprise movement of persistent controls is acceptable. Maintain label height and readability during resize, palette and font changes. Use native font and logical metrics and verify at common Windows scales. Preserve the current reading and focus context across same-scope refresh and appearance changes.

Retain safe normal geometry and maximized state per identity, with a usable default if a saved placement no longer meaningfully intersects an available screen. Never restore minimized or unreachable geometry. Presentation preferences are excluded from search, CSV and SQLite backup. Clearing them leaves the journal location and canonical history intact. A fresh session starts with default transient retrieval/report state and never restores unfinished drafts, focus, scroll positions, dialogs or navigation history from an earlier process.

### 34.9 Keyboard and accessibility contract

All essential actions and facts have stable, meaningful accessible names or text equivalents. Preserve logical tab order, clear visible focus, useful source returns and deliberate keyboard activation. No essential action or interpretation depends solely on hover, color, icon, motion or chart geometry. Give native modals and text editing priority. Escape closes or cancels where safe. Focus returns to a useful initiating control or current result.

**Ctrl+N** opens New Prediction from Journal, Detail or Performance, and retains an already active creation task. **Ctrl+F** focuses Search only in Journal. **Ctrl+,** opens eligible Settings. No global shortcut submits a record or triggers terminal or destructive work. The local **Ctrl+Enter** form shortcut, including keypad Enter, activates the current enabled primary action while typing in an active Prediction editor. Disabled, read-only, hidden or background controls cannot submit, and held-key repeat cannot save twice. Ordinary Enter remains a newline in multiline fields. The shortcut uses the existing validation, review, stale/error handling and confirmation. Document controls in Settings and button help.

## 35. Adaptive forecasting contract

### 35.1 Forecasts and required inputs

An Adaptive forecast concerns meaningful uncertainty whose outcome will become knowable later. Binary asks a Yes/No question and records a whole-number Yes probability from 0% through 100%. Numeric asks about one scalar quantity, with a defined unit, precision, value constraint and five ordered percentiles. Both types require a Question and exact immutable Deadline. Background, rationale, Resolution Criteria, Expected Resolution and tags are optional. Preserve the selected contract and initial forecast atomically. Binary and Numeric share lifecycle semantics but use different scoring rules.

### 35.2 Admissible questions and intervention policies

Reckonsolve trains calibrated observational judgment. Choose a personally relevant or interesting question that is meaningfully uncertain and objectively resolvable. Consider which realistic discretionary actions after the forecast could materially change the outcome and whether seeing the forecast could turn it into a goal or change behavior. Prefer forecasting consequences after the major choices have been made or fixed. Judge realistically available control in normal life.

| Classification | Meaning |
| --- | --- |
| A, Observational | Little meaningful discretionary control remains after commitment. |
| B, Policy-conditioned | Realistic influence remains, and a clear behavioral policy chosen before commitment can hold it fixed. |
| C, Inadmissible | The result primarily measures future agency, compliance with a goal, self-control or a manipulable outcome. |

These are user judgments. There is no A/B/C field, scoring split, filter or attestation. The desktop creation form requires no prose or commitment-guidance expander. The CLI can offer optional guidance. See the [forecasting guide](guides/forecasting-guide.md#before-saving).

For a policy-conditioned question, write a realistic policy in objective behavioral terms covering material channels of influence and permitted ordinary interaction. For Adaptive, record it as a labeled part of Resolution Criteria. The policy is part of the question's meaning and is fixed after commitment. If real life calls for intervening, act accordingly. A material policy breach makes the Prediction Invalid. No separate Intervention Policy field or automated breach detector is provided. Changed targets, policies, sources, units, measurement/scoring windows or conventions cannot be imposed retroactively. Resolve against the original meaning where possible, or preserve the original as Invalid and start a new question. Personal forecasting guidance may evolve without retroactively relabeling or rescoring earlier records. The observational principles also apply to [One-Shot](#361-purpose-admission-and-boundaries).

<a name="353-durable-model-and-cohort-identity"></a>

### Supported Adaptive identities

Adaptive Binary uses a standing probability trajectory. Adaptive Numeric uses complete five-quantile revisions. Both dispatch from their stored forecast-model and scoring-contract identities under the closed [contract matrix](#supported-contracts-and-refusal). The stored Adaptive mode key is `deadline`. No app version, metadata token or table population substitutes for a validated identity.

### 35.4 Shared exact forecasting-window and resolution-time contract

| Symbol | Meaning |
| --- | --- |
| $t_0$ | Immutable system commit instant of the initial forecast |
| $T$ | Immutable exact Forecast Deadline |
| $R$ | Current effective resolution instant |
| $C$ | Scoring cutoff, $\min(R,T)$ |

#### Forecast Deadline

Commit $T$ with the initial forecast as a single time-zone-aware instant stored in canonical UTC. It must be strictly later than $t_0$. The forecasting window is $[t_0,T)$. At $T$ an otherwise nonterminal Prediction is Locked. Forecast revisions and Reviews stop. Journal, Resolution and Invalidation remain available according to their own eligibility.

The desktop Deadline picker starts unset. Its **End of today**, **End of tomorrow**, **7 days** and **30 days** shortcuts choose 23:59:00 on the local calendar date 0, 1, 7 or 30 days from the click. **Custom…** provides editable date/time fields with a visible initial 23:59 local choice on the current day if unset. Desktop input uses minute precision and zero seconds. Shortcuts are conveniences. Choose an appropriate forecasting window before knowing the outcome. Avoid a horizon chosen for a preferred score or an unnecessarily short or distant cutoff. Show the selected date/time and its offset context during exact entry. Type changes preserve the draft Deadline and successful creation resets it.

Resolve local entry with the system zone rules for the selected date. Reject a nonexistent local time without moving it, and require an explicit offset choice for repeated local time. An override accepts another explicit UTC offset. Invalid and expired inputs remain visible for correction. Validate the future Deadline at transaction time. The CLI accepts an exact ISO timestamp with a UTC offset. Edit Details exposes the saved Deadline as immutable context.

#### Expected Resolution

Expected Resolution is optional editable date-only planning metadata. It describes when the answer may become knowable and can make a nonterminal Adaptive Prediction Ready to Resolve after its date passes. It never changes the Deadline, effective or recorded time, lifecycle locking, scoring or eligible observations.

#### Revision timing

Revisions use the app's exact commit-time clock. Every revision must be strictly later than the previous revision and strictly before the Deadline. Reviews also stop at the Deadline. Clock regression or stale context rejects the write without inventing elapsed time, reordering history or manufacturing a revision.

#### Effective resolution and recorded-at

The user enters $R$, the earliest defensible exact instant when the outcome was fixed and ascertainable under the committed criteria and source. Use an objective source's defensible time when available. The app records the immutable system time when the Resolution is written. Effective time cannot be later than the original recorded-at, including after correction. Use recording time only if the answer became knowable then. Delayed entry does not change the scoring cutoff. A forecast at or after $C$ remains inspectable history and is ineligible for scoring. When $R \le t_0$, preserve the Resolution and explain why it yields neither a score nor a calibration observation.

### 35.5 Binary standing forecasts and Trajectory Brier

For probability $p$ on the zero-to-one scale and outcome $y$ equal to 0 or 1, ordinary loss is $\operatorname{Brier}(p,y)=(p-y)^2$. An eligible trajectory uses each forecast committed strictly before $C$. Its probability stands from its commit until the next scoring-eligible revision or $C$. Use exact elapsed durations of normalized instants, including subday and subsecond changes. Journals, Reviews, metadata and Definition edits, terminal text and Postmortems never split or weight the path.

For each eligible forecast segment $i$ with duration $d_i$ and probability $p_i$, and neutral duration $d_{\text{neutral}}=T-C$, compute

$$
\operatorname{Brier}_{\text{trajectory}}
=
\frac{\sum_i d_i\,\operatorname{Brier}(p_i,y)+0.25\,d_{\text{neutral}}}{T-t_0}.
$$

Lower is better on the ordinary zero-to-one Brier scale. Only early resolution adds a neutral interval. Its loss of 0.25 preserves the originally planned denominator without creating a forecast or a 50% calibration observation. At or after the Deadline, the standing loss accounts for the original window, with no neutral or post-deadline time. Each eligible Prediction has equal aggregate weight regardless of window length.

### 35.6 Binary diagnostics, scorecards, and analytics

Trajectory Brier is the primary Adaptive Binary score. Initial Brier uses sequence one and Final Brier uses the last revision strictly before $C$. Hold-initial Trajectory Brier scores the original probability across the active portion with the same neutral duration and fixed denominator. Updating Gain equals hold-initial minus actual Trajectory Brier. Positive, zero and negative gain describe how the recorded updating path compared mechanically with holding the initial forecast. It does not establish a causal effect of updating. Active Forecast Fraction is $(C-t_0)/(T-t_0)$, displayed as Forecast Weight. Neutral Weight is its complement. These weights explain the score.

Adaptive Binary Performance shows eligible count and mean Trajectory Brier. Supporting diagnostics include Initial/Final Brier, hold-initial, Updating Gain and forecast/neutral fractions. Show [final-probability calibration](#364-individual-scores-and-separate-analytics) independently from the trajectory score. Each eligible Resolved Prediction contributes its one final eligible probability. No trajectory-weighted calibration, legacy Binary-final population or mixed-mode score means are produced.

### 35.7 Five-quantile Numeric model

Every Numeric forecast uses one nonblank immutable unit and an exact fixed decimal precision from zero through six places, with zero the default. Use a single well-defined scalar target. The Prediction selects immutable **Decimal / continuous-style** or **Whole-number** semantics. Whole-number values must be mathematically integral at the stored precision. Negative, zero and positive exact values are allowed under the supported bounds. Reject nonfinite numbers, off-precision values and invalid constraints without sorting or rounding.

Each complete statement holds q05, q25, q50, q75 and q95 in that nondecreasing order, with ties allowed. Show the outer 90% interval, median and inner 50% interval. The quantile levels are fixed. They do not come from a user-chosen confidence level. Every Adaptive revision appends a complete statement with optional rationale, immutable commit time and stable sequence. Review retains the current statement and Journal anchors to it. Both leave quantiles and scoring unchanged. One-Shot uses the same representation for its single forecast.

Where material, define the measurement, start/end, source, unit, inclusion rules, rounding or exceptional cases in the question and supporting criteria. That meaning and the unit, precision and value constraint cannot be changed after a forecast is committed.

### 35.8 Numeric scoring selection and WIS

For eligible Adaptive Numeric records, select the last complete revision strictly before $C$. A revision at the cutoff is excluded. There is no trajectory component, neutral loss or post-resolution contribution. The authoritative scoring selection derives from immutable forecast times, $T$ and latest effective $R$. The revision captured during a terminal operation is audit context and cannot override scoring selection.

For realized value $y$, interval bounds $L$ and $U$, and tail probability $\alpha$, compute

$$
\operatorname{IS}_{\alpha}(L,U;y)
=
(U-L)+\frac{2}{\alpha}\max(0,L-y)+\frac{2}{\alpha}\max(0,y-U).
$$

The exact five-quantile Weighted Interval Score is

$$
\operatorname{WIS}
=
\frac{
0.5\lvert y-q_{50}\rvert
+0.25\operatorname{IS}_{0.50}(q_{25},q_{75};y)
+0.05\operatorname{IS}_{0.10}(q_{05},q_{95};y)
}{2.5}.
$$

The fixed weights give the same value as the mean of the associated five quantile scores. An answer on an interval endpoint has zero outside penalty. Use exact stored quantities and keep the score in the target's unit and scale. Display low-is-better WIS, median absolute error and signed miss, interval widths and answer location, and on request the outside miss distance/direction, interval scores and their weighted contributions. Effective scoring corrections are visible.

Initial WIS uses sequence one. Final WIS uses the eligible revision. Delta WIS is Initial minus Final, with positive meaning lower loss on the final revision. These comparisons are for one Prediction. Across Predictions report eligible counts and direction, including better, equal and worse on revised resolved pairs. Distinguish those from unrevised baselines. Never pool raw WIS, Delta, median error or interval width across unlike questions even when a unit label matches. One-Shot has no comparison across revisions.

### 35.9 Numeric calibration and implied-distribution presentation

Each eligible resolved Numeric Prediction contributes one comparison between its scoring forecast and effective actual value. Keep mode and value-constraint populations separate. Provide the five nominal percentile levels, central 50% and 90% below/inside/above balances with inclusive endpoints, and median balance. Continuous-style plots compare the nominal levels with the observed fraction $y\le q_\tau$ and include a reference diagonal. Whole-number calibration reports both $y<q_\tau$ and $y\le q_\tau$ frequencies so ties remain visible. A closed interval's coverage may exceed nominal where ties carry probability mass. The whole-number tie band does not denote sampling uncertainty. Show pointwise Wilson uncertainty for displayed proportions, counts and text alternatives. An empty group has no invented rate or bound.

The central CDF joins adjacent distinct elicited quantiles with piecewise-linear interpolation in cumulative-probability space. Repeated adjacent values form vertical jumps, including fully tied forecasts. Keep elicited markers visually distinct from interpolation. Leave the outer tails unspecified and preserve exact text descriptions. No interpolated point enters WIS, calibration, stored history or CSV. Current Adaptive Detail can show the latest committed central distribution with a clear latest-versus-scored distinction. All saved revisions remain available in text.

### 35.10 Creation, Detail, lifecycle, and correction workflows

Open Adaptive Predictions can receive revisions, Reviews, new Journals or a terminal decision. Locked retains Journals and terminal decisions. Resolved and Invalid retain complete histories but take no new forecast activity. Both forms and CLI use the same eligibility and exact numeric/time validation. A new Resolution records a Yes/No answer or exact realized value, the effective resolution instant, and optional factual notes and reflection. It commits atomically with its immutable app-recorded time and model-appropriate anchor.

One confirmed Adaptive correction can change the effective outcome or actual value, effective time, Resolution notes and/or Postmortem. Changing an outcome, value or effective time requires a nonblank explanation. Retain complete audited before/after facts, changed-field flags, correction order, reason and correction time. Recompute from the immutable forecasts and latest effective facts while preserving the recorded-at instant and excluded history. A corrected $R$ may change the scored revision or make the record unscored. Use the Definition workflow for meaning-preserving Question or criteria clarification, and the separate dedicated Postmortem operation for the reflection-only path.

<a name="3511-archive-search-saved-views-dashboard-and-cli"></a>

### Adaptive retrieval and terminal context

Journal and CLI expose the model-appropriate preview under [Section 33](#33-retrieval-and-organization-contract). Adaptive Detail exposes exact Deadline, latest committed and scored forecasts, the full causal timeline and relevant charts with readable equivalents. For terminal records retain effective and original recorded time, audited corrections, revised and excluded forecasts and the explicit no-score reason if applicable. The CLI uses the same exact facts and retains the offset-bearing time when showing the record.

## 36. One-Shot Prediction contract

### 36.1 Purpose, admission, and boundaries

A One-Shot is one final probabilistic judgment committed before checking an answer that already exists. Use a clear observation, lookup or measurement and ordinarily check it soon afterward. Here, reveal means first checking the answer. The underlying fact may predate the guess. The user may draft privately and record only the final probability or five percentiles. Choose the answer convention before looking and use optional Background for context and how the answer will be checked. One-Shot does not extend to still-evolving future events, and “soon” imposes no scoring or elapsed-time threshold. Follow the observational principles in [Section 35.2](#352-admissible-questions-and-intervention-policies). A material target, threshold, source, unit or method change is a different question, even after seeing the answer. See the [One-Shot forecasting rules](guides/forecasting-guide.md#one-shot-forecasting-rules).

### 36.2 Durable model, recorded history, and time

One-Shot has distinct immutable Binary and Numeric contracts. Binary records one whole-number Yes probability from 0% through 100%. Numeric records one distribution under [Section 35.7](#357-five-quantile-numeric-model). There is no Deadline, ordinary revision, Forecast Review, Adaptive cutoff or trajectory. Edits to a draft before initial commit create no revisions.

Reckonsolve records its own immutable forecast-entry instant and an answer-entry instant when the answer is saved. User-reported forecast and reveal times are optional documentary date and wall-clock minutes with approximation and optional explicit offset as supplied. Keep those distinct from app-recorded instants and state visibly which came from the user. Permit missing or equal-minute reports and preserve documentary values through repeated or nonexistent local times. Never invent ordering by adding seconds, convert a wall minute into a falsely exact UTC event, or backdate the app's own recording time. Neither app nor documentary times affect eligibility, cutoff, score or weight. The user supplies the forecast made before reveal. The app requires no uploaded evidence, external verification or clock precision.

The supported entry paths save the original forecast and included answer atomically, or commit the forecast while Answer Pending and record the first answer later. Both preserve one immutable original forecast and one original answer when present. A later entry of an external exercise does not claim that the app observed its commitment. Failed creation, first answer or correction leaves no partial history separately visible.

**Correct Transcription** is an audited repair of the app's copy of the forecast, answer, reported time or other eligible snapshot facts. It is available for eligible saved One-Shots, including after answering. Append a complete validated before/after snapshot with sequence, immutable app time, action and optional note. Preserve originals, all corrections and the existing canonical times. Recheck the reviewed context and current facts at save. Recompute effective facts deterministically. A correction made before the first answer cannot erase the original answer entered later. Correction never supplies a new original forecast or redefines what was predicted. Question and existing Resolution Criteria clarifications use protected Definition history.

Schema 21 gives each snapshot the immutable `source_action` value `transcription` or `postmortem`. Existing rows retain the default `transcription` and no earlier intent is inferred. Correct Transcription uses `transcription`. Only the dedicated, version-checked reflection operation on an eligible answered Prediction can record `postmortem`. It changes only reflection and preserves the complete forecast, answer, reported times and other snapshot facts. Only a blank-to-nonblank Postmortem transition through the dedicated operation can advance Last active. Reflection edits, clears and transcription repairs do not. Both provenance types remain in backup, corrected history, CLI readout as applicable and the format-6 correction export.

### 36.3 Creation, Detail, and lifecycle

The tailored form requires Question and the type-appropriate forecast, including Numeric unit, precision and constraint. Reported times and the answer are optional. The form shows **Background**, **Rationale** and **Tags**, in order, after the optional forecast-time controls and before **Include the answer now**. It has no Adaptive Deadline, Expected Resolution, new Resolution Criteria or More Details field group. Existing criteria remain separately readable and audited where applicable. The Question prompt asks what was predicted. Rationale asks what led to the forecast. Show no live score or score-driven suggestion before Save.

**Record date and time** enables an optional calendar field and a segmented hours/minutes/AM or PM field. On first enable use today's date and current local minute as visible draft values. Hour and minute entry stays in its segment until Tab for a valid one- or two-digit entry. Preserve back-tab, mouse replacement and arrow-key adjustment, bounded invalid segment handling and correct noon/midnight. Dates show a complete four-digit year. Approximation and offset remain optional, and unset reporting controls create no report.

Answer Pending uses the existing nonterminal lifecycle. It allows Add Answer, Journal, permitted metadata work and Invalidation, subject to their normal eligibility. Add Answer shows one focused dialog with a visible terminal consequence and one deliberate final save. An answered record becomes Resolved and follows the shared reflection, Skip and correction rules. Invalid records preserve their facts and have no score. One-Shot Detail omits Adaptive updating, revision, Review and Deadline vocabulary and controls.

Keep the effective forecast visible, with clear Answer Pending, Resolved or Invalid context. In answered **Results**, emphasize the separate **Checked Answer** above the full-width individual Brier or WIS scorecard. The Numeric interval can include a gold answer marker and expand its display scale to fit an outside answer while leaving the forecast bands unchanged. Keep exact values, the legend and accessible answer text. Pending Results omit the empty answer and score block. Numeric **Score Breakdown** distinguishes weighted contributions, median error and the raw 50% and 90% interval terms. Invalid shows its recorded reason and Not scored.

Later reflection is inline beneath Results, followed by a visible ruled Journal Entries section. Preserve Postmortem Skip and its date, with later Write Postmortem reachable through More, and retain the original skip status after a later reflection. Show Journal text and correction history under the shared anchor and original-position rules. Overview leads with any saved Resolution Criteria, then available Background, Rationale and other context. Compact audit disclosures group Reported by You, Recorded by Reckonsolve and applicable Numeric definition. Originals & Corrections shows complete original facts and each action, date, changed fields and before/after values. Keep optional notes, complete recorded snapshots, exact source navigation and readable wrapping prose available. **Correct Transcription** is a focused editing and review dialog reached through More.

### 36.4 Individual scores and separate analytics

Use one effective forecast and answer per eligible Resolved Prediction. One-Shot Binary uses $\operatorname{Brier}(p,y)=(p-y)^2$. One-Shot Numeric uses the same exact five-quantile [WIS](#358-numeric-scoring-selection-and-wis). There is no trajectory time weight, neutral truncation, hold-initial counterfactual, updating gain, initial/final comparison or cutoff selection. Unanswered and Invalid records contribute no observations. Adding the answer later or including it at creation has the same scoring meaning. Corrections replace the effective observation while retaining the earlier audit facts.

The One-Shot Binary section shows count, ordinary mean Brier and probability calibration. Binary calibration in either mode uses whole-percent bins 0–9%, 10–19%, through 90–100%. For each populated bin show count, mean forecast, observed Yes frequency and a pointwise 95% Wilson interval for that frequency. The interval describes observed frequency. Empty bins have no means or bounds. One-Shot Numeric uses the same five-level, interval and median [calibration](#359-numeric-calibration-and-implied-distribution-presentation), including ties, separate value constraints, exact-unit scope, counts and uncertainty. Its WIS remains an individual score. Mode populations never share a score or calibration denominator. No phone-note versus in-app split is required. The user guide explains how selective entry and small samples affect interpretation.

### 36.5 Retrieval, interfaces, compatibility, and portability

One-Shot participates in Journal views, tag management, search, backup and export. Retrieval uses its effective forecast and current answer with explicit correction provenance. Search retains immutable rationale and correction notes and applies the same effective and superseded text rules. Date filters and lifecycle views never fabricate Adaptive timing facts. Answered records enter Needs Postmortem exactly under the shared completion rule.

The CLI can create either One-Shot type with an optional included answer and can add a later answer using `resolve`. `list`, `search` and `show` dispatch through the same stored identities as the desktop. `revise` and `review` are unavailable. Correction and metadata writes remain desktop-only. Schema 19 preserves One-Shot originals, documentary facts and snapshot replay. Schema 21 and CSV format 6 retain explicit correction provenance. See [Section 37](#37-storage-compatibility-and-recovery).

## 37. Storage, compatibility, and recovery

<a name="388-compatibility-recovery-and-retained-interfaces"></a>

### Supported contracts and refusal

| Mode | Forecast type | Stored forecast-model identity | Stored scoring-contract identity |
| --- | --- | --- | --- |
| Adaptive | Binary | `binary-trajectory-v1` | `binary-trajectory-brier-v1` |
| Adaptive | Numeric | `numeric-quantiles-5-v2` | `numeric-wis-v1` |
| One-Shot | Binary | `binary-one-shot-v1` | `binary-one-shot-brier-v1` |
| One-Shot | Numeric | `numeric-one-shot-5-v1` | `numeric-one-shot-wis-v1` |

The canonical mode keys are `deadline` and `one_shot`. **Adaptive** is the display name for the existing `deadline` mode, with `--mode adaptive` preferred and `--mode deadline` a supported CLI alias. Mode, model and scoring identity are distinct from the metadata concurrency token. Select validation, anchor, lifecycle, scoring and rendering behavior only from verified stored identities. Creation offers only the four supported pairs.

Refuse the entire archive if it contains any retired Binary-final (`binary-final-v1`) or interval-v1 Numeric (`numeric-interval-v1`) Prediction, even when valid records exist alongside it or the retired record is terminal. Also refuse missing, unknown or mismatched identities, unsupported schema, malformed migration history or other malformed contract facts. Apply the same preflight to both interfaces and supported paths involving ordinary reads and writes, migration, repair, backup, export, relocation and restored backups. Fail before mutating the refused input. Do not partially load, infer missing facts, convert, delete, replace or rewrite retired history. Keep the original available for a compatible earlier build. An unsupported archive cannot be made supported by restoring it under another filename or identity directory.

### Ordered migrations and supported upgrade paths

Use an ordered, history-validated, transactional and foreign-key checked migration registry. Applied migrations 1–20 and all other applied migration definitions are immutable. Keep the shared tables, anchors and historical SQL needed for supported persistence. Their presence does not restore retired runtime features.

| Schema | Contract history |
| --- | --- |
| 16 | Durable model/scoring pairs and prospective exact times |
| 17 | Trajectory terminal correction and read integration |
| 18 | Complete exact five-quantile Numeric revisions and model-appropriate anchors |
| 19 | One-Shot originals, reports and complete correction replay |
| 20 | Historical nullable Saved View mode |
| 21 | Reviewed retirement of Saved View configurations and explicit One-Shot correction `source_action` |
| 22 (unreleased) | Preserve issued Prediction and tag IDs after deletion under [ADR 0024](decisions/0024-preserve-issued-identities.md) |

Fresh profiles and recognized supported archives must open. Preserve the staged supported schema-16 and schema-17 Binary paths and supported schema-18, -19 and -20 upgrades. Every supported upgrade preserves Prediction identity, exact Deadline, revisions, Reviews, Journals and body history, Definition snapshots, terminal history, reflection completions, tags and unrelated settings. Use the validated scoring rules and deterministic derived search after upgrade. Preserve histories without backfill guesses. Compatibility is established from data and recognized migrations, not the package version on the old executable or a filename.

### Schema 21 and Saved View retirement

Saved Views no longer appear in the desktop, CLI, tag management or active SQLite persistence. Preserve existing configurations only in the verified pre-upgrade recovery copy. Do not replace them with another named-query feature. A supported upgrade excludes older and current writers, revalidates from the protected connection, and creates a verified complete SQLite image, including committed WAL pages, before changing the journal. Enforce persistent writer guards so a process opened on the old contract cannot resume writes after commit.

If Saved View configurations exist, show what will retire, the count and recovery location, and require explicit confirmation in the updated desktop. The CLI directs review-dependent upgrades to the desktop. With no configurations the supported upgrade does not require that review. Cancellation or protection, review or migration failure leaves the active schema and configurations intact. A verified recovery copy may remain. Retire only feature-owned configuration data and objects with the ordered migration, and preserve the other canonical data. Confirm expected upgrade exclusion, rollback, interruption safety and unchanged facts. See [ADR 0022](decisions/0022-reviewed-journal-upgrades-and-writer-guards.md).

A supported older backup follows the same policy when restored. Leave input backups intact. A pre-upgrade image recovers its earlier state with a compatible build. It contains no later writes. There is no automatic downgrade or merging of divergent histories.

### Identities and active location

| Identity | Desktop and CLI | Fixed bootstrap and original default |
| --- | --- | --- |
| Stable | `reckonsolve` and `reckonsolve-cli` / `rsc` | `%LOCALAPPDATA%\Reckonsolve` |
| Development | `reckonsolve-dev` and `reckonsolve-cli-dev` / `rscd` | `%LOCALAPPDATA%\Reckonsolve Dev` |

Each fixed bootstrap originally houses `reckonsolve.sqlite3` and retains its identity, location and move records and presentation preferences. Choose identity before resolving the database. Matching GUI and CLI resolve one authoritative path, including after relocation. They do not copy, share or fall back across identities. Managed existing files must have recognized migration history and open without creation rights. Only a genuinely new uninitialized default profile may create a missing database. Missing, inaccessible, unrelated or malformed configured files, invalid locator or ownership, conflicts and pending moves fail visibly without manufacturing an empty replacement. Tests may inject an explicit disposable database or an entirely disposable managed bootstrap. Clearing presentation settings must not remove authority over the active journal.

### Journal relocation and interrupted moves

**Choose folder…** in Settings proposes a move of the complete existing active journal to an unused, unsynchronized folder on a local fixed NTFS volume. Identify the current path, destination and recovery location in the review. **Move and restart** is a separate confirmed action. Reject unsafe aliases including reparse paths and hard-linked journals, unsupported or unavailable volumes, known sync locations, ownership or reservation conflicts and existing journals or retired-location notices. The user must avoid other synchronization services the app cannot identify. Do not overwrite unrelated files, move other backups/exports, mix identities, switch to a different journal or import a database through this workflow.

Ordinary concurrent use relies on an identity-scoped shared access lease. Relocation and recovery require exclusive authority and a native source write fence that excludes even an older already-open writable handle. Close or drain the moving app's own read workers and connection. If another process prevents safe movement, report it without forcing that process closed. Check a complete admitted SQLite image including WAL data, make a distinct verified recovery copy, and verify destination equivalence before protecting the source. The source remains authoritative on failure before persistent protection. Cancel before movement changes no location.

Persist the move phase and old-path notice before persistent read-only protection and retirement of the old header. There must be no missing-path window or writable old journal after the switch. Protection must exclude legacy writes even when a WAL exists. Use recoverable phase ordering for the file and locator changes. Do not report success until the shared resolver reopens and verifies the intended journal under the same identity. Recreate a fresh Journal workspace, preserving fixed appearance, date and geometry preferences while discarding transient views, results and drafts. The move recovery copy is separate from Last successful backup.

An interrupted move blocks ordinary GUI/CLI opening until explicit recovery. The updated desktop offers **Keep current location** before persistent source protection. It verifies the authoritative source and retains any later commits to it. After protection, **Verify and finish move** checks phase, paths, ownership, file identities, checksums, the complete destination and recovery copy, and continued old-path protection. It may retain a verified read-only original beside its notice. Do not remove protection temporarily, auto-select a competing copy or resume writes with uncertain authority. An unavailable or inconsistent record preserves the identified files and reports a recovery error. Keep verified recovery and ownership/location records until separately authorized cleanup. The [relocation ADR](decisions/0023-native-journal-relocation-and-recovery.md) specifies the mechanism and limits.

<a name="3512-persistence-migration-backup-and-export"></a>

### Backup, recovery and analytical export

SQLite backup is complete journal recovery. Use one checked complete SQLite image and verify the temporary artifact before atomic destination replacement. Preserve canonical history, stored settings, tag associations, recorded and reported times, reflections and provenance, and supported derived state. Verify migration history and verify or rebuild the projection on supported recovery. Failed backup preserves any previous destination. Only a successful explicit backup advances Last successful backup. The automatically protected upgrade/move copies and user-requested backup receipts have distinct roles. Bootstrap ownership and location metadata and `presentation.ini` remain host files with separate handling. Use the [user guide's recovery procedure](guides/user-guide.md#back-up-and-export).

**CSV format 6** produces one checked read snapshot as a relational ZIP with a data dictionary. Preserve the supported Adaptive format-4 file layouts, One-Shot files introduced in format 5 and all their established relations. Export the current tag associations, all supported forecast and scoring identities, exact deadlines, revision sequences/times, forecast quantities and constraints, original/effective terminal facts and distinct reported/recorded times, correction explanations, Journal/Definition history and Postmortem facts. Exact Numeric values retain the integer/precision representation. Keep separate `one_shot_original_facts.csv`, `one_shot_effective_facts.csv` and `one_shot_corrections.csv`. Snapshot effective facts are derived values and do not add observations. Corrections retain full before/after, sequence, note, recorded time and closed `source_action` provenance. Later original answers remain distinguishable from earlier corrections with no answer.

The dictionary describes nulls, keys, exact values, all four contracts, time interpretation, how to reconstruct the trajectory or select the eligible forecast, and later-answer replay. All file headers remain present for an empty database. Use deterministic quoted UTF-8 CSV and verified atomic ZIP replacement. A failed export preserves the destination. CSV excludes settings, retired configurations, presentation and location preferences, derived scores, CDF points, search-index rows and ranking data. CSV is analytical and cannot restore a journal or convert an unsupported archive.

## 38. Acceptance criteria

Use the appropriate focused checks for the affected behavior and the full milestone checks before closure. Tests, source or private-build smoke, timing runs and native walkthroughs use disposable data, controlled clocks where applicable and independent connections. Match evidence to the evaluated source, artifact and environment. Record human visual acceptance separately from offscreen Qt checks and simulated scaling. Follow the [development procedures](maintainer/development.md) and [release checklist](maintainer/release-checklist.md).

| Area | Required coverage |
| --- | --- |
| Shared operations and history | All four creation paths including an atomic included One-Shot answer and later Add Answer. Validate success, unchanged submission, cancellation, stale context, lock failure and rollback. Simultaneous reads and sequential writes must preserve facts and reviewed contexts across GUI, CLI and restart. Verify confirmed deletion only for the untouched eligible record, terminal finality, current and exact historical search, audit anchors and originals. |
| Adaptive timing | Validate exact future Deadline on commit, strict timestamp ordering, repeated/nonexistent local entries and deliberate offset override. Exercise before, at and after Deadline, effective-before-recorded entry, cutoffs including $R \le t_0$, and explained effective-time or value corrections. Show excluded revisions without scoring or modifying them. Check Expected Resolution's independent calendar meaning, unchanged-forecast Review and Journal-only activity. |
| Scoring and calibration | Verify exact Binary durations, fixed denominator, early-only neutral truncation, Initial/Final/hold/Updating Gain and forecast fraction. Verify both Numeric interval terms, WIS and its quantile-score equivalence, exact selection strictly before cutoff, no pooling of raw cross-question scores, ties and no fabricated tails. Check exact signed values, both Numeric value constraints and crossed rejection. Each resolved eligible record contributes once to its own population, including after One-Shot replay or an Adaptive correction. Verify missing, approximate and equal-minute One-Shot times, missing answers, empty and sparse populations, Wilson uncertainty and exact-unit scope. |
| Reflection, activity and retrieval | Exercise blank, skipped, cleared and re-added Postmortems in both types and modes. Compare Detail, Journal membership, sort, CLI and exact historical search through restart and independent connections. Verify source-action provenance and Last active ties. Apply the [relevance contract](#3310-search-quality-and-evaluation-contract). Test a large mixed corpus including the 2,000-record four-contract Journal fixture, long histories, result/count completeness, focus restoration, request coalescing and obsolete results, true empty, temporary failure, repair and global refusal. Record relevant request-to-display and save/return timings on the evaluated environment. |
| Compatibility and protection | Check clean profiles, supported schema-16/17 Binary and schema-18/19/20 upgrades, with and without Saved Views, including restored backups. Test confirmation/cancellation, protection, rollback, interrupt and stale-writer exclusion in WAL and rollback modes. Check old-reader/lock failure and histories preserved after successful upgrade. Refuse retired-only and mixed archives, missing, unknown or mismatched identities and unsupported or malformed storage before modification. |
| Backup, export and relocation | Verify complete SQLite backup and reopen, preserved destinations on failure, four-contract format-6 ZIP and dictionary, exact quantities, complete correction provenance and empty headers. Test native source exclusion against current and older writable handles, WAL, destination conflict/permissions/aliases/space, missing or unrelated files, cancellation and interruption at move stages. Verify the correct reopened journal, identity isolation, preserved verified recovery and old-path protection. |
| Desktop and accessibility | Check supported minimum and wider windows and the applicable 100%, 150% and 200% Windows scales. Exercise Light, Dark and Follow Windows, live appearance during entered work, safe preference and geometry failure, tab and keyboard-only operation, focus restoration, modal guards, long/selectable text, exact values and chart alternatives. Test detail with every applicable lifecycle, empty and failed results, read/write pane state, historical reveal, retained drafts, Back and allowed shortcuts. Use real Windows evidence for native acceptance. |
| Integrated journeys and delivery | Exercise search and matched history through a change in membership, revision draft and Overview through guarded Settings, Detail → Performance → Settings → Performance → the original Detail, and cancelled versus ordinary and answered creation landings. Include guarded close or task replacement, quiet acknowledgements and retained application or tool failures where affected. Verify database-free help/version, matching GUI/CLI identities and disposable installed-package or frozen delivery when evaluating those artifacts. |

## Release and contract history

The [changelog](../CHANGELOG.md) separates unreleased changes from published releases and the [archive index](archive/README.md) points to evaluated snapshots and their limitations. Published v0.8.0 used schema 20 and CSV format 5. The [specification through v0.8](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/product-spec-through-v0.8.md) contains the M1–M60 plans, including the [Adaptive milestones](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/product-spec-through-v0.8.md#3513-implementation-milestones) and [One-Shot milestones](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/product-spec-through-v0.8.md#366-proposed-implementation-milestones).

<a name="38-journal-centered-redesign-approved-future-requirements"></a>

### Journal-centered redesign history

The [earlier specification snapshot](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#38-journal-centered-redesign-approved-future-requirements) preserves the detailed approved scope and later refinements. The [candidate evidence](archive/releases/2026-11-13-redesign-readiness.md#final-candidate-review--2026-11-26), [final visual approval](archive/releases/2026-11-13-redesign-readiness.md#final-visual-approval--2026-11-27) and [verified source publication](archive/releases/2026-11-13-redesign-readiness.md#source-publication--2026-11-27) document distinct checkpoints. Their evidence retains its original source and environment limits.

<a name="3810-authorized-first-implementation-slice"></a>

- Journal and reviewed schema-21 upgrade. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3810-authorized-first-implementation-slice) and [walkthrough evidence](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-11-journal-workspace-review.md).

<a name="3811-authorized-second-implementation-slice"></a>

- New Prediction and Detail. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3811-authorized-second-implementation-slice) and [verification](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-11-prediction-detail-verification.md).

<a name="3812-authorized-third-implementation-slice"></a>

- Performance and Settings. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3812-authorized-third-implementation-slice) and [verification](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-12-performance-settings-verification.md).

<a name="3813-authorized-fourth-implementation-slice-journal-relocation"></a>

- Journal relocation. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3813-authorized-fourth-implementation-slice-journal-relocation) and [native recovery and walkthrough evidence](archive/releases/2026-11-12-journal-relocation-verification.md).

<a name="3814-authorized-final-integration-pass"></a>

- Final integration and readiness. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3814-authorized-final-integration-pass) and [integration verification](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-final-integration-verification.md).

<a name="3815-authorized-post-review-workspace-refinements"></a>

- Post-review workspace refinements. [Original scope](https://github.com/russluber/reckonsolve/blob/5051b2810389c9b7e33a08f48c9eeb7a0c4b70fa/docs/product-spec.md#3815-authorized-post-review-workspace-refinements) and [refinement evidence](https://github.com/russluber/reckonsolve/blob/d52f2d73de3df0912fd56a621ac7a6089ca70748/docs/archive/releases/2026-11-13-workspace-refinement-verification.md).

Completed work and archived proposals grant no authority to restore a retired model, remove personal data or start a new implementation.
