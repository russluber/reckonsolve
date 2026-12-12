# Redesign readiness — 2026-11-13

The [November 27 source publication](#source-publication--2026-11-27) records the
published v0.9.0 release. The [November 26 candidate review](#final-candidate-review--2026-11-26)
owns its technical verification and the November 27 final visual approval. The November 13 and
[November 19 candidate](#final-candidate-readiness--2026-11-19) records below
retain their evaluated source and artifact scope. Earlier pending/Unreleased
wording describes those dated stages.

The [November 28 committed-file data audit](#committed-file-data-audit--2026-11-28)
identified a runtime JSON marker missed by the publication review. Commit
`d31cad9` removed it from tracking on `main`. It remains in the published
v0.9.0 tag and earlier affected commits.

**Follow-up verified 2026-12-12.** GitHub's Privacy workflow passed on the
[detached-checkout repair](https://github.com/russluber/reckonsolve/actions/runs/46292443119),
the [reference-deletion repair](https://github.com/russluber/reckonsolve/actions/runs/46293668381)
and [commit `f67050a`](https://github.com/russluber/reckonsolve/actions/runs/48957639668).
The committed tree at `f67050a` also passed the local privacy check. These
checks cover their respective snapshots and scan boundaries. They do not
establish that older releases are free of exposure.

The subsequent [compact Journal entry refinement](2026-11-13-workspace-refinement-verification.md#compact-journal-entries--2026-11-19)
changes presentation after that candidate snapshot. Its focused/source/native checks
and pending human review have separate evidence. The full-suite/package results and
artifact hashes below apply to the earlier payload; they are not verification or
delivery artifacts for the later tuning. The later
[Detail save responsiveness repair](2026-11-13-workspace-refinement-verification.md#detail-save-responsiveness--2026-11-20)
also has separate focused/timing evidence and awaits human responsiveness review.

The [One-Shot Reading layout](2026-11-13-workspace-refinement-verification.md#one-shot-reading-layout--2026-11-20)
also has separate source/native evidence and pending human review. Refresh final
delivery artifacts for the eventual accepted source; the package identities below
remain historical evidence of their own payload.

This is an unreleased readiness record for public `e6690aa` plus the narrowly scoped
readiness corrections below. The user authorized readiness implementation/checks and
reported the latest saved refinements, including Settings → Performance, checked
with no remaining issues. The four earlier requested walkthroughs and combined
journeys retain their reported acceptance. No actual Windows scaling percentage was
supplied; this is scoped human acceptance, not a complete device/accessibility matrix.

## Scope and corrections

The implementation remains the four closed forecasting/scoring contracts under
schema 21, search projection 3 and analytical CSV 6. Applied migrations, scoring,
history, data boundaries and dependencies were not changed. Corrections align CLI
export help, a verification diagnostic and the forecasting guide with format 6, and
clarify default versus relocated active paths. The ordinary-use procedure now derives
runtime constraints from `uv.lock` rather than assuming an unconstrained tool install
selects the tested dependencies. No new feature or visual treatment was introduced.

The latest UI acceptance therefore applies to the unchanged visual implementation.
The [controlled adoption procedure](../../guides/user-guide.md#adopt-the-redesigned-source)
is prepared for review. Personal backup/update/restore operations, installed-tool
replacement, frozen executable publication, version/tag changes, merge and Git
publication remain separately authorized work.

## Source and search checks

- Focused CLI, transfer, upgrade, relocation, package and compatibility-smoke checks:
  **137 passed in 60.96 seconds**. Export help now identifies format 6 and remains
  database-free. Existing cancellation/failure, writer exclusion, history and recovery
  cases remain meaningful verification of the current implementation.
- The standalone Adaptive search benchmark created 2,000 synthetic predictions and
  6,000 derived documents in 71.095 seconds. Five-repeat warm medians were 31.245 ms
  for one exact target, 169.763 ms for 2,000 broad results, 36.995 ms for an 80-result
  tag cohort and 55.671 ms for no result. Every expected count/rank was complete.
  These are shared retrieval measurements, not mixed-mode Journal paint latency or
  proof that the earlier automatic-search budget passed. Enter/Search remains selected.

## Isolated source-package installation

Built a source distribution and pure-Python wheel, verifying all 166 application
files against the checkout. Both artifacts excluded private notes, tests, environments,
caches and runtime data; the wheel included resources and license/notices. An isolated
tool install used explicit build-local `UV_TOOL_DIR`/`UV_TOOL_BIN_DIR`, Python 3.13.5
and the four runtime distributions pinned to 6.11.1 by the exported lock constraints.
All six GUI/CLI entry points were installed inside that disposable boundary.

The installed package was loaded from its wheel location, without the source tree
on its import path. Its shared delivery smoke exercised all four contracts, staged
supported upgrade, originals/corrections, scoring, search repair, refusal before
mutation, complete backup/reopen, CSV 6 and restart. It passed in separate processes
at Qt factors 1, 1.5 and 2. Light/Dark Journal, Performance and Settings captures at
1200 × 900 and the 760 × 520 logical minimum retained the toolbar controls. These are
offscreen Qt-scale probes; they do not certify actual Windows scaling, input methods
or every device. The standalone CLI version/export-help entry points also passed.
This is wheel/source-package evidence, not a new frozen executable validation.

## Recovery with the previous compatible build

A read-only comparison found all 118 installed application files matched public
`5f92ac0`. A separate rollback wheel was built from that Git snapshot and installed
only into another disposable tool directory. Neither the real installation nor a
stable/development personal database was opened or changed.

The previous-build delivery smoke produced a supported schema-20 four-contract
journal and complete backup. The candidate upgraded it to 21 after a synthetic review
of two Saved Views. Across 25 protected tables, all previous columns and rows were
preserved; only the selected retirement/provenance transition was admitted. Its
verified pre-upgrade recovery reopened in the previous build at schema 20 and matched
the original protected facts. That build also refused the upgraded active journal
without changing its bytes. This proves the prepared recovery route on disposable
data; it does not make reinstalling older code a downgrade of a live schema-21 journal.
Later work requires its own current backup and is absent from the older recovery copy.

## Handoff and limits

The accepted app and the technical results below support a separately reviewed
controlled adoption step. Keep the candidate/rollback artifacts,
constraints and personal recovery backups distinct. The existing source package still
reports 0.8.0, as does the older installed build; source/artifact identity matters.
No next release version was selected. Installation, personal-data movement or cleanup,
version/tag/merge and publication were not performed.

Generated artifacts, manifests, scripts, logs, screenshots and disposable journals
remain ignored under `build/ux-readiness/`. They are evidence inputs, not public assets
or build dependencies. Private decisions remain in their separate ignored repository.

## Final verification

The final source suite passed **1,281 tests in 504.26 seconds**, with zero failures,
errors or skips. Locked offline environment sync, Ruff check/format, both documentation
checks and both whitespace checks passed. Preservation checks retained all 66 J IDs,
42 R IDs and both withdrawals, unchanged reference assets, protected lower layers,
migrations/dependencies and ignored private notes.

After documentation alignment, the final wheel was rebuilt and checked against all
166 application files and the current README metadata. Fresh isolated final-wheel
and direct-source tool installations repeated the delivery smoke successfully. The
earlier three Qt-scale probes used the identical application payload; only README
metadata changed in the final rebuilt wheel. No source/runtime test result is claimed
for untested later code. Representative scaled Settings and final-wheel Journal
captures were inspected. The ordinary-use source-install flags and automatic creation
of the exported constraints directory were executed in the disposable boundary.

| Artifact | SHA-256 |
| --- | --- |
| Final candidate wheel | `b5319a08bdb83dd5117466810b9a97bacd2f52cbfdabfaf908309b911816a3fb` |
| Final source distribution | `259b0f2d373bf3ba2d0b290b8c956342f073ac87073a87509c877fc240c70c77` |
| Previous-code rollback wheel | `bc2fb9c1fc7d951120d37e59b229c9c3987451277a50b022eead7e62a071eb76` |

The controlled adoption procedure is ready for a separate installation/data decision.
No normal tool directory, personal database, package version/tag, branch merge or
publication was changed. The user owns the public/private checkpoint commits.

Final documentation checks covered 355 public and 292 private local links, with no
errors. The preservation audit verified 95 current public-reference mirrors and all
stable identifiers/withdrawals. Both Git indexes remain untouched by the agent.

## Final candidate readiness — 2026-11-19

The user reported saving the focused New Prediction checkpoint. Public `c417fd4`
and the separate private checkpoint were observed clean before this continuation.
The user authorized the proposed whole-app review, fresh verification, bounded
repairs and release-handoff preparation, then explicitly selected **0.9.0 package
metadata with the changelog still Unreleased**. Final human visual approval, normal
installed-tool replacement, personal-data operations, merge/tag and publication
remain separate. The user subsequently reserved **all Git commands**, including
read-only inspection; none were run after that instruction. No final Git status,
diff/index or remote-state audit is claimed.

### Source verification and screen review

The fresh complete suite passed **1,325 tests**, zero failures/errors/skips, across
three disjoint groups: **808 in 337.83 seconds**, **496 in 371.19 seconds**, and
**21 isolated visual-system cases in 2.85 seconds**. A filesystem manifest verifies
all 110 test modules were included exactly once. Existing coverage includes exact
history/scoring, rollback/concurrency, supported upgrades/refusal, search/repair,
recovery/export, four-contract creation/Detail, draft/source navigation and report
state. Following the version-only update, another **71 CLI/package/delivery-smoke
cases passed in 14.11 seconds**. All 166 application files are byte-identical in
the earlier tested payload and final 0.9.0 wheel; package labels/metadata changed,
not application behavior. The full-suite run preceded that metadata-only update.

**444 current native offscreen captures** cover Journal, all four creation contracts,
14 available Detail contract/state combinations, contextual writing, Performance
and full-control Settings. Both palettes, ordinary/minimum logical geometry and Qt
factors 1/1.5/2 are represented. They check widths/centering, no horizontal overflow,
retained raw drafts and pane/report identity, reachable creation Save, compact
ordinary Settings without scrolling, disclosures/pinned scope and unchanged
canonical snapshots. Performance additionally covers intermediate widths. Agent
inspection of representative wide Light/Dark screens and scaled minimum Settings/
Performance found coherent framing, readable hierarchy and no blocking presentation
defect. Real Segoe UI was used. This is simulated native evidence, not physical
Windows scaling, accessibility/input certification or the user's final aesthetic
acceptance; individual earlier human reviews retain their own scope.

The standalone Adaptive search benchmark created 2,000 synthetic Predictions and
6,000 search documents in **35.759 seconds**. Five-repeat warm medians were
**31.079 ms** for one exact target, **160.850 ms** for 2,000 broad results,
**35.569 ms** for an 80-result tag cohort and **50.547 ms** for no result. All
expected counts/ranks passed. This benchmarks shared Adaptive retrieval, not mixed
Journal paint latency or the earlier unmet automatic-search budget; Enter/Search
remains selected.

### Delivery checks and demonstrated repair

The first private Windows build compiled but failed before app startup: PyInstaller
had collected an unrelated development tool's `icuuc.dll`. Its exports lacked all
20 unsuffixed ICU symbols required by Qt; Windows' system library provided them.
`tools/build_windows.ps1` now prepends Windows' system directory for dependency
discovery and restores the caller's search path in `finally`. No global environment,
Qt dependency, product workflow or application module changes. The repaired build
and a fresh build after the 0.9.0 update both passed the relocated disposable frozen
smoke: staged supported Binary upgrade, four contracts, corrections/scoring, search
repair/refusal, complete backup/reopen, CSV 6 and restart. This is a private bundle,
not a public executable or installer.

Fresh 0.9.0 source/wheel artifacts match all **166 application files**, include
resources and licenses/notices and exclude private notes, tests, environments,
caches and runtime data. A build-local isolated wheel installation exposes all six
GUI/CLI entry points with the four runtime distributions locked to **6.11.1** on
Python **3.13.5**, Qt **6.11.1**, SQLite **3.47.1**. Loaded via its own interpreter
with isolated import paths, it passed the complete disposable delivery smoke and
both-theme ordinary/minimum toolbar checks. Its database-free CLI reports **0.9.0**
and `export-csv --help` identifies format 6. The actual normal installation and
personal databases were not opened or changed. The original November 13 old-build
recovery cycle above retains its historical scope; current upgrade/recovery evidence
comes from the full suite and fresh source/wheel/frozen smoke, not a new claim that
the old-wheel cycle was repeated.

| Final artifact | SHA-256 |
| --- | --- |
| 0.9.0 wheel | `63361ea222bd19c25d0a9d92ea2970120fde5b684d46ec4e8a6ae5d4f13e2790` |
| 0.9.0 source distribution | `5837c939c90174224a8be613fff43465883b21232df9707f7a9acc362618c3bc` |

Generated evidence remains under ignored `build/ux-final-readiness/`, with the
private bundle in `dist/` and relocated smoke under `build/private-smoke/`.
Package metadata is prepared, no release date is assigned, and the maintained
Unreleased changelog consolidates the final behavior rather than individual tuning
steps. These source/artifact checks are separate from human acceptance/publication.

### Final human handoff

Run `uv run python tools/run_visual_review.py integrated` from the checkout. In that
disposable window, compare Journal → New Prediction → Detail → Performance →
Settings in Light/Dark at your usual and a smaller window size. Include all four
forecasting contracts. Check hierarchy/spacing, complete labels/controls, framing
and ordinary Settings fit; expand a creation form and ensure Save remains reachable.
Report remaining concrete issues or explicit final visual approval, with actual
Windows scaling if known. Prior accepted forecasting journeys need no new design
vote. Version labels and technical checks alone do not close that human gate.

The user owns every Git command and any subsequent installation/release action.

**Documentation/preservation closure:** Locked offline sync and Ruff check/format
(320 files) passed. The existing link/anchor checking engine, invoked with explicit
filesystem discovery rather than its Git-based discovery, checked **361 public
links in 58 Markdown files** and **325 private links in five files**, zero errors.
Filesystem checks retained all 66 J identifiers, 42 R identifiers and both
withdrawals, verified **96 public-reference mirrors**, lower-layer import boundaries
and whitespace/conflict markers in affected documents/configuration/build files.
Reference assets were not edited. Git-based whitespace, status/index and tracking
checks were deliberately not rerun after the user's instruction. Final edits close
documentation/evidence only; application payloads and recorded artifact hashes remain.

## Final candidate review — 2026-11-26

The user authorized a bounded Detail consistency pass and fresh candidate
verification after reporting the Aligned line Journal checkpoint saved and pushed.
The review covers all fourteen contract/lifecycle combinations, both appearances,
wide/minimum geometry, expanded histories and eligible contextual editors.

Two small label inconsistencies were corrected. Adaptive Overview now uses
Resolution Notes, matching One-Shot. One-Shot More uses Correct Reason, matching
Adaptive; contextual task guards use the dialog's Correct Invalid Reason title.
The approved reading layouts and forecasting contracts continue to govern.

The offscreen audit covers 760 rendered observations at 1×/1.5×/2× Qt scaling and
an enlarged 15-point base-font probe. Every run includes all fourteen Detail
combinations in both appearances. No label clipping, control-width failure or
horizontal overflow was flagged. Before/after complete disposable SQL snapshots
match after opening panels and editors. Representative wide, narrow, expanded,
resolved and Invalid captures were inspected. This is simulated rendering evidence;
the user's subsequent final visual approval is recorded below.

### Current artifacts and verification

The locked packaging environment uses Python 3.13.5, PySide6/Qt 6.11.1 and SQLite
3.47.1. Source and wheel distributions match all 174 current application files,
include their licenses/notices, expose six entry points and exclude private notes,
caches and runtime databases. The source-payload manifest fingerprint is
`6b02f245947b723f709cdc9ec6352db95f096eee090339602397bf3377f1618c`.

The private Windows build passes its relocated frozen smoke checks. An isolated
wheel environment passes the same four-contract, upgrade/refusal, correction,
search-repair, backup/reopen, CSV-6 and restart smoke. Both CLI identities and their
aliases report 0.9.0; export help identifies format six. These operations use
explicit disposable paths. The normal installed tool is outside this verification.

| Artifact | SHA-256 |
| --- | --- |
| 0.9.0 wheel | `28bcdd0678dc05c6ec2bc0e142a8dd05d8ab1d28b0bfed06b8ceeef9a7abdec0` |
| 0.9.0 source distribution | `8a1171a2f5a0b875b8f7a02ba50ddf0d2e937078c843bd14a199bdcaf2b3ba1b` |

The final distributions were rebuilt after the README handoff link changed.
All 174 application files, installed wheel metadata and the current README match
the final archives, and the isolated smoke passed again. The Windows bundle uses
the same application payload; the README-only packaging refresh changes metadata.

The fresh search evaluation creates 2,000 Adaptive Predictions and 6,000 derived
documents in 56.603 seconds. Warm medians over five measured repetitions are
32.047 ms for one unique match, 153.966 ms for 2,000 broad matches, 37.002 ms for
an 80-result tag cohort and 53.069 ms for zero results. Every expected count and
rank passes. These are shared search measurements during the test-suite run,
separate from mixed Journal paint latency and the earlier automatic-search budget.

The complete source suite passes **1,431 tests**, with zero failures, errors or
skips, across three disjoint completed groups: **701 in 437.41 seconds**, **701
in 320.28 seconds**, and **29 isolated visual-system cases in 2.01 seconds**.
The collection manifest and XML reports verify every collected case exactly once
across those groups. An earlier combined process stalled near its final Qt style
checks and was stopped. Its unfinished run remains diagnostic evidence. A stale
Journal assertion expecting Unit: items was updated to verify the approved
dedicated items label; the final completed groups include that test.

Locked offline environment sync, Ruff check/format, public/private documentation
links, whitespace and payload preservation checks pass. Application/configuration
fingerprints remain unchanged after the label corrections; migrations, protected
lower layers, dependencies and private reference assets retain their earlier scope.
The user permits Git only inside six existing documentation/historical-entry-point
tests for this pass. Those six tests pass. Git status, repository staging, commits,
pushes and release operations remain with the user. Generated evidence stays under
ignored `build/ux-candidate-20261126/`, with the private bundle under `dist/` and
its relocated smoke under `build/private-smoke/`.

### Final visual handoff

The final review handoff used
`uv run python tools/run_visual_review.py integrated` from the checkout.

1. Compare Adaptive and One-Shot Binary/Numeric Detail in both themes. Check the
   header, status chips, scorecards and expanded histories, including the corrected
   Invalid examples and pending One-Shots.
2. On an Open Adaptive example, open a revision or Journal editor, switch to
   Overview and back, then cancel. Check compact complete text, retained draft
   values and the pane transition at your ordinary and a smaller window size.
3. Visit Journal, New Prediction, Performance and Settings for the final overall
   hierarchy/spacing judgment. Earlier accepted workflows retain their scope.

The handoff requested concrete remaining defects or explicit final visual approval,
including the Windows scaling percentage if known. The user completed that review
and provided approval below.

### Final visual approval — 2026-11-27

The user reports completing the latest integrated visual review and explicitly
approves the candidate for v0.9.0. Remaining UI issues are deferred to future
patches, such as v0.9.1. No additional implementation scope or patch schedule is
selected. The actual Windows scaling percentage was not supplied; this approval
records the user's visual judgment without expanding the device/accessibility
coverage of the technical checks above.

The user reports the preceding public/private checkpoints committed and pushed.
Filesystem HEAD references identify the public checkout as `ux-redesign` and the
independent private notes checkout as `main`. This confirms local branch identity;
repository status and remote synchronization remain user checks.

This acceptance checkpoint changes documentation only. The November 26 test,
rendering and delivery evidence retains its evaluated payload and limits.
Controlled installation refresh and merge/tag/source publication remain
user-owned steps. Keep private notes separate from the public merge and release.
The release summary remains Unreleased until publication is verified.

## Source publication — 2026-11-27

The user published [Reckonsolve v0.9.0](https://github.com/russluber/reckonsolve/releases/tag/v0.9.0)
at **2026-11-27 08:45:43 UTC** (00:45:43 Pacific Standard Time). GitHub's release
metadata confirms that it is published, is not a prerelease and is the latest
release at verification. Its source target is `main`.

The `v0.9.0` tag resolves directly to
[`8d1b66299a78cc1b814b0a30496258b53ffe0bb6`](https://github.com/russluber/reckonsolve/commit/8d1b66299a78cc1b814b0a30496258b53ffe0bb6),
the approved Merge UX redesign for v0.9.0 commit. The complete tagged tree has
384 entries and includes the root license and third-party notices. It contains
no private notes, generated build/bundle/environment directories, database files
or logs. There are no uploaded binary assets; GitHub provides the source archives
for the tagged source.

Publication verification used read-only GitHub release, latest-release, tag and
tree metadata. The November 26 runtime, rendering and private packaging results
retain their original source/artifact scope. Their recorded wheel/source hashes
identify those evaluated candidate packages; the GitHub release source is
identified by the tag and commit above.

This follow-up records publication, dates the changelog and replaces candidate
wording in current documentation. It changes documentation only, after the
published tag. Application code, version metadata, dependencies, migrations and
private visual references are unchanged. The user owns the follow-up commits and
pushes; the published tag remains at the approved merge commit. Installed tools
remain separate snapshots and are refreshed through the controlled update
procedure when the user chooses. Remaining UI refinements may be handled in
future patches; no patch scope or schedule is selected here.

## Committed-file data audit — 2026-11-28

The user requested a complete current-main data-exposure review after identifying
the published journal ownership marker. The audit is pinned to
`828d8b2600567265dbca28aeedc91e4e80de80df`, the publication-documentation commit.
GitHub's complete tree contains **363 committed files**, totaling **4,842,042
bytes** and **110,743 text lines**. Every local file inspected matches its public
blob, allowing only Windows line-ending conversion. The inventory has no omitted
or unmatched file and no submodule, symlink or binary payload.

**Confirmed finding:** `reckonsolve-journal.json` is local runtime metadata that
should not be tracked. It exposes a Windows-user temporary bootstrap path and
journal/move identifiers for a development identity. It contains no prediction
body or credential. The file is also present in the published v0.9.0 source tree.
The earlier publication review checked database/build/private-directory names
but missed this JSON metadata; its source-identity checks remain valid, while the
data-exposure conclusion requires this correction.

The content review found no credential/private-key signatures, committed journal
database, backup/export archive, log, environment file, private-notes directory or
embedded binary/screenshot. Long opaque Python literals resolve to code/widget
identifiers and synthetic alphabet tests. Other path/IP matches are a synthetic
Settings fixture, the generic Windows font directory and SVG geometry. Required
license/attribution records, public dependency URLs/hashes, migrations, documented
examples and synthetic test/review data remain appropriate source material.
These are bounded content-review results, not a guarantee against every possible
secret or an audit of all historical commits, other branches or external copies.

Prepared changes add explicit ignores for journal ownership/identity/location/move
metadata, the access lock, presentation preferences and their companions,
moved-database notices and temporary transfer/metadata writes. The reusable
[release checklist](../../maintainer/release-checklist.md#check-repository-data-exposure)
now requires complete filename/content review. No runtime file is deleted or
modified. The one tracked removal remains pending the user's Git action; ignore
rules alone cannot untrack it. The published tag and earlier history are unchanged.

Detailed inventory, redacted scan findings and the review report remain in ignored
`build/data-security-audit-20261128/`. This pass changes repository hygiene and
documentation only; application behavior, data/schema, dependencies, release
version and private design references are unchanged.

## Preventive privacy workflow — 2026-11-28

After the user reported saving/pushing the audit cleanup, read-only GitHub checks
verified main at `d31cad96536e560d5c9b4a66fa825900d6c52a71`: 362 committed files,
no runtime ownership marker and all eleven new ignore rules present. The v0.9.0
tag remains at its original merge commit. Earlier pending-untracking statements
describe the pre-push checkpoint; historical removal is still a separate decision.

The user then requested a preventive workflow and explicitly authorized read-only
Git inspection plus disposable-repository tests. The new standard-library
`tools/check_privacy.py` reads the full staged index, proposed public identities,
commit messages, every new outgoing commit tree/message/identity and annotated
tags. It uses immutable Git objects rather than working-copy text or only the tip
diff. Unknown file roles, runtime/binary material, credential signatures and
private paths/emails block; incomplete reads block without exposing raw values.
Missing-object lazy fetch and interactive Git prompting are disabled.

Local pre-commit, commit-msg and pre-push hooks are prepared alongside a secondary
Privacy Actions job with pinned action revisions, read-only permissions and no
persisted checkout credentials. The development guide owns installation and daily
steps; AGENTS.md requires wholly synthetic provenance and prevents silent bypass
or broad exceptions. Required public attribution, an exact synthetic layout
fixture and the generic OS-font fallback remain deliberately reviewed. Automated patterns cannot establish the
provenance of every ordinary sentence, so a separate human review remains required.

The public checkout's hook configuration, real index/history, GitHub rules and
personal journals were not changed. Hook installation and executable index modes,
public/private commits/pushes, required remote checks and available GitHub push
protection remain user-owned activation steps. CI can only provide a secondary
check after upload; it cannot replace local prevention. The published historical
exposure is outside the new-commit boundary and remains explicitly unresolved.

**Verification:** All **1,431 existing regression cases** pass, and the final
privacy selection passes **61 cases**. The XML/collection manifest accounts for
**1,492 distinct current cases**: existing cases from completed groups and the
latest privacy report, replacing earlier privacy results. Coverage includes real
disposable hook-blocked commits and a local push, staged-versus-working-copy
differences, force-added runtime files, a clean tip hiding a private ancestor,
message/tag/identity leaks, missing reads and disabled prompting/lazy fetch.

One larger Qt batch became very slow at style switching and was interrupted;
that unfinished result is excluded. Settings' eleven cases and the 29 visual-system
cases pass in separate processes, with the remaining regression groups complete.
The complete proposed **369-file source snapshot** passes staged and outgoing
history checks in a disposable repository. Ruff, public/private links and diff
checks pass. Evidence remains under ignored `build/privacy-workflow/`.

The GitHub job has not been executed by this local pass and repository rules are
not configured. The equivalent scanner inputs and actual local hooks were tested;
remote activation/required-check confirmation remains a user step after publishing
the workflow. Application code, dependencies, schema and package version are
unchanged; no personal-data operation or new UI acceptance round was needed.

## Privacy CI detached-checkout repair — 2026-11-29

The user's push of `ca870fd363d5018066ae5e5341cfdf9fa7d31e4f` reached public
main successfully. Its first [Privacy run](https://github.com/russluber/reckonsolve/actions/runs/46235811285)
failed before executing the scanner. Checkout selected the event commit in
detached HEAD state and fetched `origin/main`; the shell step incorrectly tried
to resolve a local `refs/heads/main`, producing Needed a single revision.

Branch pushes now resolve the immutable event commit. Tag pushes keep their tag
object so annotation/identity checks remain intact. No detector, exception,
history boundary, permission or hook rule is weakened. New tests execute the
actual workflow Bash body in disposable checkouts with a remote-tracking main
and no local main branch. The old workflow reproduces the failure; the repaired
workflow accepts clean source, blocks a synthetic credential and still blocks a
private annotated-tag message.

All **64 privacy tests** pass. The published commit's complete source/new history
also passes the local checker against the reviewed cleanup boundary. The complete
369-file repaired candidate passes the actual workflow Bash step in a disposable
detached checkout with no local main branch. Ruff,
formatting, documentation links and diff checks pass. This workflow/test repair
does not change application code or runtime behavior; the earlier full application
regression evidence retains its scope. New GitHub success remains pending the
user's repair commit/push; rerunning the original commit would use its old workflow.
No real commits, pushes, hook configuration or GitHub settings were changed by
the agent. Temporary reproduction evidence stays under ignored
`build/privacy-ci-checkout/`.

## Privacy CI reference-deletion handling — 2026-11-29

The user authorized fixing deletion handling before retiring the merged redesign
branch. A deletion push incorrectly reached the ordinary history-scan fallback,
comparing the default branch with the deleted ref's former tip. It could therefore
report older exposure even though deleting a ref publishes no new source.

The workflow now finishes successfully for push events explicitly marked deleted.
Ordinary branch/tag pushes, pull requests and manual runs retain their source and
history checks. Scanner rules, exceptions and the reviewed history boundary are
unchanged. All **68 privacy tests** pass, including actual Bash-step regressions
for branch/tag deletion and continued detection of synthetic private ancestors
on source-bearing events. Both deletion cases fail against the earlier workflow.

This is a local workflow repair; GitHub execution awaits the user's commit/push.
The agent did not delete a real branch or change real Git history, hooks or settings.
Temporary evidence stays under ignored `build/privacy-ci-deletion/`. Earlier
application regression evidence retains its original scope.
